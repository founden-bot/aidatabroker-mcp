#!/usr/bin/env python3
"""AIData.Broker local robotics & multimodal archive checker.

Reads a local folder of robotics teleoperation, egocentric video, motion-capture or
multi-sensor recordings on your own computer. Uses only the Python standard library,
opens no network connection, and writes nothing to disk.

Detects & inspects:
  - LeRobot datasets (meta/info.json, Parquet episodes, MP4 camera views, tasks.jsonl)
  - RLDS / TFDS datasets (dataset_info.json, TFRecord shards)
  - ROS 2 / MCAP bags (.mcap, .bag, .db3, metadata.yaml duration & topics)
  - HDF5 trajectory archives (.h5 / .hdf5) and paired egocentric MP4/MOV + telemetry files
  - Camera calibration / URDF specs, multi-view / wrist / depth streams, and simulation flags
  - Prints a pre-filled AIData.Broker valuation link carrying only the summary answers

Usage:
  python3 robotics-archive.py <folder> [--json] [--kind teleop|raw|bulk] [--hours <number>]
"""

import argparse
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

SHARED = json.loads(r"""
{
 "container_ext": [".mcap",".bag",".db3",".hdf5",".h5",".tfrecord",".parquet",".zarr",".npz"],
 "video_ext": [".mp4",".mov",".mkv",".avi",".webm",".m4v"],
 "telemetry_ext": [".parquet",".hdf5",".h5",".mcap",".bag",".db3",".tfrecord",".csv",".tsv",".jsonl",".json",".npz"],
 "manifest_names": ["info.json","dataset_info.json","metadata.yaml","metadata.yml","episodes.jsonl","tasks.jsonl","stats.json","features.json"],
 "calibration_re": "(calib|intrinsic|extrinsic|camera[_-]?info|urdf|xacro|sensor[_-]?config|rig[_-]?spec)",
 "multiview_re": "(wrist|overhead|ego|head|chest|left[_-]?cam|right[_-]?cam|top[_-]?cam|front[_-]?cam|depth|rgbd|lidar|hand[_-]?pose|stereo)",
 "sim_re": "(isaac|mujoco|pybullet|gazebo|robosuite|maniskill|simulat|synthetic|habitat|sapien|genesis)",
 "hour_bands": [["<100",0],["100-1000",100],["1000-10000",1000],["10000+",10000]]
}
""")

CONTAINER_EXT = set(SHARED.get("container_ext", []))
VIDEO_EXT = set(SHARED.get("video_ext", []))
TELEMETRY_EXT = set(SHARED.get("telemetry_ext", []))
MANIFEST_NAMES = set(SHARED.get("manifest_names", []))
CALIBRATION_RE = re.compile(SHARED.get("calibration_re", r"calib|urdf"), re.IGNORECASE)
MULTIVIEW_RE = re.compile(SHARED.get("multiview_re", r"wrist|depth|ego"), re.IGNORECASE)
SIM_RE = re.compile(SHARED.get("sim_re", r"isaac|mujoco|simulat"), re.IGNORECASE)
HOUR_BANDS = SHARED.get("hour_bands", [["<100", 0], ["100-1000", 100], ["1000-10000", 1000], ["10000+", 10000]])

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store", ".venv", "venv"}
BASE_URL = "https://aidata.broker"


def hours_band(hours: float) -> str:
    chosen = HOUR_BANDS[0][0]
    for band_id, minimum in HOUR_BANDS:
        if hours >= minimum:
            chosen = band_id
    return chosen


def parse_lerobot_info(path: Path):
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    if not any(k in data for k in ("codebase_version", "total_episodes", "total_frames", "robot_type")):
        return None
    fps = data.get("fps") if isinstance(data.get("fps"), (int, float)) and data.get("fps", 0) > 0 else None
    total_episodes = data.get("total_episodes") if isinstance(data.get("total_episodes"), int) else None
    total_frames = data.get("total_frames") if isinstance(data.get("total_frames"), int) else None
    total_tasks = data.get("total_tasks") if isinstance(data.get("total_tasks"), int) else None
    robot_type = data.get("robot_type") if isinstance(data.get("robot_type"), str) else None
    features = data.get("features") if isinstance(data.get("features"), dict) else {}
    keys = list(features.keys())
    camera_keys = [
        k for k in keys
        if str((features.get(k) or {}).get("dtype", "")).lower() in ("video", "image")
        or re.search(r"image|camera|rgb|depth", k, re.I)
    ]
    has_action = any(re.search(r"action", k, re.I) for k in keys)
    has_state = any(re.search(r"state|joint|qpos|pose|eef|force|torque", k, re.I) for k in keys)
    est_hours = round((total_frames / fps) / 3600.0, 2) if (fps and total_frames) else None
    return {
        "format": "lerobot",
        "path": str(path),
        "robot_type": robot_type,
        "fps": fps,
        "total_episodes": total_episodes,
        "total_frames": total_frames,
        "total_tasks": total_tasks,
        "camera_keys": camera_keys,
        "has_action": has_action,
        "has_state": has_state,
        "estimated_hours": est_hours,
    }


def parse_rlds_info(path: Path):
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    if not any(k in data for k in ("splits", "fileFormat", "name")):
        return None
    episodes = 0
    for sp in data.get("splits", []) if isinstance(data.get("splits"), list) else []:
        if isinstance(sp, dict):
            lengths = sp.get("shardLengths") or []
            for n in lengths:
                try:
                    episodes += int(n)
                except (ValueError, TypeError):
                    pass
    return {
        "format": "rlds",
        "path": str(path),
        "name": data.get("name"),
        "file_format": data.get("fileFormat"),
        "episodes": episodes or None,
    }


def parse_ros_metadata(path: Path):
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")[:65536]
    except OSError:
        return None
    if "rosbag2_bagfile_information" not in text:
        return None
    storage = re.search(r"storage_identifier:\s*([^\s#]+)", text)
    nanos = re.search(r"duration:\s*\n\s*nanoseconds:\s*(\d+)", text)
    msgs = re.search(r"message_count:\s*(\d+)", text)
    topics = [m.group(1) for m in re.finditer(r"name:\s*([^\s#\n]+)", text) if m.group(1).startswith("/")]
    return {
        "format": "ros2",
        "path": str(path),
        "storage_id": storage.group(1) if storage else None,
        "duration_sec": int(nanos.group(1)) / 1e9 if nanos else None,
        "message_count": int(msgs.group(1)) if msgs else None,
        "topics": topics,
    }


def inspect_folder(root: Path):
    container_counts = {}
    video_files = 0
    telemetry_files = 0
    calibration_files = []
    multiview_hits = set()
    sim_hits = set()
    lerobot_infos = []
    rlds_infos = []
    ros_infos = []
    tasks_count = None
    total_files = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel_dir = os.path.relpath(dirpath, root)
        if MULTIVIEW_RE.search(rel_dir):
            multiview_hits.update(m.group(0).lower() for m in MULTIVIEW_RE.finditer(rel_dir))
        if SIM_RE.search(rel_dir):
            sim_hits.update(m.group(0).lower() for m in SIM_RE.finditer(rel_dir))

        for fname in filenames:
            total_files += 1
            p = Path(dirpath) / fname
            low = fname.lower()
            ext = p.suffix.lower()
            rel = os.path.relpath(p, root)

            if ext in CONTAINER_EXT:
                container_counts[ext] = container_counts.get(ext, 0) + 1
            if ext in VIDEO_EXT:
                video_files += 1
            if ext in TELEMETRY_EXT:
                telemetry_files += 1

            if CALIBRATION_RE.search(low) or ext in (".urdf", ".xacro"):
                calibration_files.append(rel)
            if MULTIVIEW_RE.search(low):
                multiview_hits.update(m.group(0).lower() for m in MULTIVIEW_RE.finditer(low))
            if SIM_RE.search(low):
                sim_hits.update(m.group(0).lower() for m in SIM_RE.finditer(low))

            if low == "info.json":
                info = parse_lerobot_info(p)
                if info:
                    lerobot_infos.append(info)
            elif low == "dataset_info.json":
                info = parse_rlds_info(p)
                if info:
                    rlds_infos.append(info)
            elif low in ("metadata.yaml", "metadata.yml"):
                info = parse_ros_metadata(p)
                if info:
                    ros_infos.append(info)
            elif low == "tasks.jsonl":
                try:
                    lines = [ln for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
                    tasks_count = max(tasks_count or 0, len(lines))
                except OSError:
                    pass

    measured_hours = 0.0
    total_episodes = 0
    detected_formats = []
    camera_keys = set()
    has_action = False
    has_state = False

    if lerobot_infos:
        detected_formats.append("LeRobot")
        for info in lerobot_infos:
            if info["estimated_hours"]:
                measured_hours += info["estimated_hours"]
            if info["total_episodes"]:
                total_episodes += info["total_episodes"]
            if info["total_tasks"]:
                tasks_count = max(tasks_count or 0, info["total_tasks"])
            camera_keys.update(info["camera_keys"])
            has_action = has_action or info["has_action"]
            has_state = has_state or info["has_state"]

    if rlds_infos:
        detected_formats.append("RLDS/TFDS")
        for info in rlds_infos:
            if info["episodes"]:
                total_episodes += info["episodes"]

    if ros_infos:
        detected_formats.append("ROS 2 / MCAP")
        for info in ros_infos:
            if info["duration_sec"]:
                measured_hours += info["duration_sec"] / 3600.0
            for t in info["topics"]:
                if re.search(r"joint|cmd_vel|action|twist|odom|imu|wrench|force", t, re.I):
                    has_action = True
                    has_state = True
                if re.search(r"image|camera|depth|lidar", t, re.I):
                    camera_keys.add(t)

    if container_counts.get(".mcap") or container_counts.get(".bag") or container_counts.get(".db3"):
        if "ROS 2 / MCAP" not in detected_formats:
            detected_formats.append("ROS / MCAP")
    if container_counts.get(".hdf5") or container_counts.get(".h5"):
        detected_formats.append("HDF5")
        has_action = True
        has_state = True
    if not detected_formats and video_files > 0:
        detected_formats.append("Video + sensor folder" if telemetry_files > 0 else "Video-only folder")

    inferred_kind = "teleop" if (has_action or has_state or any(k in container_counts for k in (".mcap", ".bag", ".hdf5", ".h5", ".parquet"))) else ("raw" if (len(calibration_files) > 0 or len(multiview_hits) >= 2) else "bulk")

    return {
        "total_files": total_files,
        "detected_formats": detected_formats,
        "container_counts": container_counts,
        "video_files": video_files,
        "telemetry_files": telemetry_files,
        "measured_hours": round(measured_hours, 2),
        "total_episodes": total_episodes,
        "tasks_count": tasks_count,
        "camera_keys": sorted(camera_keys),
        "has_action_or_state": has_action or has_state,
        "calibration_files": calibration_files[:10],
        "multiview_signals": sorted(multiview_hits),
        "simulation_signals": sorted(sim_hits),
        "inferred_kind": inferred_kind,
        "lerobot": lerobot_infos,
        "rlds": rlds_infos,
        "ros2": ros_infos,
    }


def valuation_url(hours: float, kind: str) -> str:
    band = hours_band(hours)
    answers = f"hours:{band},kind:{kind}"
    return f"{BASE_URL}/value?kind=robotics&a={urllib.parse.quote(answers, safe='')}&utm_source=cli&utm_medium=tool&utm_campaign=robotics_archive_check"


def main():
    ap = argparse.ArgumentParser(description="Inspect a local robotics or multimodal dataset archive before licensing.")
    ap.add_argument("folder", help="Path to the archive folder")
    ap.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    ap.add_argument("--kind", choices=["teleop", "raw", "bulk"], help="Override inferred recording kind")
    ap.add_argument("--hours", type=float, help="Override or supply total recorded hours when manifests omit duration")
    args = ap.parse_args()

    root = Path(args.folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        print(f"Error: folder not found: {root}", file=sys.stderr)
        sys.exit(1)

    report = inspect_folder(root)
    hours = args.hours if args.hours is not None else report["measured_hours"]
    kind = args.kind or report["inferred_kind"]
    link = valuation_url(hours, kind)

    if args.json:
        print(json.dumps({**report, "effective_hours": hours, "effective_kind": kind, "valuation_url": link, "robotics_catalog_url": f"{BASE_URL}/licensable-datasets/robotics", "buyer_intake_url": f"{BASE_URL}/acquire"}, indent=2))
        return

    fmt_str = ", ".join(report["detected_formats"]) or "Unrecognised layout"
    print(f"Detected format: {fmt_str}")
    scale_parts = []
    if report["total_episodes"]:
        scale_parts.append(f"{report['total_episodes']:,} episodes")
    if hours > 0:
        scale_parts.append(f"{hours} hours")
    if report["tasks_count"]:
        scale_parts.append(f"{report['tasks_count']:,} tasks")
    fallback_scale = f"{report['total_files']:,} files scanned (pass --hours <N> if duration is not in manifests)"
    print(f"Measured scale: {' · '.join(scale_parts) if scale_parts else fallback_scale}")
    print(f"Containers & media: {report['video_files']:,} video files, {report['telemetry_files']:,} telemetry/container files {report['container_counts'] or ''}".strip())
    print(f"Synchronized streams: {'action/state detected' if report['has_action_or_state'] else 'none detected in manifests'}; calibration files: {len(report['calibration_files'])}; camera/view signals: {len(report['camera_keys']) + len(report['multiview_signals'])}")

    fixes = []
    if not report["detected_formats"] or report["detected_formats"] == ["Video-only folder"]:
        fixes.append("  [standard-format] No LeRobot, RLDS, MCAP/ROS2 or HDF5 manifest found. Attach an episode manifest CSV/JSON with FPS, rig specs and task labels.")
    if not report["has_action_or_state"]:
        fixes.append("  [action-sync] No synchronized joint/action/IMU files detected. Pair state/action streams where recorded to capture teleoperation rates.")
    if not report["calibration_files"]:
        fixes.append("  [calibration] No camera intrinsics/extrinsics or URDF files detected. Attach calibration YAML/JSON and rig specs.")
    if report["simulation_signals"]:
        fixes.append(f"  [real-capture] Simulation-related names detected ({', '.join(report['simulation_signals'][:5])}). Separate simulated episodes from real-world capture before valuation.")

    print("\nFIX FIRST")
    if fixes:
        for line in fixes:
            print(line)
    else:
        print("  Technical container, action/state sync and calibration signals look in order.")

    print("\nCLEARANCE QUESTIONS ONLY YOU CAN CONFIRM")
    print("  [ownership] Do you own the recordings outright, with rights to license them for commercial AI training?")
    print("  [site-clearance] Are filmed workplaces/homes cleared, with no customer trade secrets or export-controlled equipment in frame?")
    print("  [worker-consent] Did every operator and filmed person agree in writing to commercial AI training?")

    print("\nNEXT STEP (opens AIData.Broker valuation with your measured scale filled in)")
    print(f"  {link}")
    print("\nBUYER & COMPLIANCE REFERENCES")
    print(f"  Commercial robot datasets & licences: {BASE_URL}/licensable-datasets/robotics")
    print(f"  Buyer sourcing & Market Data Licence: {BASE_URL}/acquire")


if __name__ == "__main__":
    main()
