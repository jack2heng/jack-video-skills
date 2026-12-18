#!/usr/bin/env python3
"""Probe a video, report display rotation, and optionally measure/decode it.

Standard library only. No source mutation or encoder installation.
"""
import tempfile
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys


def binary(name, override=None):
    requested = override
    if requested:
        expanded = str(Path(requested).expanduser())
        result = shutil.which(expanded) if os.sep not in expanded else expanded
        if result and Path(result).is_file() and os.access(result, os.X_OK):
            return result
        raise ValueError("Configured executable unavailable: " + expanded)
    result = shutil.which(name)
    local = Path.home() / ".local" / "bin" / name
    if result:
        return result
    if local.is_file() and os.access(local, os.X_OK):
        return str(local)
    raise ValueError("Cannot find " + name + "; pass --" + name)


def checked(command):
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError("Media tool failed: " + (result.stderr or result.stdout)[-1200:])
    return result


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def geometry(stream):
    raw = (stream.get("tags") or {}).get("rotate", 0)
    for row in stream.get("side_data_list") or []:
        if "rotation" in row:
            raw = row["rotation"]
            break
    try:
        rotation = float(raw)
        if not math.isfinite(rotation):
            raise ValueError()
    except (ValueError, TypeError):
        rotation = 0.0
    width, height = stream.get("width"), stream.get("height")
    quarter_turns = round(rotation / 90)
    orthogonal = abs(rotation - quarter_turns * 90) < 0.01
    if width and height and orthogonal and quarter_turns % 2:
        display = {"width": height, "height": width}
    elif orthogonal:
        display = {"width": width, "height": height}
    else:
        display = None
    return {
        "coded_width": width,
        "coded_height": height,
        "rotation_degrees": rotation,
        "display_dimensions": display,
        "sample_aspect_ratio": stream.get("sample_aspect_ratio"),
        "note": "Rotation dimensions only; inspect a real frame for layout and non-square pixels."
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", help="JSON report path; stdout when omitted")
    ap.add_argument("--ffprobe")
    ap.add_argument("--ffmpeg")
    ap.add_argument("--hash", action="store_true")
    ap.add_argument("--measure-audio", action="store_true")
    ap.add_argument("--decode", action="store_true")
    args = ap.parse_args()
    source = Path(args.src).expanduser().resolve(strict=True)
    if not source.is_file():
        raise ValueError("Source must be a regular file")
    output = Path(args.out).expanduser().resolve() if args.out else None
    if output and output.exists():
        raise ValueError("Report file already exists. Choose a new output path.")
    if output and (output == source or output.suffix.lower() != ".json"):
        raise ValueError("--out must be a distinct .json report, never the source media")
    probe = json.loads(checked([
        binary("ffprobe", args.ffprobe), "-v", "error",
        "-show_format", "-show_streams", "-of", "json", str(source)
    ]).stdout)
    videos = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    audio = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
    report = {
        "source": source.name,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "size_bytes": source.stat().st_size,
        "duration_seconds": float(probe.get("format", {}).get("duration", 0)),
        "video": [dict(geometry(s), codec=s.get("codec_name"), fps=s.get("avg_frame_rate"))
                  for s in videos],
        "audio": [{"codec": s.get("codec_name"), "sample_rate": s.get("sample_rate"),
                   "channels": s.get("channels")} for s in audio],
        "decode": "not_requested",
        "audio_measurement": "not_requested",
        "subjective_audio_review": "not_performed_by_this_script",
        "user_acceptance": "not_determined_by_this_script"
    }
    if args.hash:
        report["sha256"] = digest(source)
    if args.decode or args.measure_audio:
        ffmpeg = binary("ffmpeg", args.ffmpeg)
        if args.decode:
            checked([ffmpeg, "-v", "error", "-xerror", "-nostdin", "-i", str(source), "-map", "0:v?", "-map", "0:a?", "-f", "null", "-"])
            report["decode"] = "passed_entire_file"
        if args.measure_audio:
            if not audio:
                report["audio_measurement"] = {"status": "no_audio_stream"}
            else:
                result = checked([
                    ffmpeg, "-hide_banner", "-nostats", "-nostdin", "-i", str(source),
                    "-map", "0:a:0", "-vn", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"
                ])
                begin = result.stderr.rfind("{")
                if begin < 0:
                    raise ValueError("No loudnorm measurement object returned")
                measured, _ = json.JSONDecoder().raw_decode(result.stderr[begin:])
                report["audio_measurement"] = {
                    "status": "measured_first_audio_stream",
                    "integrated_lufs": measured["input_i"],
                    "true_peak_dbtp": measured["input_tp"],
                    "loudness_range_lu": measured["input_lra"],
                    "threshold_lufs": measured["input_thresh"],
                    "note": "Measured input_* only; no processing applied or subjective listening."
                }
    serialized = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        staged = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=output.parent,
                                             prefix=output.name + ".", suffix=".tmp",
                                             delete=False) as stream:
                staged = Path(stream.name)
                stream.write(serialized)
            os.replace(staged, output)
        finally:
            if staged is not None:
                staged.unlink(missing_ok=True)
    print(serialized, end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
