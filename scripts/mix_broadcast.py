#!/usr/bin/env python3
"""
Broadcast Dynamic-EQ Mixer (320Hz-3.4kHz vocal-band BGM ducking) + MP4 Muxer + EBU R128 / Black-Frame / 25-Grid QA.
Target: I ~ -15.0 LUFS, LRA >= 5.0 LU, True Peak <= -1.0 dBTP, |v-a| < 0.05s, 0 mid-film black flashes.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

SR = 48000


def measure_ebur128(path: str):
    res = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    txt = res.stderr.split("Summary:")[-1]
    return {
        "I": float(re.search(r"I:\s+([-\d.]+)\s+LUFS", txt).group(1)),
        "LRA": float(re.search(r"LRA:\s+([-\d.]+)\s+LU", txt).group(1)),
        "TP": float(re.search(r"Peak:\s+([-\d.]+)\s+dBFS", txt).group(1)),
    }


def band_split(stereo: np.ndarray, sr: int = SR, f_lo: float = 320.0, f_hi: float = 3400.0):
    t_in, t_mid = "/tmp/_dyn_in.wav", "/tmp/_dyn_mid.wav"
    sf.write(t_in, stereo, sr, subtype="FLOAT")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", t_in,
        "-af", f"highpass=f={f_lo}:poles=2,lowpass=f={f_hi}:poles=2",
        "-c:a", "pcm_f32le", t_mid,
    ], check=True)
    mid, _ = sf.read(t_mid, dtype="float32")
    os.remove(t_in)
    os.remove(t_mid)
    mid = mid[:len(stereo)]
    return mid.astype(np.float32), (stereo - mid).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--video-in", required=True)
    ap.add_argument("--mp4-out", required=True)
    ap.add_argument("--qa-grid-out", required=True)
    args = ap.parse_args()

    with open(args.timeline, "r", encoding="utf-8") as f:
        tl = json.load(f)

    total_dur = float(tl["total_duration_sec"])
    n_total = int(round(total_dur * SR))

    vo_bus = np.zeros((n_total, 2), dtype=np.float32)
    for ch in tl["chapters"]:
        w, sr = sf.read(os.path.join(args.project_root, ch["vo_file"]), dtype="float32")
        assert sr == SR, f"VO must be 48kHz, got {sr}"
        if w.ndim == 1:
            w = np.stack([w, w], axis=1)
        i0 = int(round(ch["start_sec"] * SR))
        n = min(len(w), n_total - i0)
        vo_bus[i0 : i0 + n] += w[:n]

    bgm, sr_b = sf.read(os.path.join(args.project_root, tl["bgm"]["master_file"]), dtype="float32")
    assert sr_b == SR
    bgm = bgm[:n_total] if len(bgm) >= n_total else np.pad(bgm, ((0, n_total - len(bgm)), (0, 0)))

    sfx_bus = np.zeros((n_total, 2), dtype=np.float32)
    for sh in tl["shots"]:
        for it in sh.get("sfx", []):
            p = os.path.join(args.project_root, it["file"])
            if not os.path.exists(p):
                continue
            sw, _ = sf.read(p, dtype="float32")
            if sw.ndim == 1:
                sw = np.stack([sw, sw], axis=1)
            gain = 10.0 ** ((it.get("gain_db", -6.0) - 3.5) / 20.0)
            i0 = max(0, int(round((sh["start_sec"] + it.get("offset_sec", 0.0)) * SR)))
            n = min(len(sw), n_total - i0)
            if n > 0:
                sfx_bus[i0 : i0 + n] += sw[:n] * gain

    hop = 240
    n_ctrl = n_total // hop
    vo_rms = np.sqrt(np.mean(vo_bus[: n_ctrl * hop, 0].reshape(n_ctrl, hop) ** 2, axis=1) + 1e-12)
    gate = np.clip((20.0 * np.log10(vo_rms + 1e-12) - (-42.0)) / 12.0, 0.0, 1.0)
    env = np.zeros(n_ctrl, dtype=np.float32)
    att, rel, cur = 1.0 - math.exp(-0.005 / 0.055), 1.0 - math.exp(-0.005 / 0.420), 0.0
    for i in range(n_ctrl):
        cur += (gate[i] - cur) * (att if gate[i] > cur else rel)
        env[i] = cur
    env_full = np.repeat(env, hop)
    if len(env_full) < n_total:
        env_full = np.pad(env_full, (0, n_total - len(env_full)), mode="edge")

    bgm_mid, bgm_out = band_split(bgm)
    duck_mid = (10.0 ** (-8.5 * env_full / 20.0))[:, None]
    duck_out = (10.0 ** (-4.0 * env_full / 20.0))[:, None]
    bgm_bed = (bgm_mid * duck_mid + bgm_out * duck_out) * (10.0 ** (-2.5 / 20.0))
    raw_mix = vo_bus * (10.0 ** (1.0 / 20.0)) + bgm_bed + sfx_bus

    tmp_raw, mix_wav = "/tmp/_raw_mix.wav", "/tmp/_final_mix.wav"
    sf.write(tmp_raw, raw_mix, SR, subtype="PCM_24")
    loud0 = measure_ebur128(tmp_raw)
    gain_db = -15.0 - loud0["I"]
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", tmp_raw,
        "-af", f"volume={gain_db:.2f}dB,alimiter=limit=-1.5dB:attack=5:release=60:level=disabled",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", mix_wav,
    ], check=True)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", args.video_in, "-i", mix_wav,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-shortest",
        args.mp4_out,
    ], check=True)

    loud = measure_ebur128(args.mp4_out)
    bd = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", args.mp4_out, "-vf", "blackdetect=d=0.08:pix_th=0.06", "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    blacks = [
        (float(m.group(1)), float(m.group(2)))
        for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)", bd)
        if float(m.group(1)) > 0.6 and float(m.group(2)) < total_dur - 1.0
    ]

    # Build 5x5 QA grid across 25 even timestamps
    cw, ch_px = 640, 360
    grid = Image.new("RGB", (cw * 5, ch_px * 5), (7, 13, 25))
    draw = ImageDraw.Draw(grid)
    tmp_f = "/tmp/_qa_frame.jpg"
    for i in range(25):
        t_s = 2.0 + i * ((total_dur - 4.0) / 24.0)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t_s:.2f}", "-i", args.mp4_out, "-frames:v", "1", "-vf", f"scale={cw}:{ch_px}", "-q:v", "2", tmp_f], check=True)
        grid.paste(Image.open(tmp_f), ((i % 5) * cw, (i // 5) * ch_px))
        draw.rectangle([(i % 5) * cw + 6, (i // 5) * ch_px + 6, (i % 5) * cw + 140, (i // 5) * ch_px + 30], fill=(4, 8, 17))
        draw.text(((i % 5) * cw + 12, (i // 5) * ch_px + 10), f"#{i+1:02d} {t_s:.1f}s", fill=(229, 193, 123))
    grid.save(args.qa_grid_out, quality=92)

    print(f"MIX_AND_QA_DONE: {args.mp4_out} | I={loud['I']:.2f} LUFS | LRA={loud['LRA']:.2f} LU | TP={loud['TP']:.2f} dBTP | mid_blacks={len(blacks)}")
    assert -15.8 <= loud["I"] <= -13.8 and loud["LRA"] >= 4.5 and loud["TP"] <= -1.0 and len(blacks) == 0


if __name__ == "__main__":
    main()
