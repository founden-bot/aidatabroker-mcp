#!/usr/bin/env python3
"""AIData.Broker local CAD, BIM, PCB & engineering archive checker.

Reads a local folder of CAD assemblies, BIM models, PCB layouts, CAM programs, BOMs,
simulation outputs and engineering drawings on your own computer. Uses only the Python
standard library, opens no network connection, and writes nothing to disk.

Detects & inspects:
  - Native parametric CAD (.sldprt, .sldasm, .ipt, .iam, .f3d, .prt, .catpart, .3dm, .fcstd)
  - BIM & AEC models (.rvt, .rfa, .pln, .nwd, .ifc, .dwg, .dxf)
  - Electronics & PCB layouts (.kicad_pcb, .kicad_sch, .pcbdoc, .schdoc, .brd, .gbr)
  - Flat exported meshes (.stl, .obj, .3mf, .ply) vs parametric feature-tree models
  - Paired BOMs, specs, FEA/simulation files, CAM toolpaths, QA/inspection logs and RFIs
  - ITAR / EAR / USML / defense export-control terms, customer-NDA markers and title-block emails
  - Prints a pre-filled AIData.Broker engineering designs valuation link

Usage:
  python3 cad-archive.py <folder> [--json] [--list <check-id>]
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SHARED = json.loads(r"""
{
 "native_cad_ext": [
  ".sldprt", ".sldasm", ".slddrw", ".ipt", ".iam", ".idw", ".f3d", ".f3z", ".prt", ".asm", ".drw", ".catpart", ".catproduct", ".catdrawing", ".par",
  ".psm", ".3dm", ".fcstd", ".scad"
 ],
 "bim_ext": [".rvt",".rfa",".rte",".pln",".nwd",".nwc",".nwf",".dgn"],
 "pcb_ext": [".kicad_pcb",".kicad_sch",".kicad_pro",".kicad_mod",".pcbdoc",".schdoc",".prjpcb",".brd",".sch",".dsn",".odb",".gbr",".ger",".drl"],
 "neutral_cad_ext": [".step",".stp",".iges",".igs",".ifc",".dwg",".dxf",".x_t",".x_b",".sat",".jt"],
 "mesh_ext": [".stl",".obj",".3mf",".ply",".fbx",".glb",".gltf"],
 "cam_ext": [".nc",".tap",".gcode",".ngc",".cnc",".mcam",".emcam",".hsm"],
 "sim_ext": [".inp",".rst",".fem",".bdf",".nas",".cas",".dat",".ans",".wbpj",".mph",".vtu",".vtk"],
 "doc_ext": [".csv",".tsv",".xlsx",".xls",".pdf",".docx",".json",".xml",".txt",".md"],
 "export_control_re": "(?:^|[^a-z0-9])(itar|usml|ear99\\s*exception|export[- _]controlled|dfars|mil[- _]std|mil[- _]spec|munitions|noforn|classified|cui|defense[- _]contract|weapons?|missile|ordnance|ballistic|tactical[- _]radar|cage[- _]?code)(?=$|[^a-z0-9])",
 "customer_nda_re": "(?:^|[^a-z0-9])(customer[- _]nda|client[- _]confidential|proprietary[- _]to[- _]customer|do[- _]not[- _]distribute|third[- _]party[- _]ip|oem[- _]supplied|mcmaster|misumi)(?=$|[^a-z0-9])",
 "bom_re": "(bom|bill[- _]of[- _]mat|parts[- _]list|spec(ification)?|tolerance|datasheet|material[- _]cert|calc(ulation)?s?)",
 "test_qa_re": "(fea|cfd|simulat|thermal|stress|fatigue|cmm|inspect|qa[- _]|qc[- _]|test[- _]report|validation|metrology|setup[- _]sheet|work[- _]order)",
 "rfi_re": "(rfi|submittal|change[- _]order|eco\\b|ecn\\b|daily[- _]log|as[- _]built|redline|transmittal|punch[- _]list)",
 "revision_re": "([._-]rev[._-]?[a-z0-9]+|[._-]v\\d{1,3}\\b|eco[- _]?\\d+|ecn[- _]?\\d+|revision[- _]history)",
 "email_re": "[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}"
}
""")

NATIVE_CAD_EXT = set(SHARED.get("native_cad_ext", []))
BIM_EXT = set(SHARED.get("bim_ext", []))
PCB_EXT = set(SHARED.get("pcb_ext", []))
NEUTRAL_CAD_EXT = set(SHARED.get("neutral_cad_ext", []))
MESH_EXT = set(SHARED.get("mesh_ext", []))
CAM_EXT = set(SHARED.get("cam_ext", []))
SIM_EXT = set(SHARED.get("sim_ext", []))
DOC_EXT = set(SHARED.get("doc_ext", []))

EXPORT_CONTROL_RE = re.compile(SHARED.get("export_control_re", r"\bitar\b"), re.IGNORECASE)
CUSTOMER_NDA_RE = re.compile(SHARED.get("customer_nda_re", r"customer[_ -]nda"), re.IGNORECASE)
BOM_RE = re.compile(SHARED.get("bom_re", r"bom"), re.IGNORECASE)
TEST_QA_RE = re.compile(SHARED.get("test_qa_re", r"fea|test"), re.IGNORECASE)
RFI_RE = re.compile(SHARED.get("rfi_re", r"rfi|submittal"), re.IGNORECASE)
REVISION_RE = re.compile(SHARED.get("revision_re", r"rev[a-z0-9]+"), re.IGNORECASE)
EMAIL_RE = re.compile(SHARED.get("email_re", r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"))

TEXT_HEADER_EXT = {".step", ".stp", ".iges", ".igs", ".ifc", ".dxf", ".kicad_pcb", ".kicad_sch", ".kicad_pro", ".scad", ".csv", ".tsv", ".txt", ".md", ".json", ".xml", ".nc", ".gcode"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store", ".venv", "venv"}
BASE_URL = "https://aidata.broker"


def read_head_text(path: Path, max_bytes: int = 16384) -> str:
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
        "native_cad": 0,
        "bim": 0,
        "pcb": 0,
        "neutral_cad": 0,
        "mesh_only": 0,
        "cam": 0,
        "sim": 0,
        "bom_specs": 0,
        "test_qa": 0,
        "rfi_submittals": 0,
        "revisions": 0,
    }
    ext_counts = {}
    schemas = set()
    flagged = {
        "export-control": [],
        "customer-nda": [],
        "title-block-pii": [],
        "mesh-only": [],
    }
    has_assembly = False
    has_pcb_pair = {"sch": False, "pcb": False}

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

            if ext in NATIVE_CAD_EXT:
                counts["native_cad"] += 1
                if ext in {".sldasm", ".iam", ".asm", ".catproduct"}:
                    has_assembly = True
            elif ext in BIM_EXT:
                counts["bim"] += 1
                has_assembly = True
            elif ext in PCB_EXT:
                counts["pcb"] += 1
                if ext in {".kicad_sch", ".schdoc", ".sch", ".dsn"}:
                    has_pcb_pair["sch"] = True
                if ext in {".kicad_pcb", ".pcbdoc", ".brd", ".gbr"}:
                    has_pcb_pair["pcb"] = True
            elif ext in NEUTRAL_CAD_EXT:
                counts["neutral_cad"] += 1
            elif ext in MESH_EXT:
                counts["mesh_only"] += 1
                flagged["mesh-only"].append(rel)
            elif ext in CAM_EXT:
                counts["cam"] += 1
            elif ext in SIM_EXT:
                counts["sim"] += 1

            if BOM_RE.search(low_rel):
                counts["bom_specs"] += 1
            if TEST_QA_RE.search(low_rel):
                counts["test_qa"] += 1
            if RFI_RE.search(low_rel):
                counts["rfi_submittals"] += 1
            if REVISION_RE.search(low_rel):
                counts["revisions"] += 1

            export_hit = bool(EXPORT_CONTROL_RE.search(low_rel))
            nda_hit = bool(CUSTOMER_NDA_RE.search(low_rel))
            email_hit = False

            if ext in TEXT_HEADER_EXT:
                head = read_head_text(p)
                if head:
                    if "ISO-10303-21" in head:
                        m = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", head, re.I)
                        if m:
                            schemas.add(m.group(1))
                    if not export_hit and EXPORT_CONTROL_RE.search(head):
                        export_hit = True
                    if not nda_hit and CUSTOMER_NDA_RE.search(head):
                        nda_hit = True
                    if EMAIL_RE.search(head):
                        email_hit = True

            if export_hit:
                flagged["export-control"].append(rel)
            if nda_hit:
                flagged["customer-nda"].append(rel)
            if email_hit:
                flagged["title-block-pii"].append(rel)

    if has_pcb_pair["sch"] and has_pcb_pair["pcb"]:
        has_assembly = True

    native_total = counts["native_cad"] + counts["bim"] + counts["pcb"]
    engineering_total = native_total + counts["neutral_cad"] + counts["mesh_only"] + counts["cam"] + counts["sim"]

    stack = []
    if counts["native_cad"] > 0:
        stack.append("Native Parametric CAD")
    if counts["bim"] > 0:
        stack.append("BIM / AEC Models")
    if counts["pcb"] > 0:
        stack.append("Electronics / PCB Layouts")
    if counts["neutral_cad"] > 0:
        stack.append("Neutral CAD / IFC / DWG")
    if counts["mesh_only"] > 0 and native_total == 0:
        stack.append("Mesh-only exports")

    fix_first = []
    blockers = []
    clean = []

    if flagged["export-control"]:
        blockers.append(("export-control", f"{len(flagged['export-control'])} file(s) matched ITAR/EAR/defense terms. Exclude all export-controlled projects before buyer review."))
    else:
        clean.append("export-control")

    if flagged["customer-nda"]:
        blockers.append(("customer-nda", f"{len(flagged['customer-nda'])} file(s) matched customer-NDA or third-party vendor library markers. Separate client IP from company-owned designs."))
    else:
        clean.append("customer-nda")

    if native_total == 0 and counts["mesh_only"] > 0:
        fix_first.append(("native-parametric", f"Only flat meshes ({counts['mesh_only']}) were found with zero native CAD/BIM/PCB files. Buyers pay much more for native parametric files with feature trees."))
    elif native_total > 0:
        clean.append("native-parametric")

    if flagged["title-block-pii"]:
        fix_first.append(("title-block-pii", f"{len(flagged['title-block-pii'])} file header(s) or BOMs contain email addresses. Scrub personal/client identifiers from title blocks and headers."))
    else:
        clean.append("title-block-pii")

    if counts["bom_specs"] == 0:
        fix_first.append(("paired-bom-specs", "No BOM or specification sheets detected alongside models. Pairing BOMs and specs raises offers."))
    else:
        clean.append("paired-bom-specs")

    if counts["sim"] == 0 and counts["test_qa"] == 0:
        fix_first.append(("simulation-test-results", "No FEA/CFD simulation or QA test sheets detected. Attach validation or test reports where kept."))
    else:
        clean.append("simulation-test-results")

    if counts["cam"] > 0 or counts["rfi_submittals"] > 0:
        clean.append("cam-inspection-rfi")

    if counts["revisions"] > 0:
        clean.append("revision-history")
    else:
        fix_first.append(("revision-history", "No revision-tagged files (Rev A/B, ECO/ECN) detected. Including design iterations raises buyer interest."))

    valuation_url = f"{BASE_URL}/value?kind=designs"
    return {
        "root": str(root),
        "stack": stack,
        "schemas": sorted(schemas),
        "counts": counts,
        "engineering_total": engineering_total,
        "has_assembly": has_assembly,
        "top_extensions": sorted(ext_counts.items(), key=lambda kv: -kv[1])[:12],
        "blockers": blockers,
        "fix_first": fix_first,
        "clean": clean,
        "flagged": {k: v[:200] for k, v in flagged.items()},
        "flagged_counts": {k: len(v) for k, v in flagged.items()},
        "valuation_url": valuation_url,
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect a local CAD, BIM, PCB or engineering design archive before commercial AI licensing.")
    parser.add_argument("folder", help="Path to the local engineering archive folder")
    parser.add_argument("--json", action="store_true", help="Print structured JSON summary")
    parser.add_argument("--list", metavar="CHECK", help="List file paths flagged for a check (export-control, customer-nda, title-block-pii, mesh-only)")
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
    print(f"Detected engineering stack: {' + '.join(report['stack']) if report['stack'] else 'No CAD/BIM/PCB files found'}")
    if report["schemas"]:
        print(f"STEP / IFC schemas: {', '.join(report['schemas'])}")
    print(
        f"Measured files: {c['native_cad']:,} native CAD, {c['bim']:,} BIM, {c['pcb']:,} PCB, "
        f"{c['neutral_cad']:,} neutral (.step/.ifc/.dwg/.dxf), {c['mesh_only']:,} mesh-only"
    )
    print(
        f"Paired engineering context: {c['bom_specs']:,} BOM/spec files, {c['sim'] + c['test_qa']:,} FEA/test/QA files, "
        f"{c['cam'] + c['rfi_submittals']:,} CAM/RFI/submittal files, {c['revisions']:,} revision-tagged files"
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
    print("  [ownership] Do you own these CAD assemblies, BIM models, PCB layouts and drawings outright, with rights to license them for commercial AI training?")

    print("\nNEXT STEP (opens AIData.Broker engineering designs valuation with CAD, PCB or PLM selected)")
    print(f"  {report['valuation_url']}")


if __name__ == "__main__":
    main()
