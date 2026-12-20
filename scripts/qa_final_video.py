#!/usr/bin/env python3
"""
Hard-blocking final MP4 & SRT quality gate for annual-report-film (v1.1).
Catches PPT-like frozen slideshows, low-bitrate static renders, mid-film black flashes,
flat/lifeless audio (low LRA), zero-intro instant talking, and trailing SRT punctuation.

Usage:
  python3 scripts/qa_final_video.py --video <final.mp4> [--srt <final.srt>]

Exit codes:
  0 = ALL HARD GATES PASSED (safe to deliver after 25-panel visual inspection)
  1 = ONE OR MORE HARD GATES FAILED (DO NOT DELIVER; fix failures first!)
"""
import argparse
import json
import os
import re
import subprocess
import sys


def run_cmd(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def probe_video(video_path: str):
    rc, out, err = run_cmd(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            video_path,
        ]
    )
    if rc != 0:
        raise RuntimeError(f"ffprobe failed: {err.strip()}")
    data = json.loads(out)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    if not v_stream or not a_stream:
        raise RuntimeError("Missing video or audio stream in final MP4.")

    v_dur = float(v_stream.get("duration") or fmt.get("duration") or 0.0)
    a_dur = float(a_stream.get("duration") or fmt.get("duration") or 0.0)
    total_dur = max(v_dur, a_dur, float(fmt.get("duration") or 0.0))
    v_bps = float(v_stream.get("bit_rate") or 0.0)
    if v_bps <= 0 and total_dur > 0:
        file_bytes = float(fmt.get("size") or os.path.getsize(video_path))
        a_bps = float(a_stream.get("bit_rate") or 192000.0)
        v_bps = max(0.0, (file_bytes * 8.0 / total_dur) - a_bps)

    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "fps_raw": v_stream.get("avg_frame_rate", ""),
        "pix_fmt": v_stream.get("pix_fmt", ""),
        "v_dur": v_dur,
        "a_dur": a_dur,
        "dur": total_dur,
        "av_diff": abs(v_dur - a_dur),
        "v_mbps": v_bps / 1_000_000.0,
        "size_mb": float(fmt.get("size") or os.path.getsize(video_path)) / (1024 * 1024),
    }


def detect_freeze(video_path: str, total_dur: float, noise: float = 0.002, min_dur: float = 1.5):
    _, _, err = run_cmd(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            video_path,
            "-vf",
            f"freezedetect=n={noise}:d={min_dur}",
            "-an",
            "-f",
            "null",
            "-",
        ]
    )
    durs = [float(m) for m in re.findall(r"freeze_duration:\s*([0-9.]+)", err)]
    starts = [float(m) for m in re.findall(r"freeze_start:\s*([0-9.]+)", err)]
    # Handle trailing freeze that runs until EOF without freeze_duration line
    if len(starts) > len(durs) and total_dur > starts[-1]:
        durs.append(max(0.0, total_dur - starts[-1]))
    frozen_sec = sum(durs)
    pct = (frozen_sec / total_dur * 100.0) if total_dur > 0 else 0.0
    return len(durs), frozen_sec, pct


def detect_black_flashes(video_path: str, total_dur: float, edge_margin: float = 1.5):
    _, _, err = run_cmd(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            video_path,
            "-vf",
            "blackdetect=d=0.05:pix_th=0.08",
            "-an",
            "-f",
            "null",
            "-",
        ]
    )
    mid_flashes = []
    for m in re.finditer(
        r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)", err
    ):
        bs, be, bd = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if bs > edge_margin and be < max(edge_margin, total_dur - edge_margin):
            mid_flashes.append((bs, be, bd))
    return mid_flashes


def measure_loudness(video_path: str):
    _, _, err = run_cmd(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            video_path,
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ]
    )
    summary_idx = err.rfind("Summary:")
    tail = err[summary_idx:] if summary_idx != -1 else err
    i_m = re.search(r"I:\s*(-?[0-9.]+)\s*LUFS", tail)
    lra_m = re.search(r"LRA:\s*([0-9.]+)\s*LU", tail)
    tp_m = re.search(r"Peak:\s*(-?[0-9.]+)\s*dBFS", tail)
    return {
        "lufs": float(i_m.group(1)) if i_m else None,
        "lra": float(lra_m.group(1)) if lra_m else None,
        "tp": float(tp_m.group(1)) if tp_m else None,
    }


def parse_srt_time(ts: str) -> float:
    h, m, s, ms = re.split(r"[:,]", ts.strip())
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def inspect_srt(srt_path: str):
    with open(srt_path, "r", encoding="utf-8-sig") as f:
        raw = f.read().strip()
    blocks = re.split(r"\r?\n\s*\r?\n", raw)
    first_start = None
    trailing_punct = []
    too_long = []
    count = 0
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        count += 1
        st = parse_srt_time(lines[1].split("-->")[0])
        if first_start is None:
            first_start = st
        text = " ".join(lines[2:]).strip()
        if re.search(r"[，。、；,;]$", text):
            trailing_punct.append((lines[0], text))
        if len(text) > 19:
            too_long.append((lines[0], len(text), text))
    return {
        "count": count,
        "first_start": first_start,
        "trailing_punct": trailing_punct,
        "too_long": too_long,
    }


def main():
    ap = argparse.ArgumentParser(description="Hard-blocking QA gate for final annual-report MP4 & SRT.")
    ap.add_argument("--video", required=True, help="Path to final rendered MP4")
    ap.add_argument("--srt", default="", help="Optional path to final SRT for intro & punctuation checks")
    ap.add_argument("--max-freeze-pct", type=float, default=15.0, help="Max allowed frozen-frame ratio %% (default: 15.0)")
    ap.add_argument("--min-bitrate-mbps", type=float, default=4.5, help="Min video bitrate in Mbps for 1080p (default: 4.5)")
    ap.add_argument("--min-lra", type=float, default=4.5, help="Min loudness range in LU (default: 4.5)")
    ap.add_argument("--min-intro-sec", type=float, default=2.5, help="Min music intro before first spoken subtitle (default: 2.5)")
    ap.add_argument("--json-out", default="", help="Optional path to save machine-readable QA report JSON")
    args = ap.parse_args()

    if not os.path.isfile(args.video):
        print(f"ERROR: Video not found: {args.video}", file=sys.stderr)
        sys.exit(2)

    meta = probe_video(args.video)
    n_freeze, frozen_sec, freeze_pct = detect_freeze(args.video, meta["dur"])
    mid_blacks = detect_black_flashes(args.video, meta["dur"])
    loud = measure_loudness(args.video)

    # Adjust bitrate threshold gracefully if user deliberately tests a 720p preview
    min_mbps = args.min_bitrate_mbps if meta["height"] >= 1000 else min(args.min_bitrate_mbps, 1.5)

    checks = []

    def add_check(name: str, passed: bool, actual: str, threshold: str):
        checks.append({"name": name, "status": "PASS" if passed else "FAIL", "actual": actual, "threshold": threshold})

    add_check(
        "A/V Sync",
        meta["av_diff"] < 0.05,
        f"{meta['av_diff']:.4f}s",
        "< 0.05s",
    )
    add_check(
        "Freeze / Static Ratio",
        freeze_pct <= args.max_freeze_pct,
        f"{freeze_pct:.1f}% ({frozen_sec:.1f}s / {meta['dur']:.1f}s, {n_freeze} segs)",
        f"<= {args.max_freeze_pct:.1f}%",
    )
    add_check(
        "Video Bitrate (Anti-PPT)",
        meta["v_mbps"] >= min_mbps,
        f"{meta['v_mbps']:.2f} Mbps ({meta['size_mb']:.1f} MB, {meta['width']}x{meta['height']})",
        f">= {min_mbps:.1f} Mbps",
    )
    add_check(
        "Mid-Film Black Flashes",
        len(mid_blacks) == 0,
        f"{len(mid_blacks)}" + (f" {mid_blacks[:3]}" if mid_blacks else ""),
        "0",
    )
    add_check(
        "Integrated Loudness (I)",
        loud["lufs"] is not None and -16.0 <= loud["lufs"] <= -13.5,
        f"{loud['lufs']:.2f} LUFS" if loud["lufs"] is not None else "N/A",
        "[-16.0, -13.5] LUFS (target -15.0)",
    )
    add_check(
        "Loudness Range (LRA)",
        loud["lra"] is not None and loud["lra"] >= args.min_lra,
        f"{loud['lra']:.2f} LU" if loud["lra"] is not None else "N/A",
        f">= {args.min_lra:.1f} LU",
    )
    add_check(
        "True Peak (TP)",
        loud["tp"] is not None and loud["tp"] <= -1.0,
        f"{loud['tp']:.2f} dBTP" if loud["tp"] is not None else "N/A",
        "<= -1.0 dBTP",
    )

    srt_info = None
    if args.srt:
        if not os.path.isfile(args.srt):
            add_check("SRT File Exists", False, f"Missing {args.srt}", "Exists")
        else:
            srt_info = inspect_srt(args.srt)
            fs = srt_info["first_start"]
            add_check(
                "Intro Music Buildup (SRT #1)",
                fs is not None and fs >= args.min_intro_sec,
                f"{fs:.2f}s" if fs is not None else "N/A",
                f">= {args.min_intro_sec:.1f}s (no 0.1s instant talking)",
            )
            add_check(
                "SRT Trailing Punctuation",
                len(srt_info["trailing_punct"]) == 0,
                f"{len(srt_info['trailing_punct'])} lines"
                + (f" e.g. {srt_info['trailing_punct'][:2]}" if srt_info["trailing_punct"] else ""),
                "0 lines ending with ，。、；,;",
            )
            add_check(
                "SRT Max Line Length",
                len(srt_info["too_long"]) == 0,
                f"{len(srt_info['too_long'])} lines > 19 chars",
                "0 lines > 19 chars (target <= 17)",
            )

    failed = [c for c in checks if c["status"] == "FAIL"]

    print("=" * 78)
    print(f"FINAL VIDEO QA GATE: {os.path.basename(args.video)}")
    print("=" * 78)
    for c in checks:
        mark = "PASS" if c["status"] == "PASS" else "FAIL"
        print(f"[{mark}] {c['name']:<28} | actual: {c['actual']:<36} | gate: {c['threshold']}")
    print("=" * 78)

    report = {
        "video": os.path.abspath(args.video),
        "srt": os.path.abspath(args.srt) if args.srt else None,
        "overall": "PASS" if not failed else "FAIL",
        "failed_count": len(failed),
        "checks": checks,
    }
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    if failed:
        print(f"QA_BLOCKED: {len(failed)} hard gate(s) FAILED. Fix before delivering to user!")
        sys.exit(1)

    print("QA_PASS: All hard gates passed. Proceed to 25-panel visual review.")
    sys.exit(0)


if __name__ == "__main__":
    main()
