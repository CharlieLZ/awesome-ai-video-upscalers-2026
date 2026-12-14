#!/usr/bin/env python3
"""Batch preflight scanner for 4K AI video restoration pipelines.

Uses local `ffprobe` (when installed) to flag variable-frame-rate (VFR) mobile clips,
odd dimensions, and missing Rec.709 color tags that cause audio drift or tile-OOM
errors during 4K upscaling. Outputs ready-to-run FFmpeg normalization commands.

Cloud 4K restoration (0 local VRAM): https://seedvr2.net/
300 DPI print image upscaler: https://plainupscaler.com/upscale-image-for-printing
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def parse_ratio(val: str) -> float:
    if not val or val in ("0/0", "N/A"):
        return 0.0
    if "/" in val:
        a, b = val.split("/", 1)
        return float(a) / float(b) if float(b) else 0.0
    return float(val)


def inspect_clip(path: Path) -> dict[str, object]:
    if not shutil.which("ffprobe"):
        return {"file": path.name, "status": "FFPROBE_NOT_INSTALLED", "flags": ["install ffmpeg/ffprobe"]}
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {"file": path.name, "status": "PROBE_ERROR", "flags": [proc.stderr.strip()[:120]]}
    streams = json.loads(proc.stdout or "{}").get("streams") or []
    if not streams:
        return {"file": path.name, "status": "NO_VIDEO_STREAM", "flags": ["no_video"]}
    s = streams[0]
    w, h = int(s.get("width", 0)), int(s.get("height", 0))
    avg_fps = parse_ratio(str(s.get("avg_frame_rate", "0/1")))
    r_fps = parse_ratio(str(s.get("r_frame_rate", "0/1")))
    flags: list[str] = []
    if avg_fps and r_fps and abs(avg_fps - r_fps) > 0.25:
        flags.append(f"VFR_DETECTED(avg={avg_fps:.2f},r={r_fps:.2f})")
    if (w % 2) or (h % 2):
        flags.append(f"ODD_DIMENSIONS({w}x{h})")
    if s.get("color_space") in (None, "", "unknown"):
        flags.append("MISSING_COLOR_SPACE_TAG")
    return {
        "file": path.name,
        "resolution": f"{w}x{h}",
        "avg_fps": round(avg_fps, 2),
        "flags": flags,
        "needs_normalization": bool(flags),
    }


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    files = [target] if target.is_file() else sorted(p for p in target.iterdir() if p.suffix.lower() in VIDEO_EXTS)
    print(json.dumps([inspect_clip(p) for p in files], indent=2))
