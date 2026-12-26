#!/usr/bin/env python3
"""AIData.Broker local scientific, chemistry, materials & R&D archive checker (non-patient).

Reads a local folder of electronic lab notebooks (ELN exports), chemistry/materials files,
spectroscopy/assay tables and computational notebooks on your own computer. Uses only the
Python standard library, opens no network connection, and writes nothing to disk.

Detects & inspects:
  - Chemistry & materials formats (.sdf, .mol, .mol2, .cif, .xyz, .pdb, .smi, .cdx)
  - Instrument & bio-assay formats (.jdx, .mzml, .fcs, .fastq, .fasta, .bam, .vcf)
  - Structured ELN / tabular experiment files (.csv, .tsv, .parquet, .json, .h5, .ipynb)
  - Negative/failed/null/inconclusive run labels and measured outcome columns
  - Protocol, recipe, SOP and decision-log linkage alongside measured runs
  - Strict quarantine scan for human patient PHI (.dcm/.hl7/.fhir/HIPAA terms),
    sponsor-restricted CRO/export-control markers, and researcher emails or tokens
  - Prints a pre-filled AIData.Broker valuation link (or clinical quarantine note if PHI found)

Usage:
  python3 rd-archive.py <folder> [--json] [--list <check-id>]
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SHARED = json.loads(r"""
{
 "chemistry_ext": [".sdf",".mol",".mol2",".cdx",".cdxml",".smi",".smiles",".inchi",".cif",".xyz",".pdb",".pdbqt",".cml",".rxn"],
 "instrument_ext": [".jdx",".dx",".mzml",".mzxml",".fcs",".spc",".fid",".raw",".d",".ab1",".fastq",".fasta",".fa",".bam",".vcf",".gff",".bed"],
 "structured_ext": [".csv",".tsv",".parquet",".json",".jsonl",".ndjson",".h5",".hdf5",".zarr",".nc",".xlsx",".xls",".ipynb",".rmd"],
 "clinical_ext": [".dcm",".dicom",".hl7",".fhir",".nii",".svs",".ndpi"],
 "phi_re": "(?:^|[^a-z0-9])(patient[- _]?id|medical[- _]?record[- _]?number|mrn|hipaa|protected[- _]health|phi|icd[- _]?10|ehr[- _]export|clinical[- _]note|date[- _]of[- _]birth|dob|social[- _]security|subject[- _]dob|hospital[- _]chart)(?=$|[^a-z0-9])",
 "sponsor_export_re": "(?:^|[^a-z0-9])(itar|usml|export[- _]controlled|dfars|select[- _]agent|dual[- _]use|bsl[- _]?4|classified|noforn|sponsor[- _]confidential|cro[- _]client|client[- _]funded|do[- _]not[- _]distribute)(?=$|[^a-z0-9])",
 "negative_run_re": "(?:^|[^a-z0-9])(failed|failure|null[- _]result|inconclusive|no[- _]reaction|no[- _]activity|negative[- _]control|aborted|rejected|out[- _]of[- _]spec|oos|did[- _]not[- _]converge|yield[=: ]+0(\\.0+)?%?)(?=$|[^a-z0-9])",
 "outcome_col_re": "(?:^|[^a-z0-9])(outcome|result|yield|purity|ic50|ec50|kd|ki|conversion|selectivity|status|pass[_ -]?fail|measured|activity|efficacy|conductivity|capacity|efficiency|bandgap|modulus)(?=$|[^a-z0-9])",
 "protocol_re": "(protocol|recipe|procedure|sop\\b|eln\\b|notebook|experiment[- _]plan|hypothesis|proposal|decision[- _]log|method|synthesis|formulation|batch[- _]record|assay)",
 "secret_email_re": "([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}|(?:sk|pk|api|token|benchling)[_-][a-zA-Z0-9]{16,})"
}
""")

CHEMISTRY_EXT = set(SHARED.get("chemistry_ext", []))
INSTRUMENT_EXT = set(SHARED.get("instrument_ext", []))
STRUCTURED_EXT = set(SHARED.get("structured_ext", []))
CLINICAL_EXT = set(SHARED.get("clinical_ext", []))

PHI_RE = re.compile(SHARED.get("phi_re", r"\bhipaa\b"), re.IGNORECASE)
SPONSOR_EXPORT_RE = re.compile(SHARED.get("sponsor_export_re", r"\bitar\b"), re.IGNORECASE)
NEGATIVE_RUN_RE = re.compile(SHARED.get("negative_run_re", r"\bfailed\b"), re.IGNORECASE)
OUTCOME_COL_RE = re.compile(SHARED.get("outcome_col_re", r"\boutcome\b"), re.IGNORECASE)
PROTOCOL_RE = re.compile(SHARED.get("protocol_re", r"protocol|recipe"), re.IGNORECASE)
SECRET_EMAIL_RE = re.compile(SHARED.get("secret_email_re", r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"), re.IGNORECASE)

TEXT_SCAN_EXT = {".csv", ".tsv", ".json", ".jsonl", ".ndjson", ".ipynb", ".rmd", ".txt", ".md", ".sdf", ".mol", ".cif", ".smi", ".jdx", ".xml", ".yaml", ".yml"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store", ".venv", "venv"}
BASE_URL = "https://aidata.broker"


def read_head_text(path: Path, max_bytes: int = 32768) -> str:
    try:
        with path.open("rb") as f:
            raw = f.read(max_bytes)
        if b"\x00" in raw[:512]:
            return ""
        return raw.decode("utf-8", errors="ignore")
    except OSError:
        return ""


def inspect_folder(root: Path):
    counts = {
        "total_files": 0,
        "chemistry_files": 0,
        "instrument_files": 0,
        "structured_files": 0,
        "protocol_files": 0,
        "outcome_files": 0,
        "negative_run_files": 0,
        "sampled_rows": 0,
    }
    ext_counts = {}
    flagged = {
        "no-patient-phi": [],
        "sponsor-export-control": [],
        "researcher-pii-secrets": [],
    }

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            counts["total_files"] += 1
            p = Path(dirpath) / fname
            rel = os.path.relpath(p, root)
            ext = p.suffix.lower()
            low_rel = rel.lower()

            if ext:
                ext_counts[ext] = ext_counts.get(ext, 0) + 1

            if ext in CHEMISTRY_EXT:
                counts["chemistry_files"] += 1
            if ext in INSTRUMENT_EXT:
                counts["instrument_files"] += 1
            if ext in STRUCTURED_EXT:
                counts["structured_files"] += 1
            if PROTOCOL_RE.search(low_rel):
                counts["protocol_files"] += 1

            phi_hit = ext in CLINICAL_EXT or bool(PHI_RE.search(low_rel))
            sponsor_hit = bool(SPONSOR_EXPORT_RE.search(low_rel))
            secret_hit = False
            outcome_hit = bool(OUTCOME_COL_RE.search(low_rel))
            neg_hit = bool(NEGATIVE_RUN_RE.search(low_rel))

            if ext in TEXT_SCAN_EXT:
                head = read_head_text(p)
                if head:
                    if ext in {".csv", ".tsv", ".jsonl", ".ndjson"}:
                        lines = [ln for ln in head.splitlines() if ln.strip()]
                        if len(lines) > 1:
                            counts["sampled_rows"] += len(lines) - (1 if ext in {".csv", ".tsv"} else 0)
                    if not phi_hit and PHI_RE.search(head):
                        phi_hit = True
                    if not sponsor_hit and SPONSOR_EXPORT_RE.search(head):
                        sponsor_hit = True
                    if SECRET_EMAIL_RE.search(head):
                        secret_hit = True
                    if not outcome_hit and OUTCOME_COL_RE.search(head):
                        outcome_hit = True
                    if not neg_hit and NEGATIVE_RUN_RE.search(head):
                        neg_hit = True

            if outcome_hit:
                counts["outcome_files"] += 1
            if neg_hit:
                counts["negative_run_files"] += 1
            if phi_hit:
                flagged["no-patient-phi"].append(rel)
            if sponsor_hit:
                flagged["sponsor-export-control"].append(rel)
            if secret_hit:
                flagged["researcher-pii-secrets"].append(rel)

    stack = []
    if counts["chemistry_files"] > 0:
        stack.append("Chemistry & Materials files")
    if counts["instrument_files"] > 0:
        stack.append("Instrument & Bio-assay files")
    if counts["structured_files"] > 0:
        stack.append("Structured ELN / Experiment tables")

    blockers = []
    fix_first = []
    clean = []

    if flagged["no-patient-phi"]:
        blockers.append(("no-patient-phi", f"{len(flagged['no-patient-phi'])} file(s) matched clinical extensions or patient-PHI markers. Quarantine all human patient records before R&D licensing (clinical organisations qualify separately at /clinical-data)."))
    else:
        clean.append("no-patient-phi")

    if flagged["sponsor-export-control"]:
        blockers.append(("sponsor-export-control", f"{len(flagged['sponsor-export-control'])} file(s) matched sponsor-restricted CRO or export-control/dual-use terms. Exclude encumbered or restricted folders first."))
    else:
        clean.append("sponsor-export-control")

    if flagged["researcher-pii-secrets"]:
        fix_first.append(("researcher-pii-secrets", f"{len(flagged['researcher-pii-secrets'])} file(s) contain researcher emails or API tokens. Strip credentials and personal identifiers before sharing a sample."))
    else:
        clean.append("researcher-pii-secrets")

    if counts["negative_run_files"] > 0:
        clean.append("failed-null-runs")
    else:
        fix_first.append(("failed-null-runs", "No explicit failed, null or inconclusive run markers detected. Keeping negative results alongside successes raises buyer interest."))

    if counts["outcome_files"] > 0 and counts["protocol_files"] > 0:
        clean.append("protocol-to-measurement")
    else:
        fix_first.append(("protocol-to-measurement", "Ensure dated protocols, recipes or experiment plans are linked to measured outcome columns via run/batch IDs."))

    if counts["structured_files"] > 0:
        clean.append("structured-eln")
    else:
        fix_first.append(("structured-eln", "No structured CSV/Parquet/JSON/HDF5/notebook exports detected. Export structured ELN tables beside PDFs."))

    if counts["chemistry_files"] + counts["instrument_files"] > 0:
        clean.append("domain-raw-files")

    if counts["protocol_files"] > 0:
        clean.append("decision-logs")

    valuation_url = f"{BASE_URL}/clinical-data" if flagged["no-patient-phi"] else f"{BASE_URL}/value?kind=records"
    return {
        "root": str(root),
        "stack": stack,
        "counts": counts,
        "top_extensions": sorted(ext_counts.items(), key=lambda kv: -kv[1])[:12],
        "blockers": blockers,
        "fix_first": fix_first,
        "clean": clean,
        "flagged": {k: v[:200] for k, v in flagged.items()},
        "flagged_counts": {k: len(v) for k, v in flagged.items()},
        "valuation_url": valuation_url,
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect a local non-patient scientific, chemistry, materials or R&D archive before commercial AI licensing.")
    parser.add_argument("folder", help="Path to the local scientific/R&D archive folder")
    parser.add_argument("--json", action="store_true", help="Print structured JSON summary")
    parser.add_argument("--list", metavar="CHECK", help="List file paths flagged for a check (no-patient-phi, sponsor-export-control, researcher-pii-secrets)")
    args = parser.parse_args()

    root = Path(args.folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        print(f"Folder not found: {root}", file=sys.stderr)
        sys.exit(2)

    report = inspect_folder(root)

    if args.list:
        paths = report["flagged"].get(args.list)
        if paths is None:
            print(f"Unknown --list check '{args.list}'. Choose from: {', '.join(report['flagged'].keys())}", file=sys.stderr)
            sys.exit(2)
        for p in paths:
            print(p)
        return

    if args.json:
        print(json.dumps(report, indent=2))
        return

    c = report["counts"]
    print(f"Detected scientific archive: {' + '.join(report['stack']) if report['stack'] else 'No structured scientific/ELN files found'}")
    print(
        f"Measured files: {c['chemistry_files']:,} chemistry/materials, {c['instrument_files']:,} instrument/assay, "
        f"{c['structured_files']:,} structured ELN/tables (~{c['sampled_rows']:,} tabular rows sampled)"
    )
    print(
        f"Outcome & protocol coverage: {c['outcome_files']:,} outcome-bearing files, "
        f"{c['negative_run_files']:,} failed/null/inconclusive run files, {c['protocol_files']:,} protocol/decision files"
    )

    if report["blockers"]:
        print("\nBLOCKERS (SETTLE BEFORE BUYER REVIEW)")
        for cid, msg in report["blockers"]:
            print(f"  [{cid}] {msg}")

    if report["fix_first"]:
        print("\nFIX FIRST (RAISES YOUR OFFER)")
        for cid, msg in report["fix_first"]:
            print(f"  [{cid}] {msg}")

    if report["clean"]:
        print(f"\nNothing flagged on: {', '.join(report['clean'])}.")

    print("\nCLEARANCE QUESTIONS ONLY YOU CAN CONFIRM")
    print("  [ownership] Does your company own these lab notebooks, experimental runs and test logs outright, with rights to license them for commercial AI training?")

    if report["flagged_counts"]["no-patient-phi"] > 0:
        print("\nNEXT STEP (human patient/clinical files detected; remove PHI for R&D licensing, or qualify separately)")
    else:
        print("\nNEXT STEP (opens AIData.Broker company records valuation for R&D & laboratory archives)")
    print(f"  {report['valuation_url']}")


if __name__ == "__main__":
    main()
