#!/usr/bin/env python3
"""
Deterministic <=250-frame Remotion chunk renderer (--concurrency=4) to avoid Chrome memory spikes.
Usage:
  python3 render_chunks.py --remotion-dir ./remotion_project --composition MainVideo --total-frames 5400 --out ./output/video_only.mp4
"""
import argparse
import os
import shutil
import subprocess
import tempfile

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"


def count_frames(path: str) -> int:
    if not os.path.exists(path) or os.path.getsize(path) < 30_000:
        return 0
    try:
        out = subprocess.check_output(
            [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "default=nw=1:nk=1", path],
            text=True,
        ).strip()
        return int(out)
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--remotion-dir", required=True)
    ap.add_argument("--composition", required=True)
    ap.add_argument("--total-frames", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-chunk", type=int, default=250)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--work-dir", default=os.path.join(tempfile.gettempdir(), "remotion_chunks_work"))
    ap.add_argument("--clean", action="store_true")
    args = ap.parse_args()

    bundle_dir = os.path.join(args.work_dir, "bundle")
    chunk_dir = os.path.join(args.work_dir, "chunks")
    if args.clean and os.path.exists(args.work_dir):
        shutil.rmtree(args.work_dir)
    os.makedirs(chunk_dir, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    subprocess.run(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", bundle_dir], cwd=args.remotion_dir, check=True)

    chunks = []
    cur = 0
    while cur < args.total_frames:
        end = min(args.total_frames - 1, cur + args.max_chunk - 1)
        chunks.append((cur, end))
        cur = end + 1

    chunk_files = []
    for idx, (s_f, e_f) in enumerate(chunks, 1):
        exp = e_f - s_f + 1
        fp = os.path.join(chunk_dir, f"c{idx:02d}_{s_f}_{e_f}.mp4")
        chunk_files.append(fp)
        if count_frames(fp) == exp:
            print(f"[SKIP] chunk {idx}/{len(chunks)} ({s_f}-{e_f})", flush=True)
            continue
        for attempt in range(1, 3):
            print(f"[RENDER] chunk {idx}/{len(chunks)} ({s_f}-{e_f}, try {attempt})", flush=True)
            subprocess.run([
                "npx", "remotion", "render", bundle_dir, args.composition, fp,
                f"--frames={s_f}-{e_f}", f"--concurrency={args.concurrency}",
                "--codec=h264", "--crf=16", "--pixel-format=yuv420p", "--color-space=bt709",
                "--muted", "--image-format=jpeg", "--jpeg-quality=92", "--log=error",
            ], cwd=args.remotion_dir, check=True)
            if count_frames(fp) == exp:
                break
        assert count_frames(fp) == exp, f"Chunk {idx} frame mismatch!"

    concat_txt = os.path.join(chunk_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            f.write(f"file '{cf}'\n")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", args.out], check=True)
    assert count_frames(args.out) == args.total_frames, "Merged frame count mismatch!"
    print(f"RENDER_CHUNKS_OK: {args.out} ({args.total_frames} frames)")


if __name__ == "__main__":
    main()
