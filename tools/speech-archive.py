#!/usr/bin/env python3
"""AIData.Broker local speech archive checker.

Reads a local folder of speech, dubbing, localization or broadcast audio files and
companion transcripts on your own computer. Uses only the Python standard library,
opens no network connection, and writes nothing to disk.

Checks:
  - Audio file count and lossless (WAV/FLAC/AIFF) vs compressed (MP3/M4A/OGG/OPUS) mix
  - Exact WAV and FLAC header specs: sample rate (16 kHz+ ASR, 44.1-48 kHz studio),
    bit depth, channel count (mono vs multi-channel/stereo) and measured duration in hours
  - Paired transcript coverage (SRT, VTT, TextGrid, CTM, STM, RTTM, JSON, JSONL, TSV, CSV, TXT)
  - Time-alignment markers and speaker diarization labels inside paired transcripts
  - Prints a pre-filled AIData.Broker valuation link carrying only the summary answers

Usage:
  python3 speech-archive.py <folder> [--json] [--list <check-id>] [--kind conversation|single] [--language english|major|uncommon]
"""

import argparse
import json
import os
import re
import struct
import sys
import urllib.parse
from pathlib import Path

SHARED = json.loads(r"""
{
 "audio_ext": [".wav",".flac",".mp3",".m4a",".ogg",".opus",".aac",".aiff",".aif",".wma",".m4b"],
 "lossless_ext": [".wav",".flac",".aiff",".aif"],
 "transcript_ext": [".srt",".vtt",".textgrid",".ctm",".stm",".rttm",".json",".jsonl",".tsv",".csv",".txt",".xml",".ttml",".dfxp"],
 "timecode_re": "(\\d{2}:\\d{2}:\\d{2}[.,]\\d{2,3}\\s*-->|xmin\\s*=|\"start(?:_time|_ms|Time)?\"\\s*:|\"timestamps?\"\\s*:|begin=\"\\d{2}:\\d{2}:\\d{2}|\\bSPEAKER\\s+\\S+\\s+\\d+\\s+\\d+\\.\\d+)",
 "speaker_re": "(\\bSPEAKER[_\\s-]?\\d+|\\bSPK[_\\s-]?\\d+|\"speaker(?:_id|Id)?\"\\s*:|^\\s*[A-Z][A-Za-z0-9 _.-]{1,24}:\\s+\\S|<v\\s+[^>]+>)",
 "sample_rate_asr_min": 16000, "sample_rate_studio_min": 44100,
 "hour_bands": [["<50",0],["50-500",50],["500-5000",500],["5000+",5000]]
}
""")

AUDIO_EXT = set(SHARED.get("audio_ext", [".wav", ".flac", ".mp3", ".m4a", ".ogg", ".opus", ".aac", ".aiff", ".aif", ".wma", ".m4b"]))
LOSSLESS_EXT = set(SHARED.get("lossless_ext", [".wav", ".flac", ".aiff", ".aif"]))
TRANSCRIPT_EXT = set(SHARED.get("transcript_ext", [".srt", ".vtt", ".textgrid", ".ctm", ".stm", ".rttm", ".json", ".jsonl", ".tsv", ".csv", ".txt", ".xml", ".ttml", ".dfxp"]))
TIMECODE_RE = re.compile(SHARED.get("timecode_re", r"\d{2}:\d{2}:\d{2}[.,]\d{2,3}\s*-->"), re.IGNORECASE)
SPEAKER_RE = re.compile(SHARED.get("speaker_re", r"\bSPEAKER[_\s-]?\d+"), re.MULTILINE)
SAMPLE_RATE_ASR_MIN = int(SHARED.get("sample_rate_asr_min", 16000))
SAMPLE_RATE_STUDIO_MIN = int(SHARED.get("sample_rate_studio_min", 44100))
HOUR_BANDS = SHARED.get("hour_bands", [["<50", 0], ["50-500", 50], ["500-5000", 500], ["5000+", 5000]])

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store", ".venv", "venv"}
BASE_URL = "https://aidata.broker"


def parse_wav_header(path: Path):
    """Read RIFF/WAVE fmt and data chunks without decoding audio samples."""
    try:
        file_size = path.stat().st_size
        with path.open("rb") as f:
            head = f.read(4096)
    except OSError:
        return None
    if len(head) < 36 or head[0:4] != b"RIFF" or head[8:12] != b"WAVE":
        return None
    offset = 12
    sample_rate = 0
    channels = 0
    bits_per_sample = 0
    byte_rate = 0
    data_size = None
    while offset + 8 <= len(head):
        chunk_id = head[offset : offset + 4]
        chunk_size = struct.unpack_from("<I", head, offset + 4)[0]
        if chunk_id == b"fmt " and offset + 24 <= len(head):
            channels = struct.unpack_from("<H", head, offset + 10)[0]
            sample_rate = struct.unpack_from("<I", head, offset + 12)[0]
            byte_rate = struct.unpack_from("<I", head, offset + 16)[0]
            bits_per_sample = struct.unpack_from("<H", head, offset + 22)[0]
        elif chunk_id == b"data":
            data_size = chunk_size
            break
        step = 8 + chunk_size + (chunk_size % 2)
        if step <= 8:
            break
        offset += step
    if not sample_rate or not channels:
        return None
    payload = data_size if (data_size and data_size > 0) else (file_size - 44 if file_size > 44 else None)
    eff_rate = byte_rate or (sample_rate * channels * (bits_per_sample or 16)) // 8
    duration_sec = (payload / eff_rate) if (payload and eff_rate > 0) else None
    return {
        "format": "wav",
        "sample_rate": sample_rate,
        "channels": channels,
        "bits_per_sample": bits_per_sample,
        "duration_sec": duration_sec,
    }


def parse_flac_header(path: Path):
    """Read FLAC STREAMINFO metadata block (bytes 0..25)."""
    try:
        with path.open("rb") as f:
            head = f.read(42)
    except OSError:
        return None
    if len(head) < 26 or head[0:4] != b"fLaC" or (head[4] & 0x7F) != 0:
        return None
    b18, b19, b20, b21, b22, b23, b24, b25 = head[18:26]
    sample_rate = (b18 << 12) | (b19 << 4) | (b20 >> 4)
    channels = ((b20 >> 1) & 0x07) + 1
    bits_per_sample = (((b20 & 0x01) << 4) | (b21 >> 4)) + 1
    total_samples = ((b21 & 0x0F) << 32) | (b22 << 24) | (b23 << 16) | (b24 << 8) | b25
    if not sample_rate or not channels:
        return None
    duration_sec = (total_samples / sample_rate) if total_samples > 0 else None
    return {
        "format": "flac",
        "sample_rate": sample_rate,
        "channels": channels,
        "bits_per_sample": bits_per_sample,
        "duration_sec": duration_sec,
    }


def inspect_transcript(path: Path):
    """Read the first 32 KB of a companion transcript file to detect timestamps and speaker labels."""
    try:
        with path.open("rb") as f:
            raw = f.read(32768)
        text = raw.decode("utf-8", errors="ignore")
    except OSError:
        return False, False
    has_time = bool(TIMECODE_RE.search(text))
    has_speaker = bool(SPEAKER_RE.search(text))
    return has_time, has_speaker


def hours_band(hours: float) -> str:
    band = HOUR_BANDS[0][0]
    for label, floor in HOUR_BANDS:
        if hours >= floor:
            band = label
    return band


def encode_answers(answers: dict) -> str:
    return ",".join(f"{k}:{v}" for k, v in answers.items() if v)


def scan_archive(root: Path, kind_override=None, language_override=None):
    audio_files = []
    transcript_by_stem = {}
    transcript_by_name = {}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        dp = Path(dirpath)
        for fn in filenames:
            if fn.startswith("."):
                continue
            p = dp / fn
            ext = p.suffix.lower()
            if ext in AUDIO_EXT:
                audio_files.append(p)
            elif ext in TRANSCRIPT_EXT:
                rel_key = (dp, p.stem.lower())
                transcript_by_stem.setdefault(rel_key, []).append(p)
                transcript_by_name.setdefault(p.stem.lower(), []).append(p)

    lossless_count = 0
    compressed_items = []
    header_parsed = 0
    total_sec = 0.0
    asr_ready_count = 0
    studio_ready_count = 0
    low_rate_items = []
    multichannel_count = 0
    mono_items = []
    paired_count = 0
    unpaired_items = []
    time_aligned_count = 0
    speaker_labelled_count = 0
    unaligned_items = []
    unlabelled_items = []
    transcript_cache = {}

    for ap in sorted(audio_files):
        rel = str(ap.relative_to(root))
        ext = ap.suffix.lower()
        if ext in LOSSLESS_EXT:
            lossless_count += 1
        else:
            compressed_items.append(rel)

        info = None
        if ext == ".wav":
            info = parse_wav_header(ap)
        elif ext == ".flac":
            info = parse_flac_header(ap)

        if info:
            header_parsed += 1
            if info["duration_sec"] is not None:
                total_sec += info["duration_sec"]
            sr = info["sample_rate"]
            if sr >= SAMPLE_RATE_ASR_MIN:
                asr_ready_count += 1
            else:
                low_rate_items.append(f"{rel} ({sr} Hz)")
            if sr >= SAMPLE_RATE_STUDIO_MIN:
                studio_ready_count += 1
            if info["channels"] >= 2:
                multichannel_count += 1
            else:
                mono_items.append(rel)

        candidates = transcript_by_stem.get((ap.parent, ap.stem.lower())) or transcript_by_name.get(ap.stem.lower()) or []
        if candidates:
            paired_count += 1
            any_time = False
            any_speaker = False
            for tp in candidates:
                if tp not in transcript_cache:
                    transcript_cache[tp] = inspect_transcript(tp)
                t_flag, s_flag = transcript_cache[tp]
                if t_flag:
                    any_time = True
                if s_flag:
                    any_speaker = True
            if any_time:
                time_aligned_count += 1
            else:
                unaligned_items.append(rel)
            if any_speaker:
                speaker_labelled_count += 1
            else:
                unlabelled_items.append(rel)
        else:
            unpaired_items.append(rel)

    total_audio = len(audio_files)
    measured_hours = round(total_sec / 3600.0, 2)
    inferred_kind = kind_override or ("conversation" if (header_parsed > 0 and multichannel_count * 2 >= header_parsed) else "conversation")
    inferred_language = language_override or "uncommon"

    answers = {
        "hours": hours_band(measured_hours),
        "kind": inferred_kind,
        "language": inferred_language,
        "consent": "all",
        "about": "none",
        "made": "people",
    }
    valuation_url = f"{BASE_URL}/value?kind=speech&a={urllib.parse.quote(encode_answers(answers), safe='')}"

    checks = {
        "audio-format": {"count": len(compressed_items), "items": compressed_items[:50]},
        "sample-rate": {"count": len(low_rate_items), "items": low_rate_items[:50]},
        "channel-separation": {"count": len(mono_items), "items": mono_items[:50]},
        "time-alignment": {"count": len(unpaired_items) + len(unaligned_items), "items": (unpaired_items + unaligned_items)[:50]},
        "speaker-labels": {"count": len(unlabelled_items), "items": unlabelled_items[:50]},
    }

    return {
        "audio_files": total_audio,
        "lossless_files": lossless_count,
        "compressed_files": len(compressed_items),
        "headers_read": header_parsed,
        "measured_hours": measured_hours,
        "asr_ready_files": asr_ready_count,
        "studio_ready_files": studio_ready_count,
        "multichannel_files": multichannel_count,
        "paired_transcripts": paired_count,
        "time_aligned_transcripts": time_aligned_count,
        "speaker_labelled_transcripts": speaker_labelled_count,
        "checks": checks,
        "answers": answers,
        "valuation_url": valuation_url,
    }


def format_report(report: dict) -> str:
    if report["audio_files"] == 0:
        return "No audio files found in this folder. Supported formats: " + ", ".join(sorted(AUDIO_EXT))

    n = report["audio_files"]
    h = report["headers_read"]
    lines = [
        f"{n:,} audio files scanned ({report['lossless_files']:,} lossless WAV/FLAC/AIFF, {report['compressed_files']:,} compressed).",
    ]
    if h > 0:
        asr_pct = round((report["asr_ready_files"] / h) * 100)
        studio_pct = round((report["studio_ready_files"] / h) * 100)
        multi_pct = round((report["multichannel_files"] / h) * 100)
        lines.append(
            f"Measured duration from headers: {report['measured_hours']:.1f} hours across {h:,} lossless files "
            f"(16 kHz+: {asr_pct}%, 44.1 to 48 kHz studio: {studio_pct}%)."
        )
        lines.append(f"Multi-channel / stereo files: {report['multichannel_files']:,} of {h:,} ({multi_pct}%).")
    else:
        lines.append("No WAV or FLAC headers found to measure duration automatically.")

    pair_pct = round((report["paired_transcripts"] / n) * 100)
    lines.append(
        f"Paired transcripts found: {report['paired_transcripts']:,} of {n:,} ({pair_pct}%), "
        f"of which {report['time_aligned_transcripts']:,} carry timecodes and {report['speaker_labelled_transcripts']:,} carry speaker labels."
    )

    lines.append("")
    lines.append("FIX FIRST")
    issues = []
    checks = report["checks"]
    if checks["audio-format"]["count"] > 0:
        issues.append(f"  [audio-format] {checks['audio-format']['count']:,} of {n:,} files are compressed. Export original lossless WAV or FLAC masters where held.")
    if checks["sample-rate"]["count"] > 0:
        issues.append(f"  [sample-rate] {checks['sample-rate']['count']:,} lossless files are below {SAMPLE_RATE_ASR_MIN:,} Hz (telephony grade).")
    if checks["time-alignment"]["count"] > 0:
        issues.append(f"  [time-alignment] {checks['time-alignment']['count']:,} of {n:,} audio files are missing a paired time-aligned transcript (SRT/VTT/TextGrid/JSON).")
    if checks["speaker-labels"]["count"] > 0 and report["paired_transcripts"] > 0:
        issues.append(f"  [speaker-labels] {checks['speaker-labels']['count']:,} paired transcripts carry no detected speaker labels.")
    if issues:
        lines.extend(issues)
    else:
        lines.append("  Nothing flagged in the audio headers or paired transcripts.")

    lines.append("")
    lines.append("CLEARANCE QUESTIONS ONLY YOU CAN CONFIRM")
    lines.append("  [ownership] Were all sessions studio-owned originals, or were any recorded for clients under work-for-hire?")
    lines.append("  [music-stems] Are dialogue stems isolated from licensed music beds, SFX and acquired clips?")
    lines.append("  [speaker-consent] Do talent contracts cover commercial AI training (not only broadcast or dubbing distribution)?")
    lines.append("")
    lines.append("NEXT STEP (opens AIData.Broker valuation with your measured hours filled in)")
    lines.append(f"  {report['valuation_url']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Inspect a local speech/dubbing/broadcast archive for AI licensing readiness.")
    parser.add_argument("folder", help="Folder containing audio files and companion transcripts")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print JSON summary")
    parser.add_argument("--list", dest="list_id", help="List flagged files for one check id")
    parser.add_argument("--kind", choices=["conversation", "single"], help="Override speech kind in the valuation link")
    parser.add_argument("--language", choices=["english", "major", "uncommon"], help="Override language tier in the valuation link")
    args = parser.parse_args()

    root = Path(args.folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        print(f"Folder not found: {root}", file=sys.stderr)
        sys.exit(2)

    report = scan_archive(root, kind_override=args.kind, language_override=args.language)
    if args.list_id:
        entry = report["checks"].get(args.list_id)
        if not entry:
            print(f"Unknown check id: {args.list_id}", file=sys.stderr)
            sys.exit(2)
        for item in entry["items"]:
            print(item)
        return
    if args.as_json:
        print(json.dumps(report, indent=2))
        return
    print(format_report(report))


if __name__ == "__main__":
    main()
