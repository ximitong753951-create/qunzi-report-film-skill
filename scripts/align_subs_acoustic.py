#!/usr/bin/env python3
"""
Generic acoustic pause-valley subtitle aligner.
Usage:
  python3 align_subs_acoustic.py --project-root <dir> --timeline <timeline.json> --subs <subtitles.json> --srt-out <subtitles.srt>
Snaps internal splits of multi-line sentences onto true inter-clause silence valleys (< -36 dB) in VO WAVs.
"""
import argparse
import json
import os
import re
import numpy as np
import soundfile as sf


def spoken_syllables(text: str) -> float:
    s = re.sub(r"[，。；：、！？“”\"'（）()·\s]", "", text.strip())
    # Give digits/decimal tokens realistic spoken Chinese syllable counts
    nums = re.findall(r"\d+(?:\.\d+)?%?", s)
    extra = 0.0
    for n in nums:
        s = s.replace(n, "", 1)
        extra += max(2.0, len(n) * 1.15)
    return max(1.0, len(s) + extra)


def find_valleys(seg: np.ndarray, sr: int, db_thresh: float = -36.0, min_ms: int = 50):
    hop = int(0.01 * sr)
    win = int(0.02 * sr)
    if len(seg) <= win:
        return []
    n_frames = (len(seg) - win) // hop + 1
    rms = np.array(
        [np.sqrt(np.mean(seg[k * hop : k * hop + win] ** 2) + 1e-12) for k in range(n_frames)],
        dtype=np.float32,
    )
    db = 20.0 * np.log10(rms + 1e-12)
    quiet = db < db_thresh
    min_hops = max(2, min_ms // 10)
    valleys = []
    i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) >= min_hops and i > 8 and j < len(quiet) - 8:
                valleys.append((((i + j) / 2.0) * 0.01, (j - i) * 0.01))
            i = j
        else:
            i += 1
    return valleys


def clean_subtitle_text(text: str) -> str:
    """Strip trailing Word-style sentence punctuation (，。、；,;) while preserving ?!%+/quotes."""
    return re.sub(r"[，。、；,;]+$", "", text.strip())


def fmt_srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    hh = ms // 3600000
    mm = (ms % 3600000) // 60000
    ss = (ms % 60000) // 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--subs", required=True)
    ap.add_argument("--srt-out", required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--keep-trailing-punct", action="store_true", help="Do not strip trailing ，。、；,; from subtitles")
    args = ap.parse_args()

    with open(args.timeline, "r", encoding="utf-8") as f:
        tl = json.load(f)
    with open(args.subs, "r", encoding="utf-8") as f:
        subs = json.load(f)

    refined = 0
    for ch in tl.get("chapters", []):
        wav_path = os.path.join(args.project_root, ch["vo_file"])
        wav, sr = sf.read(wav_path, dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=1)
        ch_subs = [s for s in subs if s.get("chapter_id") == ch["id"]]
        for sent in ch.get("sentences", []):
            gs, ge = float(sent["global_start"]), float(sent["global_end"])
            my_subs = [s for s in ch_subs if s["start_sec"] >= gs - 0.05 and s["end_sec"] <= ge + 0.05]
            if len(my_subs) <= 1:
                continue
            seg = wav[max(0, int(sent["local_start"] * sr)) : min(len(wav), int(sent["local_end"] * sr))]
            valleys = find_valleys(seg, sr, -36.0, 50) or find_valleys(seg, sr, -30.0, 40)
            weights = [spoken_syllables(s["text"]) for s in my_subs]
            tot_w = sum(weights)
            sent_dur = ge - gs
            acc, prev_t, chosen = 0.0, 0.35, []
            for k in range(len(my_subs) - 1):
                acc += weights[k]
                p_t = sent_dur * (acc / tot_w)
                max_t = sent_dur - 0.35 * (len(my_subs) - 1 - k)
                cands = [v for v in valleys if prev_t < v[0] < max_t and abs(v[0] - p_t) <= 0.85]
                if cands:
                    best = min(cands, key=lambda v: abs(v[0] - p_t) - 0.35 * min(v[1], 0.35))
                    new_t = best[0]
                    refined += 1
                else:
                    new_t = max(prev_t, min(max_t, p_t))
                chosen.append(new_t)
                prev_t = new_t + 0.35
            bounds = [gs] + [round(gs + t, 3) for t in chosen] + [round(ge, 3)]
            for k, sub in enumerate(my_subs):
                sub["start_sec"] = bounds[k]
                sub["end_sec"] = bounds[k + 1]
                sub["start_frame"] = int(round(bounds[k] * args.fps))
                sub["end_frame"] = int(round(bounds[k + 1] * args.fps))

    if not args.keep_trailing_punct:
        for sub in subs:
            if "text" in sub and isinstance(sub["text"], str):
                sub["text"] = clean_subtitle_text(sub["text"])

    with open(args.subs, "w", encoding="utf-8") as f:
        json.dump(subs, f, ensure_ascii=False, indent=2)
    with open(args.srt_out, "w", encoding="utf-8") as f:
        f.write("\n".join(
            f"{s['id']}\n{fmt_srt_time(s['start_sec'])} --> {fmt_srt_time(s['end_sec'])}\n{s['text']}\n"
            for s in subs
        ))
    print(f"ALIGN_OK: refined {refined} internal splits -> {args.subs} & {args.srt_out}")


if __name__ == "__main__":
    main()
