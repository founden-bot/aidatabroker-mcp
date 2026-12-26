#!/usr/bin/env python3
"""
TASK SET CHECK, by AIData.Broker (https://aidata.broker/tools/task-set-check)

Checks a folder of tasks, evals or RL environments the way a buyer's reviewers do, before you show it to one:
how many tasks there are, which have no grader or no reference solution, near copies, answers the agent can
read, passwords and addresses left inside, and whether any of it is public already. It ends with the link that
opens a free valuation with what it counted filled in.

    python3 task-set.py <folder>              the report
    python3 task-set.py <folder> --list ID    every task one check found (the ids are in the report)
    python3 task-set.py <folder> --json       the same report as JSON

It reads files and prints. It opens no network connection, writes nothing, and runs none of your code; the only
program it starts is git, to read the folder's own history. The link holds counts and answers, never a name, a
path or a word of a task, and nothing is sent until you open it. Python 3.8 or later, standard library only.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlencode

VERSION = "2026-12-25"
SITE = "https://aidata.broker"

# --- names shared with the site's own file check (apps/shared/data/task-set-check.ts; a test keeps them equal) ---
SHARED = json.loads(r"""
{
 "prompt": ["prompt","instruction","instructions","question","problem","problem statement","task","task description","query","issue","input"],
 "auto": [
  "test", "tests", "test case", "test cases", "test patch", "unit test", "unit tests", "verifier", "grader", "checker", "expected output", "expected",
  "ground truth", "canonical solution", "fail to pass", "pass to pass", "answer key", "evaluation script"
 ],
 "rubric": ["rubric","rubrics","criteria","grading criteria","scoring","scoring guide","marking scheme"],
 "answer": ["answer","solution","reference","reference answer","correct answer","target","label","gold","expected answer"],
 "field": ["domain","category","subject","topic","field","area","discipline","skill"],
 "tried": ["pass rate","solve rate","success rate","pass rates","model score","model scores","avg reward","average reward","model results"],
 "fields": {
  "hard-engineering": ["chip","rtl","verilog","vhdl","cad","pcb","formal","proof","lean","coq","isabelle"],
  "science": ["math","maths","mathematics","physics","chemistry","biology","science","scientific","research","medicine","medical","clinical","genomics"],
  "professional": [
   "finance", "financial", "accounting", "law", "legal", "tax", "consulting", "office", "spreadsheet", "excel", "business", "hr", "recruiting",
   "recruitment", "sales", "marketing", "insurance", "banking"
  ],
  "software": [
   "code", "coding", "programming", "software", "swe", "python", "javascript", "typescript", "java", "sql", "devops", "bug", "frontend", "backend",
   "terminal", "shell"
  ]
 }
}
""")
# --- end of shared names ---

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".idea", ".vscode", "site-packages", ".next", ".cache"}
RESULT_DIRS = {"jobs", "runs", "results", "logs", "trajectories", "outputs", "rollouts"}
MAX_FILES = 400_000
MAX_TEXT = 2_000_000
csv.field_size_limit(min(sys.maxsize, 2**31 - 1))


# ---------------------------------------------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------------------------------------------

def read_text(path, cap=MAX_TEXT):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(cap)
    except OSError:
        return ""


def walk(root):
    """Every file under the folder, as (folder, file names), without dependencies and version control."""
    seen = 0
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not os.path.islink(os.path.join(d, x)) and not os.path.exists(os.path.join(d, x, "pyvenv.cfg")))
        seen += len(files)
        yield d, sorted(files)
        if seen > MAX_FILES:
            print("Stopped after %d files: run it on the folder that holds the tasks." % MAX_FILES, file=sys.stderr)
            return


def words(name):
    """A column's name as words: testPatch, test_patch and TEST-PATCH are all "test patch"."""
    return re.sub(r"[_\-\s]+", " ", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))).strip().lower()


def as_text(v):
    if v is None:
        return ""
    if isinstance(v, str):
        return v.strip()
    if isinstance(v, list) and v and all(isinstance(x, dict) and "content" in x for x in v):
        return "\n".join(as_text(x["content"]) for x in v).strip()
    if v in ([], {}):
        return ""
    return json.dumps(v, ensure_ascii=False)


class Task:
    __slots__ = ("id", "kind", "prompt", "auto", "rubric", "solution", "container", "field", "tried", "leaks", "canary", "repo", "path")

    def __init__(self, id, kind, path):
        self.id, self.kind, self.path = id, kind, path
        self.prompt = self.field = self.repo = ""
        self.auto = self.rubric = self.solution = self.container = self.tried = self.canary = False
        self.leaks = []


# ---------------------------------------------------------------------------------------------------------------
# The formats
# ---------------------------------------------------------------------------------------------------------------

COPIES_ANSWER = re.compile(r"^\s*(?:COPY|ADD)\b(?![^\n]*--from)[^\n]*?[\s\"'\[](?:(?:\.?/)?(?:tests?|run-tests\.sh)|(?:[^\s\"']*/)?(?:solutions?|solve\.sh|solution\.(?:sh|ya?ml|py)))(?=[\s/\"',]|$)", re.I | re.M)
CANARY = re.compile(r"canary\s+(?:guid|string)|should never appear in training", re.I)


def value_of(text, key):
    """One top-level or table key of a TOML or YAML file, read as text (no parser needed for a word)."""
    m = re.search(r"^\s*%s\s*[:=]\s*(.+)$" % re.escape(key), text, re.M)
    return m.group(1).strip().strip("\"'") if m else ""


def block_of(yaml, key):
    """A YAML block or a plain value: the instruction of a task.yaml."""
    m = re.search(r"^%s\s*:\s*[|>][+-]?\d*\s*\n((?:[ \t]+.*\n|\s*\n)+)" % re.escape(key), yaml + "\n", re.M)
    return re.sub(r"^[ \t]+", "", m.group(1), flags=re.M).strip() if m else value_of(yaml, key)


def folder_task(d, files, root):
    """One folder that is one task: Harbor and Terminal-Bench 2 (task.toml), or Terminal-Bench 1 (task.yaml)."""
    names = set(files)
    here = lambda *p: os.path.join(d, *p)
    if "task.toml" in names:
        t = Task(os.path.basename(d), "Harbor", d)
        meta = read_text(here("task.toml"))
        t.prompt = read_text(here("instruction.md")).strip()
        t.auto = os.path.isdir(here("tests")) and any(f for f in os.listdir(here("tests")) if not f.startswith("."))
        t.solution = os.path.isdir(here("solution")) and any(f for f in os.listdir(here("solution")) if not f.startswith("."))
        env = here("environment")
        docker = [os.path.join(env, f) for f in (os.listdir(env) if os.path.isdir(env) else []) if re.match(r"(dockerfile|docker-compose.*|compose\.ya?ml)$", f, re.I)]
        t.container = bool(docker) or bool(value_of(meta, "docker_image"))
        t.field = " ".join([value_of(meta, "category"), value_of(meta, "tags"), value_of(meta, "domain")])
    elif "task.yaml" in names or "task.yml" in names:
        meta = read_text(here("task.yaml" if "task.yaml" in names else "task.yml"))
        if not re.search(r"^\s*(instruction|descriptions)\s*:", meta, re.M):
            return None
        t = Task(os.path.basename(d), "Terminal-Bench 1", d)
        t.prompt = block_of(meta, "instruction")
        t.auto = "run-tests.sh" in names or os.path.isdir(here("tests"))
        t.solution = any(n.startswith("solution.") for n in names)
        docker = [here(f) for f in names if re.match(r"(dockerfile|docker-compose.*)$", f, re.I)]
        t.container = bool(docker)
        t.field = " ".join([value_of(meta, "category"), value_of(meta, "tags")])
    else:
        return None
    if any(COPIES_ANSWER.search(read_text(f)) for f in docker if "compose" not in os.path.basename(f).lower()):
        t.leaks.append("container")
    t.canary = bool(CANARY.search(meta + t.prompt + "".join(read_text(f) for f in docker)))
    t.path = os.path.relpath(d, root)
    return t


PROMPT, AUTO, RUBRIC, ANSWER, FIELD, TRIED = (set(SHARED.get(k, [])) for k in ("prompt", "auto", "rubric", "answer", "field", "tried"))
REFERENCE = ANSWER | {"patch", "reference solution", "solution patch", "gold patch", "canonical solution", "ideal"}


def record_task(row, name, i, kind=None):
    """One record that is one task: a problem, and a way to check the answer."""
    cols = {words(k): as_text(v) for k, v in row.items()}
    prompts = [v for k, v in cols.items() if k in PROMPT and v]
    if not prompts:
        return None
    has = lambda group: any(cols.get(k) for k in group)
    auto, rubric, answer = has(AUTO), has(RUBRIC), has(REFERENCE)
    if not (kind or any(k in cols for k in AUTO | RUBRIC | REFERENCE)):
        return None
    t = Task(cols.get("instance id") or cols.get("task id") or cols.get("id") or "%s:%d" % (name, i), kind or "Records", name)
    if kind is None and "fail to pass" in cols:
        t.kind = "SWE-bench style"
    t.prompt = max(prompts, key=len)
    t.auto, t.rubric, t.solution = auto, rubric, answer
    t.repo = cols.get("repo", "")
    t.container = bool(cols.get("docker image") or cols.get("image name") or cols.get("dockerfile") or cols.get("image"))
    t.field = " ".join(v for k, v in cols.items() if k in FIELD)
    t.tried = has(TRIED)
    for k in REFERENCE & set(cols):
        if len(cols[k]) >= 40 and cols[k] in t.prompt:
            t.leaks.append("prompt")
            break
    t.canary = bool(CANARY.search(" ".join(cols.values())[:20000]))
    return t


def hud_task(row, name, i):
    """A HUD task: a prompt with the tool call that grades it, or an environment's scenario and its arguments."""
    if not isinstance(row, dict) or not (row.get("evaluate_tool") or row.get("scenario")) or not (row.get("prompt") or row.get("env") or row.get("mcp_config")):
        return None
    t = Task(str(row.get("id") or row.get("slug") or "%s:%d" % (name, i)), "HUD", name)
    t.prompt = as_text(row.get("prompt")) or as_text(row.get("scenario")) + " " + as_text(row.get("args"))
    t.auto = True
    t.container = True
    t.field = as_text(row.get("metadata"))[:300]
    t.solution = bool(row.get("integration_test_tool"))
    return t


def rows_of(path):
    """The records of a table: JSON lines, a JSON list, CSV, or Parquet where pyarrow is installed. Yields dicts."""
    low = path.lower()
    if low.endswith((".jsonl", ".ndjson")):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.strip().startswith("{"):
                    try:
                        yield json.loads(line)
                    except ValueError:
                        pass
    elif low.endswith(".json"):
        if os.path.getsize(path) > 500_000_000:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = json.load(f)
        except (ValueError, RecursionError):
            return
        if isinstance(data, dict):
            lists = [v for v in data.values() if isinstance(v, list) and v and isinstance(v[0], dict)]
            data = max(lists, key=len) if lists else [data]
        if isinstance(data, list):
            yield from (x for x in data if isinstance(x, dict))
    elif low.endswith((".csv", ".tsv")):
        with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
            yield from csv.DictReader((l.replace("\0", "") for l in f), delimiter="\t" if low.endswith(".tsv") else ",")
    elif low.endswith(".parquet"):
        import pyarrow.parquet as pq  # only where it is installed
        for batch in pq.ParquetFile(path).iter_batches(batch_size=1000):
            yield from batch.to_pylist()


CODE_FORMATS = [
    ("verifiers", re.compile(r"^\s*def\s+load_environment\s*\(", re.M), None),
    ("Inspect", re.compile(r"^\s*from\s+inspect_ai\b|^\s*import\s+inspect_ai\b", re.M), re.compile(r"^\s*@task\b", re.M)),
    ("METR task standard", re.compile(r"^\s*class\s+TaskFamily\b", re.M), None),
    ("HUD environment", re.compile(r"^\s*(?:from\s+hud\b|import\s+hud\b)", re.M), re.compile(r"^\s*@\w+\.(?:scenario|template)\b", re.M)),
]


# ---------------------------------------------------------------------------------------------------------------
# Near copies
# ---------------------------------------------------------------------------------------------------------------

def plain(text):
    return re.findall(r"[^\W\d_]+", text.lower())


def sketch(text, k=48):
    """The k smallest hashes of a text's runs of four words: two texts that say the same thing share most of them."""
    w = plain(text)
    if len(w) < 8:
        return None
    runs = {" ".join(w[i:i + 4]) for i in range(len(w) - 3)}
    return sorted(int.from_bytes(hashlib.blake2b(r.encode(), digest_size=8).digest(), "big") for r in runs)[:k]


def near_copies(tasks):
    """The tasks beyond the first of each group that share their wording, numbers aside: how many, and which."""
    same, by_text, buckets, sketches = {}, {}, {}, []
    for i, t in enumerate(tasks):
        w = plain(t.prompt)
        if not w:
            sketches.append(None)
            continue
        key = " ".join(w)
        numbers = re.findall(r"\d+", t.prompt)
        if key in by_text and (len(w) >= 8 or numbers == re.findall(r"\d+", tasks[by_text[key]].prompt)):
            same[i] = by_text[key]
            sketches.append(None)
            continue
        by_text.setdefault(key, i)
        s = sketch(t.prompt)
        sketches.append(s)
        if not s:
            continue
        tried = set()
        for h in s[:12]:
            for j in buckets.get(h, [])[:20]:
                if j in tried:
                    continue
                tried.add(j)
                o = sketches[j]
                union = sorted(set(s) | set(o))[:48]
                if len(set(union) & set(s) & set(o)) / len(union) >= 0.8:
                    same[i] = same.get(j, j)
                    break
            if i in same:
                break
        for h in s[:12]:
            buckets.setdefault(h, []).append(i)
    return same


# ---------------------------------------------------------------------------------------------------------------
# What should not be in it
# ---------------------------------------------------------------------------------------------------------------

SECRETS = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b"
    r"|\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{32,}\b|\bxox[baprs]-[A-Za-z0-9-]{20,}|\bhf_[A-Za-z0-9]{30,}\b|\bAIza[0-9A-Za-z_\-]{35}\b|\b[sr]k_live_[0-9a-zA-Z]{20,}\b"
)
EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@((?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,})\b")
NOT_A_PERSON = re.compile(r"(^|\.)(example|test|localhost|invalid|local|acme|contoso|users\.noreply\.github)(\.|$)|^(git|noreply|no-reply)", re.I)
TEXT_FILE = re.compile(r"\.(md|txt|toml|ya?ml|json|jsonl|ndjson|csv|tsv|py|sh|js|ts|tsx|sql|html?|xml|cfg|ini|env|ipynb|patch|diff|go|rs|java|rb|c|cc|cpp|h|dockerfile)$|(^|/)(dockerfile|\.env[^/]*|makefile)$", re.I)


def git(root, *args):
    try:
        r = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", root, *args], capture_output=True, text=True, errors="replace", timeout=40)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def field_of(text):
    """The field a task's own label names, in the four the valuation asks about."""
    low = text.lower()
    for field, names in SHARED.get("fields", {}).items():
        if re.search(r"\b(%s)\b" % "|".join(map(re.escape, names)), low):
            return field
    return None


# ---------------------------------------------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------------------------------------------

def check(root):
    tasks, sources, unread, env_code = [], {}, [], {}
    secrets, people, licences, with_results = {}, {}, [], set()
    skip_under = []
    for d, files in walk(root):
        rel = os.path.relpath(d, root)
        parts = set() if rel == "." else set(rel.lower().split(os.sep))
        inside = any(d == s or d.startswith(s + os.sep) for s in skip_under)
        if not inside:
            t = folder_task(d, files, root)
            if t:
                tasks.append(t)
                skip_under.append(d)
                inside = True
        for f in files:
            path, low = os.path.join(d, f), f.lower()
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if re.match(r"(licen[cs]e|copying)(\.|$)", low) and rel == ".":
                licences.append(read_text(path, 3000))
            # Model runs: a folder of results, or a file that says what a model scored.
            if not inside and (parts & RESULT_DIRS or re.search(r"result|score|reward|trajector|rollout", low)) and low.endswith((".json", ".jsonl", ".txt", ".csv", ".eval")):
                if low.endswith(".eval") or re.search(r"\"?(reward|pass_rate|resolved|is_resolved|accuracy|score|mean)\"?\s*[:,=]", read_text(path, 200_000)):
                    with_results.add(os.path.relpath(path, root))
                    if parts & RESULT_DIRS:
                        continue
            if not inside and low.endswith((".jsonl", ".ndjson", ".json", ".csv", ".tsv", ".parquet")) and low not in ("package.json", "package-lock.json", "tsconfig.json", "composer.json"):
                try:
                    found = 0
                    for i, row in enumerate(rows_of(path)):
                        t = hud_task(row, os.path.relpath(path, root), i) or record_task(row, os.path.relpath(path, root), i)
                        if t:
                            tasks.append(t)
                            found += 1
                        elif i > 50 and not found:
                            break
                    if found:
                        sources[os.path.relpath(path, root)] = found
                except ImportError:
                    unread.append(os.path.relpath(path, root))
                except Exception as e:  # one broken file never stops the check
                    unread.append("%s (%s)" % (os.path.relpath(path, root), type(e).__name__))
            if TEXT_FILE.search(low) and size < 50_000_000:
                text = read_text(path)
                where = os.path.relpath(path, root)
                n = len(SECRETS.findall(text))
                if n:
                    secrets[where] = n
                for m in EMAIL.finditer(text):
                    if not NOT_A_PERSON.search(m.group(1)) and not NOT_A_PERSON.search(m.group(0)):
                        people.setdefault(m.group(0).lower(), where)
                if low.endswith(".py"):
                    for name, sign, each in CODE_FORMATS:
                        if sign.search(text):
                            k = len(each.findall(text)) if each else 1
                            if k:
                                env_code.setdefault(name, []).extend([where] * k)
    # A run names its task in its folder (Harbor's task__id) or not at all: where some do, only those count as run.
    if with_results and tasks:
        paths = "\n".join(with_results).lower()
        named = [t for t in tasks if len(t.id) >= 4 and t.id.lower() in paths]
        for t in named or tasks:
            t.tried = True

    n = len(tasks)
    copies = near_copies(tasks)
    log = git(root, "log", "--format=%an%x1f%b%x1e", "-n", "20000", "--", ".") if git(root, "rev-parse", "--is-inside-work-tree").strip() == "true" else ""
    commits = [c for c in log.split("\x1e") if c.strip()]
    ai = sum(1 for c in commits if re.search(r"co-authored-by:.*(claude|copilot|cursor|codex|gemini|devin|aider)|generated with \[?claude", c, re.I))
    remotes = sorted({m.group(1).lower() for m in re.finditer(r"(github\.com|gitlab\.com|huggingface\.co|bitbucket\.org)", git(root, "remote", "-v"), re.I)})
    open_licence = any(re.search(r"\b(MIT License|Apache License|GNU (?:AFFERO )?GENERAL PUBLIC|BSD \d-Clause|Creative Commons|Permission is hereby granted, free of charge)", l, re.I) for l in licences)
    repos = {t.repo for t in tasks if t.repo}

    fields = {}
    for t in tasks:
        f = field_of(t.field)
        if f:
            fields[f] = fields.get(f, 0) + 1
    field = next((f for f, k in fields.items() if k >= n / 2), None)

    ids = lambda test: [t.id for t in tasks if test(t)]
    tests = [t for t in tasks if t.auto]
    results = [
        ("grader", ids(lambda t: not (t.auto or t.rubric)), "no tests, verifier or rubric of their own"),
        ("solution", ids(lambda t: not t.solution), "no reference solution to prove the task can be solved"),
        ("leak", ids(lambda t: t.leaks), "the agent may be able to read the answer (tests or solution copied into the container, or the answer in the prompt)"),
        ("copies", [tasks[i].id for i in copies], "the wording of another task, numbers aside"),
        ("container", ids(lambda t: not t.container), "no container that says what they run in"),
        ("results", ids(lambda t: not t.tried), "no recorded run of a model"),
        ("secrets", sorted(secrets), "a password, key or token inside"),
        ("people", sorted(people), "email addresses that may be real people's"),
        ("canary", ids(lambda t: t.canary), "a canary line, which tells labs to keep the text out of training"),
    ]
    answers = {}
    if n:
        answers["tasks.count"] = "5000+" if n >= 5000 else "1000-4999" if n >= 1000 else "100-999" if n >= 100 else "1-99"
        auto = len(tests)
        rub = sum(1 for t in tasks if t.rubric and not t.auto)
        answers["tasks.grading"] = "auto" if auto >= n / 2 else "rubric" if auto + rub >= n / 2 else "none"
        answers["tasks.containerised"] = "yes" if sum(t.container for t in tasks) >= n / 2 else "no"
        if sum(t.tried for t in tasks) >= n / 2:
            answers["tasks.calibrated"] = "yes"
        if field:
            answers["tasks.domain"] = field
    kinds = {}
    for t in tasks:
        kinds[t.kind] = kinds.get(t.kind, 0) + 1
    lengths = sorted(len(t.prompt.split()) for t in tasks)
    return {
        "version": VERSION, "tasks": n, "distinct": n - len(copies), "formats": kinds, "environments": {k: len(v) for k, v in env_code.items()},
        "median_words": lengths[n // 2] if n else 0, "field": field, "repositories": len(repos),
        "checks": {k: {"count": len(v), "means": m, "items": v} for k, v, m in results},
        "git": {"commits": len(commits), "ai_assisted": ai, "hosts": remotes}, "open_licence": open_licence,
        "model_results": len(with_results), "unread": unread, "answers": answers,
    }


# What proves a grader, in each format's own tool: the reference solution passes, and doing nothing fails.
PROVE = {
    "Harbor": ["harbor run -p <folder> -a oracle", "harbor run -p <folder> -a nop"],
    "Terminal-Bench 1": ["tb run --dataset-path <folder> --agent oracle", "tb run --dataset-path <folder> --agent nop"],
    "verifiers": ["uv run vf-validate <environment> --only-gold", "uv run vf-validate <environment> --only-noop"],
}

FIX = {
    "grader": "Write one per task: a buyer pays for a task with its grader, and a reference answer alone is not one.",
    "solution": "Add one, and run it through the grader: a task nobody has solved is sent back.",
    "leak": "Look at each: tests and solution belong outside the image, mounted only when the grader runs.",
    "copies": "Count a group of these as one task: a buyer does.",
    "container": "Add a Dockerfile, so the buyer's side can run what you ran.",
    "results": "Run a current Claude model and a current GPT model five times each on every task and keep the logs and the grades. One marketplace's open requests take a task when at most 2 of the 5 runs pass on each.",
    "secrets": "Remove and replace them, in the files and in the history.",
    "people": "Look at each: a real person's address has to come out.",
    "canary": "Check where these came from: text of a public benchmark is not yours to sell as new.",
}


def report(r, folder):
    n = r["tasks"]
    say = print
    say("TASK SET CHECK %s: read on this computer, nothing was sent." % r["version"])
    say("")
    if not n:
        env = ", ".join("%d in the %s format" % (v, k) for k, v in r["environments"].items())
        say("No tasks found as files." + (" Environments in code: %s; their tasks are loaded when they run, so count them there." % env if env else ""))
        say("It reads Harbor and Terminal-Bench folders (task.toml, task.yaml), SWE-bench style and other JSON, JSONL, CSV and Parquet records with a prompt and an answer, tests or rubric, and HUD task files.")
        for u in r["unread"][:5]:
            say("Not read: %s%s" % (u, "" if "(" in u else " (install pyarrow to read Parquet)"))
    else:
        say("%d tasks (%s), %d once near copies count as one. Middle prompt: %d words." % (n, ", ".join("%d %s" % (v, k) for k, v in sorted(r["formats"].items(), key=lambda x: -x[1])), r["distinct"], r["median_words"]))
        if r["environments"]:
            say("Also environments in code: %s." % ", ".join("%d %s" % (v, k) for k, v in r["environments"].items()))
        if r["repositories"]:
            say("Built on %d code repositories. Buyers ask whether each is private and whose it is." % r["repositories"])
        say("")
        say("FIX FIRST")
        order = ["leak", "grader", "solution", "secrets", "copies", "results", "container", "people", "canary"]
        clean = []
        for k in order:
            c = r["checks"][k]
            if not c["count"]:
                clean.append(k)
                continue
            what = {"secrets": "%d file%s with" % (c["count"], "" if c["count"] == 1 else "s"), "people": "%d" % c["count"]}.get(k, "%d of %d tasks:" % (c["count"], n))
            say("  [%s] %s %s. %s" % (k, what, c["means"], FIX[k]))
        if clean:
            say("  Nothing found on: %s." % ", ".join(clean))
        for u in r["unread"][:5]:
            say("  Not read: %s%s" % (u, "" if "(" in u else " (install pyarrow to read Parquet)"))
    prove = [k for k in PROVE if k in r["formats"] or k in r["environments"]]
    if prove:
        say("")
        say("THEN PROVE THE GRADERS (these run your tasks: the first has to pass every time, the second has to fail)")
        for k in prove:
            for c in PROVE[k]:
                say("  " + c)
    say("")
    say("WHAT A BUYER ASKS THAT FILES DO NOT SAY")
    g = r["git"]
    if g["hosts"]:
        say("  Is it public? The folder has a remote at %s: open it signed out. A task anyone can read is worth little." % " and ".join(g["hosts"]))
    else:
        say("  Is any of it public, or licensed to anyone else?")
    if r["open_licence"]:
        say("  An open licence file sits at the top: anyone who has a copy may already use it.")
    if g["commits"]:
        say("  Who wrote it? %d commits, %d of them marked as written with an AI tool. Buyers pay for real problems a person wrote and checked." % (g["commits"], g["ai_assisted"]))
    else:
        say("  Who wrote the tasks: people, from real work, or a model?")
    say("  Who owns it: you or your company, or an employer, a client or a platform you were paid by?")
    if n and not r["field"]:
        say("  Their field: software, professional work, science or hard engineering?")
    say("")
    q = {"kind": "tasks", **r["answers"], "utm_source": "assistant", "utm_medium": "check", "utm_campaign": "task_set_check"}
    say("WHAT IT IS WORTH, AND WHO BUYS IT (free, no email needed to see the value)")
    say("  In a browser, with what was counted filled in:")
    say("  %s/value?%s" % (SITE, urlencode(q)))
    say("  As text, for an AI assistant (add the answers above):")
    say("  %s/value/estimate?%s" % (SITE, urlencode({k: v for k, v in q.items() if not k.startswith("utm_")})))
    if n:
        say("")
        say("Every task a check found: python3 %s <folder> --list %s" % (os.path.basename(sys.argv[0]), next((k for k in ["leak", "grader", "solution", "copies"] if r["checks"][k]["count"]), "copies")))


def main():
    p = argparse.ArgumentParser(description="Checks a folder of tasks, evals or RL environments before a buyer does. Reads only; sends nothing.")
    p.add_argument("folder", nargs="?", default=".")
    p.add_argument("--json", action="store_true", help="the report as JSON")
    p.add_argument("--list", metavar="ID", help="every task one check found")
    a = p.parse_args()
    root = os.path.abspath(a.folder)
    if not os.path.isdir(root):
        sys.exit("Not a folder: %s" % a.folder)
    r = check(root)
    if a.list:
        if a.list not in r["checks"]:
            sys.exit("No check called %s. They are: %s" % (a.list, ", ".join(r["checks"])))
        print("\n".join(r["checks"][a.list]["items"]) or "None.")
    elif a.json:
        for c in r["checks"].values():
            c["items"] = c["items"][:50]
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        report(r, root)


if __name__ == "__main__":
    main()
