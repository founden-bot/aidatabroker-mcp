#!/usr/bin/env python3
"""
AGENT SESSION CHECK, by AIData.Broker (https://aidata.broker/tools/agent-session-check)

Checks a folder of AI agent or assistant session logs (traces, trajectories, tool-call exports) the way a
buyer's reviewers do, before you show them to one: which models did the work and whether their makers' terms
limit handing the output on, how many sessions used tools, whether tool results are complete, whether runs
record their outcome, and whether passwords or email addresses are sitting inside. Ends with the link that
opens a free valuation with your answers filled in.

    python3 agent-sessions.py <folder>              the report
    python3 agent-sessions.py <folder> --list ID    every session one check found (the ids are in the report)
    python3 agent-sessions.py <folder> --json       the same report as JSON

Reads ten common layouts: Claude Code, Codex, Harbor (ATIF), SWE-agent, LangSmith, Langfuse, OpenTelemetry
GenAI spans, OpenHands, OSWorld, and chat or Responses records (JSON, JSONL, NDJSON, .traj).

It reads files and prints. It opens no network connection, writes nothing, and runs none of your code. The
link holds only the answers for the valuation, never a name, a path, a model prompt or a word of a session,
and nothing is sent until you open it. Python 3.8 or later, standard library only.
"""

import argparse
from datetime import datetime, timezone
import json
import os
import re
import sys
from urllib.parse import urlencode

VERSION = "2026-12-26"
SITE = "https://aidata.broker"

# --- rules shared with the site's own file check (apps/shared/data/agent-session-check.ts; a test keeps them equal) ---
SHARED = json.loads(r"""
{
 "secret": "AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----|\\b(sk|rk)_live_[0-9a-zA-Z]{20,}|\\bgh[pousr]_[0-9A-Za-z]{36}\\b|\\bxox[abposr]-[0-9A-Za-z-]{10,}|\\bAIza[0-9A-Za-z_-]{35}\\b|\\bglpat-[0-9A-Za-z_-]{20}\\b|\\bsk-[A-Za-z0-9_-]{32,}\\b",
 "person": "\\b[A-Za-z0-9._%+-]+@(?!example\\.|users\\.noreply\\.|test\\.|localhost)[A-Za-z0-9-]+(?:\\.[A-Za-z0-9-]+)*\\.[A-Za-z]{2,}\\b",
 "robot": "^(no-?reply|git|bot|notifications?|support|info|hello|example|user|test)@",
 "outcome": [
  "reward", "resolved", "success", "succeeded", "is successful", "is success", "passed", "score", "scores", "rating", "feedback", "feedback stats",
  "outcome", "accepted", "exit status", "verdict", "thumbs"
 ],
 "makers": [
  {
   "maker": "OpenAI", "limits": true,
   "says": "OpenAI bars supplying its models' output as training material for models meant to replace its own, output from ordinary use of a product included.",
   "url": "https://openai.com/policies/usage-policies/",
   "match": ["gpt-3","gpt-4","gpt-5","gpt-6","chatgpt","text-davinci","o1","o3","o4"]
  },
  {
   "maker": "Google", "limits": true,
   "says": "Google bars using the Gemini API to develop models that compete with it.",
   "url": "https://aistudio.google.com/docs/terms", "match": ["gemini"]
  },
  {
   "maker": "Alibaba", "limits": true,
   "says": "Alibaba Cloud bars using output of the models it hosts to train products or services that compete with its own, unless it agrees.",
   "url": "https://www.alibabacloud.com/help/en/legal/latest/alibaba-cloud-international-website-product-terms-of-service-v-3-8-0",
   "match": ["qwen-max","qwen-plus","qwen-turbo","qwen3-max","qwen3-vl-flash","qwen3-vl-plus","qwen-vl-max","qwen-vl-plus","qwen2.5-vl-plus"]
  },
  {
   "maker": "Moonshot AI", "limits": true,
   "says": "Moonshot AI bars using the Kimi API to develop models that could compete with it, unless it agrees. The clause does not name output.",
   "url": "https://platform.kimi.ai/docs/agreement/modeluse", "match": ["moonshot-v1","kimi-latest"]
  },
  {
   "maker": "Anthropic", "limits": true,
   "says": "Anthropic bars helping anyone else train a competing model on its service.",
   "url": "https://www.anthropic.com/legal/commercial-terms", "match": ["claude"]
  },
  {
   "maker": "xAI", "limits": true,
   "says": "xAI bars helping anyone develop a competing model with Grok's output.",
   "url": "http://web.archive.org/web/20261217181202/https://spacexsi.com/legal/acceptable-use-policy",
   "match": ["grok-3","grok-4","grok-5","grok-beta"]
  },
  {
   "maker": "xAI", "limits": true,
   "says": "xAI's licence for Grok 2 bars using its output to train foundation, language or general-purpose AI models.",
   "url": "https://huggingface.co/xai-org/grok-2/blob/main/LICENSE", "match": ["grok-2"]
  },
  {
   "maker": "MiniMax", "limits": true,
   "says": "MiniMax bars using output of its service to improve any other AI model.",
   "url": "https://platform.minimax.io/protocol/terms-of-service", "match": ["abab"]
  },
  {
   "maker": "Z.ai", "limits": true,
   "says": "Z.ai bars using output of its API to train or label data for an outside model.",
   "url": "https://docs.z.ai/legal-agreement/terms-of-use", "match": ["glm-4-plus"]
  },
  {
   "maker": "Amazon", "limits": true,
   "says": "Amazon bars using its AI services to make content for the express purpose of training an AI model, except where the service permits it.",
   "url": "https://aws.amazon.com/service-terms/",
   "match": ["amazon-nova","nova-pro","nova-lite","nova-micro","nova-premier"]
  },
  {
   "maker": "Meta", "limits": true,
   "says": "Meta's Llama 2 licence bars using its output to improve any large language model other than Llama 2.",
   "url": "https://dev.meta.ai/llama/llama2/license",
   "match": ["llama-2","codellama","code-llama"]
  },
  {
   "maker": "Meta", "limits": true,
   "says": "Meta's Llama 3 licence bars using its output to improve any large language model other than Llama 3.",
   "url": "https://dev.meta.ai/llama/llama3/license", "match": ["llama-3"]
  },
  {
   "maker": "Alibaba", "limits": true,
   "says": "The first Qwen licence bars using its output to improve any large language model other than Qwen.",
   "url": "https://huggingface.co/Qwen/Qwen2-72B-Instruct/blob/main/LICENSE",
   "match": ["qwen-7b","qwen-14b","qwen-72b","qwen1.5","qwen2-72b"]
  },
  {
   "maker": "Mistral AI", "limits": true,
   "says": "Mistral AI's research licence allows use of the output for research only.",
   "url": "https://mistral.ai/licenses/MRL-0.1.md",
   "match": [
    "mistral-large-2407", "mistral-large-2411", "mistral-large-instruct", "mistral-small-2409", "mistral-small-instruct-2409",
    "ministral-8b-instruct-2410", "pixtral-large"
   ]
  },
  {
   "maker": "Cohere", "limits": true,
   "says": "Cohere's non-commercial licence bars making synthetic data for commercial purposes, training included.",
   "url": "https://docs.cohere.com/docs/cohere-labs-acceptable-use-policy",
   "match": ["command-r","c4ai-command","command-a","aya-23","aya-expanse"]
  },
  {"maker":"Meta","limits":false,"match":["llama-3.1","llama-3.2","llama-3.3","deepseek-r1-distill-llama-70b"]},
  {"maker":"Meta","limits":false,"match":["llama-4"]},
  {"maker":"Alibaba","limits":false,"match":["qwen2.5-72b","qwen2.5-vl-72b","qwen2.5-math-72b","qwen2.5-3b","qwen2.5-coder-3b"]},
  {"maker":"Google","limits":false,"match":["gemma"]},
  {"maker":"DeepSeek","limits":false,"match":["deepseek-v2","deepseek-v3","deepseek-coder-v2"]},
  {"maker":"DeepSeek","limits":false,"match":["deepseek-r1"]},
  {"maker":"DeepSeek","limits":false,"match":["deepseek-chat","deepseek-reasoner"]},
  {"maker":"OpenAI","limits":false,"match":["gpt-oss"]},
  {"maker":"Google","limits":false,"match":["gemma-4"]},
  {"maker":"DeepSeek","limits":false,"match":["deepseek-v3-0324","deepseek-v3.1","deepseek-v3.2","deepseek-v4"]},
  {"maker":"Alibaba","limits":false,"match":["qwen2-7b","qwen2.5-7b","qwen2.5-14b","qwen2.5-32b","qwen2.5-coder-32b","qwen2.5-math-7b","qwq","qwen3"]},
  {"maker":"Alibaba","limits":false,"match":["qwen3.8-flash-next"]},
  {"maker":"Moonshot AI","limits":false,"match":["kimi-k2"]},
  {"maker":"Z.ai","limits":false,"match":["glm-4.5","glm-4.6","glm-4.7","glm-5"]},
  {"maker":"MiniMax","limits":false,"match":["minimax-m2"]},
  {
   "maker": "Mistral AI", "limits": false,
   "match": ["mistral-7b","mixtral","mistral-nemo","mistral-small-24b","mistral-small-3","magistral-small","ministral-3"]
  },
  {"maker":"Mistral AI","limits":false,"match":["mistral-large-latest","mistral-medium","mistral-small-latest"]},
  {"maker":"NVIDIA","limits":false,"match":["nemotron"]},
  {"maker":"Microsoft","limits":false,"match":["phi-2","phi-3","phi-4"]}
 ]
}
""")
# --- end of shared rules ---

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", ".tox",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", ".idea", ".vscode", "site-packages",
    ".next", ".cache", "dist", "build",
}
LINES_RE = re.compile(r"\.(jsonl|ndjson)$", re.I)
DOCUMENT_RE = re.compile(r"\.(json|traj)$", re.I)
SCORE_RE = re.compile(r"(^|/)(verifier/reward\.(txt|json)|result\.txt)$")
MAX_FILES = 400_000
MAX_DOCUMENT = 200_000_000

LANGFUSE = {"SPAN", "GENERATION", "EVENT", "AGENT", "TOOL", "CHAIN", "RETRIEVER", "EVALUATOR", "EMBEDDING", "GUARDRAIL"}
WRAPPERS = ("data", "runs", "observations", "traces", "sessions", "conversations", "records", "items", "logs", "spans", "resourceSpans", "scopeSpans", "examples")
CODEX_TYPES = {"session_meta", "turn_context", "response_item", "event_msg", "compacted", "world_state"}
OPENHANDS_RE = re.compile(r"^(Action|Observation|Message|AgentError|UserReject|SystemPrompt)\w*Event$|^(ActionEvent|ObservationEvent|MessageEvent|AgentErrorEvent)$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
SAVED_MODEL_RE = re.compile(r'"model"\s*:\s*\{[^{}]*?"name"\s*:\s*"([^"]+)"')
PREFIX_ROUTE_RE = re.compile(r"^(?:(?:us|eu|apac|global)\.)?(?:anthropic|meta|amazon|mistral|cohere|deepseek|openai|qwen|google)\.", re.I)

SECRET_RE = re.compile(SHARED["secret"]) if SHARED.get("secret") else re.compile(r"(?!)")
PERSON_RE = re.compile(SHARED["person"]) if SHARED.get("person") else re.compile(r"(?!)")
ROBOT_RE = re.compile(SHARED["robot"], re.I) if SHARED.get("robot") else re.compile(r"(?!)")
OUTCOMES = set(SHARED.get("outcome", []))
MAKERS = SHARED.get("makers", [])

FIX = {
    "model": "Sort the sessions by model. Some makers bar handing their model's output to a company that trains a competing one. Ask that maker in writing, or offer the other sessions first.",
    "tools": "Keep plain chats apart. Buyers of agent sessions ask for the ones in which it searched, ran or changed something.",
    "complete": "Export each session whole: every prompt, answer and tool call, with what the tool sent back.",
    "outcome": "Save the result with each session: the test that passed, the ticket that closed, or what the user thought of it.",
    "people": "Take out names, addresses and account numbers before anyone sees a sample.",
    "secrets": "Remove them, and replace them at the service. Look in the tool results too: an agent prints what it reads.",
}


def is_rec(v):
    return isinstance(v, dict)


def rec(v):
    return v if isinstance(v, dict) else {}


def lst(v):
    return v if isinstance(v, list) else []


def txt(v):
    return v if isinstance(v, str) else ""


def as_words(key):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", key)
    return re.sub(r"[_\-\s]+", " ", s).strip().lower()


def says_outcome(r):
    for o in (r, rec(r.get("info")), rec(r.get("metadata")), rec(r.get("result"))):
        for k, v in o.items():
            if v is not None and v != "" and as_words(k) in OUTCOMES:
                return True
    return False


def model_of(r):
    for cand in (
        txt(r.get("model")),
        txt(r.get("model_name")),
        txt(rec(r.get("response")).get("model")),
        txt(rec(r.get("request")).get("model")),
        txt(rec(r.get("body")).get("model")),
        txt(rec(r.get("metadata")).get("model")),
        txt(rec(r.get("agent")).get("model_name")),
        txt(rec(rec(r.get("extra")).get("metadata")).get("ls_model_name")),
        txt(rec(rec(r.get("extra")).get("invocation_params")).get("model")),
    ):
        if cand:
            return cand
    return ""


def plain_model(name):
    tail = name.strip().split("/")[-1] if name.strip() else ""
    return PREFIX_ROUTE_RE.sub("", tail)


def model_key(name):
    k = name.strip().lower()
    k = re.sub(r"^[^/]+/([^/]+)$", r"\1", k)
    k = re.sub(r"[\s_]+", "-", k)
    k = re.sub(r"^meta-(?=llama)", "", k)
    k = re.sub(r"^llama(?=\d)", "llama-", k)
    k = re.sub(r"^qwen-(?=[23])", "qwen", k)
    k = re.sub(r"^gpt(?=\d)", "gpt-", k)
    k = re.sub(r"^mistralai-", "", k)
    return k


def begins(key, pattern):
    if not key.startswith(pattern):
        return False
    if pattern and pattern[-1].isdigit():
        rest = key[len(pattern):]
        if rest and rest[0].isdigit():
            return False
    return True


def terms_for(model):
    key = model_key(plain_model(model))
    if not key:
        return None
    if key == "gpt":
        for m in MAKERS:
            if m.get("maker") == "OpenAI":
                return m
    best = {}
    for t in MAKERS:
        for pat in t.get("match", []):
            if begins(key, pat):
                prev = best.get(t["maker"])
                if prev is None or len(pat) > prev[0]:
                    best[t["maker"]] = (len(pat), t)
    if not best:
        return None
    return sorted(best.values(), key=lambda x: -x[0])[0][1]


def parse_timestamp_ms(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if v > 1e12:
            return float(v)
        if v > 1e9:
            return float(v) * 1000.0
        return None
    if isinstance(v, str) and ISO_DATE_RE.match(v):
        s = v.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(s)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp() * 1000.0
        except ValueError:
            return None
    return None


class SessionReader:
    def __init__(self):
        self.sessions = {}
        self.scored = set()

    def _at(self, key, fmt):
        s = self.sessions.get(key)
        if s is None:
            s = {
                "format": fmt,
                "models": set(),
                "steps": 0,
                "calls": 0,
                "answers": 0,
                "outcome": False,
                "secret": False,
                "person": False,
                "first": None,
                "last": None,
                "seen": set(),
            }
            self.sessions[key] = s
        return s

    def _touch(self, s, raw, r):
        if not s["secret"] and SECRET_RE.search(raw):
            s["secret"] = True
        if not s["person"]:
            for m in PERSON_RE.finditer(raw):
                if not ROBOT_RE.search(m.group(0)):
                    s["person"] = True
                    break
        for k in ("timestamp", "start_time", "startTime", "created_at", "createdAt", "created", "time"):
            t = parse_timestamp_ms(r.get(k))
            if t is None:
                continue
            s["first"] = t if s["first"] is None else min(s["first"], t)
            s["last"] = t if s["last"] is None else max(s["last"], t)
            break

    @staticmethod
    def _messages(items):
        steps = 0
        calls = 0
        answers = 0
        models = []
        for item in items:
            m = rec(item.get("message")) if is_rec(item) and is_rec(item.get("message")) else rec(item)
            role = txt(m.get("role")) or txt(m.get("from"))
            tp = txt(m.get("type"))
            if tp in ("function_call", "custom_tool_call", "local_shell_call"):
                calls += 1
            elif tp in ("function_call_output", "custom_tool_call_output"):
                answers += 1
            if role in ("assistant", "gpt", "ai") or tp == "ai":
                steps += 1
                if txt(m.get("model")):
                    models.append(txt(m.get("model")))
                tc = len(lst(m.get("tool_calls")))
                calls += tc if tc else (1 if is_rec(m.get("function_call")) else 0)
            if role in ("tool", "function") or tp == "tool":
                answers += 1
            for b in lst(m.get("content")):
                kind = txt(rec(b).get("type"))
                if kind == "tool_use":
                    calls += 1
                elif kind == "tool_result":
                    answers += 1
        return steps, calls, answers, models

    def record(self, value, raw, path, n):
        if isinstance(value, list):
            if any(is_rec(x) and (x.get("role") or x.get("from")) for x in value):
                return self.record({"messages": value}, raw, path, n)
            any_found = False
            for i, x in enumerate(value):
                sub_raw = raw if len(value) == 1 else json.dumps(x, ensure_ascii=False)
                if self.record(x, sub_raw, path, i):
                    any_found = True
            return any_found
        if not is_rec(value):
            return False
        r = value
        tp = txt(r.get("type"))

        # Claude Code
        if txt(r.get("sessionId")) and (is_rec(r.get("message")) or r.get("uuid") or "cwd" in r) and not r.get("traceId"):
            if tp not in ("assistant", "user", "system"):
                return True
            s = self._at("claude:%s" % r["sessionId"], "Claude Code")
            self._touch(s, raw, r)
            m = rec(r.get("message"))
            if tp == "assistant":
                mid = txt(m.get("id")) or txt(r.get("uuid"))
                if mid not in s["seen"]:
                    s["steps"] += 1
                s["seen"].add(mid)
                mod = txt(m.get("model"))
                if mod and mod != "<synthetic>":
                    s["models"].add(mod)
            for b in lst(m.get("content")):
                kind = txt(rec(b).get("type"))
                if kind == "tool_use":
                    s["calls"] += 1
                elif kind == "tool_result":
                    s["answers"] += 1
            return True

        # Codex
        if is_rec(r.get("payload")) and tp in CODEX_TYPES:
            s = self._at("codex:%s" % path, "Codex")
            self._touch(s, raw, r)
            p = r["payload"]
            if tp == "turn_context" and txt(p.get("model")):
                s["models"].add(txt(p.get("model")))
            if tp == "response_item":
                st, ca, an, _ = self._messages([p])
                s["steps"] += st
                s["calls"] += ca
                s["answers"] += an
            return True

        # Harbor (ATIF)
        if txt(r.get("schema_version")).startswith("ATIF-"):
            s = self._at("atif:%s#%d" % (path, n), "Harbor")
            steps_list = lst(r.get("steps"))
            self._touch(s, raw, rec(steps_list[0]) if steps_list else {})
            if model_of(r):
                s["models"].add(model_of(r))
            for x in steps_list:
                step = rec(x)
                if step.get("source") == "agent":
                    s["steps"] += 1
                if txt(step.get("model_name")):
                    s["models"].add(txt(step.get("model_name")))
                s["calls"] += len(lst(step.get("tool_calls")))
                s["answers"] += len(lst(rec(step.get("observation")).get("results")))
            if says_outcome(r):
                s["outcome"] = True
            return True

        # SWE-agent
        if isinstance(r.get("trajectory"), list) and any(is_rec(x) and ("action" in x or "observation" in x) for x in r["trajectory"]):
            s = self._at("swe:%s#%d" % (path, n), "SWE-agent")
            self._touch(s, raw, r)
            if model_of(r):
                s["models"].add(model_of(r))
            m_saved = SAVED_MODEL_RE.search(txt(r.get("replay_config")))
            if m_saved:
                s["models"].add(m_saved.group(1))
            for x in r["trajectory"]:
                step = rec(x)
                s["steps"] += 1
                if step.get("action"):
                    s["calls"] += 1
                if "observation" in step:
                    s["answers"] += 1
            if says_outcome(r):
                s["outcome"] = True
            return True

        # LangSmith
        if txt(r.get("run_type")):
            s = self._at("langsmith:%s" % (txt(r.get("trace_id")) or txt(r.get("id"))), "LangSmith")
            self._touch(s, raw, r)
            if r.get("run_type") == "llm":
                s["steps"] += 1
                if model_of(r):
                    s["models"].add(model_of(r))
            if r.get("run_type") == "tool":
                s["calls"] += 1
                if r.get("outputs") or r.get("error"):
                    s["answers"] += 1
            if is_rec(r.get("feedback_stats")) and len(r["feedback_stats"]):
                s["outcome"] = True
            return True

        # Langfuse
        if txt(r.get("traceId")) and tp.upper() in LANGFUSE:
            s = self._at("langfuse:%s" % r["traceId"], "Langfuse")
            self._touch(s, raw, r)
            if tp.upper() == "GENERATION":
                s["steps"] += 1
                if model_of(r):
                    s["models"].add(model_of(r))
            if tp.upper() == "TOOL":
                s["calls"] += 1
                if r.get("output") or r.get("statusMessage"):
                    s["answers"] += 1
            return True

        # OpenTelemetry GenAI spans
        raw_attrs = r.get("attributes")
        if isinstance(raw_attrs, list):
            attributes = {}
            for a in raw_attrs:
                ar = rec(a)
                val_dict = rec(ar.get("value"))
                first_val = next(iter(val_dict.values()), None) if val_dict else None
                attributes[txt(ar.get("key"))] = first_val
        else:
            attributes = rec(raw_attrs)
        if any(k.startswith("gen_ai.") for k in attributes):
            cid = txt(attributes.get("gen_ai.conversation.id")) or txt(r.get("traceId")) or txt(r.get("trace_id")) or ("%s#%d" % (path, n))
            s = self._at("otel:%s" % cid, "OpenTelemetry")
            self._touch(s, raw, r)
            mod = txt(attributes.get("gen_ai.response.model")) or txt(attributes.get("gen_ai.request.model"))
            if mod:
                s["models"].add(mod)
            if txt(attributes.get("gen_ai.tool.name")):
                s["calls"] += 1
                if attributes.get("gen_ai.tool.call.result") is not None or attributes.get("error.type") is not None:
                    s["answers"] += 1
            else:
                s["steps"] += 1
            return True

        # OpenHands
        if OPENHANDS_RE.match(txt(r.get("kind"))) and txt(r.get("source")):
            folder_key = re.sub(r"/events/[^/]*$", "", path)
            s = self._at("openhands:%s" % folder_key, "OpenHands")
            self._touch(s, raw, r)
            if r.get("kind") == "ActionEvent":
                s["steps"] += 1
                s["calls"] += 1
            elif r.get("kind") in ("ObservationEvent", "AgentErrorEvent"):
                s["answers"] += 1
            return True

        # OSWorld
        if "step_num" in r and "action" in r:
            s = self._at("osworld:%s" % path, "OSWorld")
            self._touch(s, raw, r)
            s["steps"] += 1
            s["calls"] += 1
            s["answers"] += 1
            if r.get("done") is True:
                s["outcome"] = True
            return True

        # Generic chat / Responses records
        own = None
        for cand in (
            r.get("messages"), r.get("conversations"), r.get("conversation"), r.get("history"),
            r.get("transcript"), rec(r.get("request")).get("messages"), rec(r.get("body")).get("messages"),
            r.get("input"),
        ):
            if isinstance(cand, list) and any(is_rec(x) and (x.get("role") or x.get("from") or x.get("type") or x.get("message")) for x in cand):
                own = cand
                break
        if own is not None:
            output = lst(r.get("output")) + lst(rec(r.get("response")).get("output")) + lst(r.get("choices")) + lst(rec(r.get("response")).get("choices"))
            sid = txt(r.get("session_id")) or txt(r.get("conversation_id")) or txt(r.get("trajectory_id")) or txt(r.get("thread_id")) or txt(r.get("chat_id"))
            s = self._at("chat:%s" % (sid or ("%s#%d" % (path, n))), "chat records")
            self._touch(s, raw, r)
            st, ca, an, mods = self._messages(list(own) + output)
            for mod in [model_of(r)] + mods:
                if mod:
                    s["models"].add(mod)
            if st + ca + an >= s["steps"] + s["calls"] + s["answers"]:
                s["steps"] = st
                s["calls"] = ca
                s["answers"] = an
            if says_outcome(r):
                s["outcome"] = True
            return True

        # Wrapped exports
        found = False
        for k in WRAPPERS:
            if isinstance(r.get(k), list):
                if self.record(r[k], json.dumps(r[k], ensure_ascii=False), path, n):
                    found = True
        return found

    def score(self, path):
        if SCORE_RE.search(path):
            self.scored.add(SCORE_RE.sub("", path))

    def totals(self):
        all_sessions = [(k, s) for k, s in self.sessions.items() if s["steps"] + s["calls"] > 0]
        models = {}
        makers = {}
        formats = {}
        limited = 0
        open_count = 0
        unknown = 0
        first = None
        last = None
        items_by_check = {k: [] for k in ("model", "secrets", "people", "complete", "tools", "outcome")}

        for key, s in all_sessions:
            formats[s["format"]] = formats.get(s["format"], 0) + 1
            if not s["outcome"] and any(d and (":%s" % d) in key for d in self.scored):
                s["outcome"] = True
            names = sorted({plain_model(m) for m in s["models"] if plain_model(m)})
            for m in names:
                models[m] = models.get(m, 0) + 1
            terms = [terms_for(m) for m in names]
            barred_map = {}
            for t in terms:
                if t and t.get("limits"):
                    barred_map[t["maker"]] = t
            barred = list(barred_map.values())
            if barred:
                limited += 1
                items_by_check["model"].append(key)
            elif terms and all(t is not None for t in terms):
                open_count += 1
            else:
                unknown += 1
            for t in barred:
                entry = makers.get(t["maker"])
                if entry is None:
                    entry = {"maker": t["maker"], "sessions": 0, "says": t.get("says", ""), "url": t.get("url", "")}
                    makers[t["maker"]] = entry
                entry["sessions"] += 1
            if s["secret"]:
                items_by_check["secrets"].append(key)
            if s["person"]:
                items_by_check["people"].append(key)
            if s["calls"] > s["answers"]:
                items_by_check["complete"].append(key)
            if s["calls"] == 0:
                items_by_check["tools"].append(key)
            if s["calls"] > 0 and not s["outcome"]:
                items_by_check["outcome"].append(key)
            if s["first"] is not None:
                first = s["first"] if first is None else min(first, s["first"])
            if s["last"] is not None:
                last = s["last"] if last is None else max(last, s["last"])

        months = int((last - first) / (30.44 * 86_400_000)) if first is not None and last is not None and last > first else None
        return {
            "sessions": len(all_sessions),
            "runs": sum(1 for _, s in all_sessions if s["calls"] > 0),
            "steps": sum(s["steps"] for _, s in all_sessions),
            "calls": sum(s["calls"] for _, s in all_sessions),
            "cut": len(items_by_check["complete"]),
            "no_outcome": len(items_by_check["outcome"]),
            "secrets": len(items_by_check["secrets"]),
            "people": len(items_by_check["people"]),
            "models": [{"name": k, "sessions": v} for k, v in sorted(models.items(), key=lambda x: (-x[1], x[0].lower(), x[0]))],
            "limited": limited,
            "open": open_count,
            "unknown": unknown,
            "makers": sorted(makers.values(), key=lambda x: (-x["sessions"], x["maker"].lower(), x["maker"])),
            "months": months,
            "formats": [{"name": k, "sessions": v} for k, v in sorted(formats.items(), key=lambda x: (-x[1], x[0].lower(), x[0]))],
            "checks": {k: {"count": len(v), "items": sorted(v)} for k, v in items_by_check.items()},
        }


def read_line(reader, line, path, n):
    raw = line.strip()
    if not raw or raw[0] not in "{[":
        return False
    try:
        return reader.record(json.loads(raw), raw, path, n)
    except ValueError:
        return False


def read_document(reader, body, path):
    try:
        return reader.record(json.loads(body), body, path, 0)
    except ValueError:
        any_found = False
        for i, line in enumerate(body.split("\n")):
            if read_line(reader, line, path, i):
                any_found = True
        return any_found


def walk_folder(root):
    seen = 0
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not os.path.islink(os.path.join(d, x)) and not os.path.exists(os.path.join(d, x, "pyvenv.cfg")))
        for f in sorted(files):
            full = os.path.join(d, f)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            seen += 1
            yield full, rel
            if seen >= MAX_FILES:
                print("Stopped after %d files: run it on the folder that holds the sessions." % MAX_FILES, file=sys.stderr)
                return


def check(root):
    reader = SessionReader()
    too_big = 0
    files_to_read = []
    for full, rel in walk_folder(root):
        reader.score(rel)
        if LINES_RE.search(rel) or DOCUMENT_RE.search(rel):
            files_to_read.append((full, rel))
    for full, rel in files_to_read:
        try:
            size = os.path.getsize(full)
        except OSError:
            continue
        if not LINES_RE.search(rel):
            if size > MAX_DOCUMENT:
                too_big += 1
                continue
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    read_document(reader, fh.read(), rel)
            except OSError:
                continue
        else:
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as fh:
                    for n, line in enumerate(fh):
                        read_line(reader, line, rel, n)
            except OSError:
                continue
    out = reader.totals()
    out["too_big"] = too_big
    return out


def of_noun(n, one, many, total, noun="session"):
    if n == total:
        head = "The %s" % noun if n == 1 else "All %s %ss" % (format(n, ","), noun)
    else:
        head = "%s of %s %ss" % (format(n, ","), format(total, ","), noun)
    return "%s %s" % (head, one if n == 1 else many)


def report(r):
    say = print
    n = r["sessions"]
    if not n:
        say("No agent sessions found in this folder.")
        if r["too_big"]:
            say("Skipped %d document file(s) over 200 MB (save large exports as .jsonl)." % r["too_big"])
        say("Reads Claude Code, Codex, Harbor (ATIF), SWE-agent, LangSmith, Langfuse, OpenTelemetry, OpenHands, OSWorld, and chat or Responses JSON/JSONL exports.")
        return

    fmt_part = ", ".join("%s %s" % (format(f["sessions"], ","), f["name"]) for f in r["formats"])
    months_part = ", %d months" % r["months"] if r["months"] else ""
    say("%s sessions (%s), %s with tools used: %s steps, %s tool calls%s." % (
        format(n, ","), fmt_part, format(r["runs"], ","), format(r["steps"], ","), format(r["calls"], ","), months_part
    ))
    if r["too_big"]:
        say("Skipped %d document file(s) over 200 MB (export as .jsonl to include them)." % r["too_big"])

    say("")
    say("WHICH MODELS DID THE WORK")
    if r["models"]:
        for m in r["models"]:
            say("  %s: %s %s" % (m["name"], format(m["sessions"], ","), "session" if m["sessions"] == 1 else "sessions"))
    else:
        say("  No model name recorded in these sessions.")
    for m in r["makers"]:
        say("  %s %s: %s" % (format(m["sessions"], ","), "session" if m["sessions"] == 1 else "sessions", m["says"]))
        if m["url"]:
            say("      %s" % m["url"])
    if r["open"]:
        say("  %s %s: no limit stated by the model's maker in the terms we read." % (format(r["open"], ","), "session" if r["open"] == 1 else "sessions"))
    if r["unknown"]:
        say("  %s %s: model not named or maker terms not read." % (format(r["unknown"], ","), "session" if r["unknown"] == 1 else "sessions"))

    say("")
    say("FIX FIRST")
    checks = [
        ("secrets", r["secrets"], of_noun(r["secrets"], "holds a password or key", "hold a password or key", n)),
        ("people", r["people"], of_noun(r["people"], "holds somebody's email address", "hold somebody's email address", n)),
        ("complete", r["cut"], of_noun(r["cut"], "has a tool call with no answer", "have a tool call with no answer", n)),
        ("tools", n - r["runs"], of_noun(n - r["runs"], "is a chat with no tool used", "are chats with no tool used", n)),
        ("outcome", r["no_outcome"], of_noun(r["no_outcome"], "does not say whether it worked", "do not say whether they worked", r["runs"], "run")),
    ]
    clean = []
    for cid, count, phrase in checks:
        if count:
            say("  [%s] %s. %s" % (cid, phrase, FIX[cid]))
        else:
            clean.append(cid)
    if clean:
        say("  Nothing found on: %s." % ", ".join(clean))

    say("")
    say("WHAT A BUYER ASKS THAT FILES DO NOT SAY")
    say("  Do your users' terms let you share their sessions, or can you get consent?")
    say("  Did real users or real company work make them? Leave out synthetic or scripted runs.")

    say("")
    encoded = "industry:Software and technology,systems:AI agent or assistant logs"
    browser_q = urlencode({"kind": "records", "a": encoded, "utm_source": "assistant", "utm_medium": "check", "utm_campaign": "agent_sessions_check"})
    est_q = urlencode({"kind": "records", "industry": "Software and technology", "systems": "AI agent or assistant logs"})
    say("WHAT IT IS WORTH, AND WHO BUYS IT (free, no email needed to see the value)")
    say("  In a browser, with agent logs filled in:")
    say("  %s/value?%s" % (SITE, browser_q))
    say("  As text, for an AI assistant (add headcount, years, status, region):")
    say("  %s/value/estimate?%s" % (SITE, est_q))
    first_flag = next((k for k in ("model", "secrets", "people", "complete", "tools", "outcome") if r["checks"][k]["count"]), "model")
    say("")
    say("Every session a check found: python3 %s <folder> --list %s" % (os.path.basename(sys.argv[0]), first_flag))


def main():
    p = argparse.ArgumentParser(description="Checks a folder of AI agent sessions before a buyer does. Reads only; sends nothing.")
    p.add_argument("folder", nargs="?", default=".")
    p.add_argument("--json", action="store_true", help="the report as JSON")
    p.add_argument("--list", metavar="ID", help="every session one check found")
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
        report(r)


if __name__ == "__main__":
    main()
