#!/usr/bin/env python3
"""
Generic 3x3 dark-background 3D icon sprite-sheet auto-center cropper & alpha extractor.
Usage:
  python3 crop_icon_sheet.py --sheet ./icon_sheet.jpg --names icon1,icon2,...,icon9 --out-dir ./remotion_project/public/icons --preview /tmp/icons_preview.jpg
"""
import argparse
import os
import numpy as np
from PIL import Image, ImageDraw


def extract_icon(cell_rgb: np.ndarray, out_size: int = 256) -> Image.Image:
    h, w, _ = cell_rgb.shape
    my, mx = int(h * 0.04), int(w * 0.04)
    crop = cell_rgb[my : h - my, mx : w - mx]
    r = crop[:, :, 0].astype(np.float32)
    g = crop[:, :, 1].astype(np.float32)
    b = crop[:, :, 2].astype(np.float32)
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    energy = np.maximum(luma, np.maximum(np.maximum(r, g), b) * 0.85)

    ys, xs = np.where(energy > 22.0)
    if len(ys) == 0:
        return Image.new("RGBA", (out_size, out_size), (0, 0, 0, 0))
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1

    pad = max(4, int(max(y1 - y0, x1 - x0) * 0.04))
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(crop.shape[0], y1 + pad), min(crop.shape[1], x1 + pad)

    sub = crop[y0:y1, x0:x1]
    e_sub = energy[y0:y1, x0:x1]
    alpha = np.clip((e_sub - 12.0) / 34.0, 0.0, 1.0)
    alpha = alpha * alpha * (3.0 - 2.0 * alpha)
    rgba = np.dstack([sub, np.clip(alpha * 255.0, 0, 255).astype(np.uint8)])
    im = Image.fromarray(rgba)

    target_box = int(out_size * 0.82)
    bw, bh = im.size
    scale = min(target_box / bw, target_box / bh)
    nw, nh = max(1, int(round(bw * scale))), max(1, int(round(bh * scale)))
    im_rs = im.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (out_size, out_size), (0, 0, 0, 0))
    canvas.paste(im_rs, ((out_size - nw) // 2, (out_size - nh) // 2), im_rs)
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True, help="Path to 1:1 3x3 dark-background sprite sheet")
    ap.add_argument("--names", required=True, help="Comma-separated 9 icon names (row-major)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--preview", default="")
    args = ap.parse_args()

    names = [x.strip() for x in args.names.split(",") if x.strip()]
    assert len(names) == 9, f"Expected 9 names for 3x3 grid, got {len(names)}"
    os.makedirs(args.out_dir, exist_ok=True)

    arr = np.array(Image.open(args.sheet).convert("RGB"))
    H, W, _ = arr.shape
    ch, cw = H // 3, W // 3
    cropped = []
    for idx, name in enumerate(names):
        r, c = divmod(idx, 3)
        icon = extract_icon(arr[r * ch : (r + 1) * ch, c * cw : (c + 1) * cw], args.size)
        out_p = os.path.join(args.out_dir, f"{name}.png")
        icon.save(out_p, "PNG")
        cropped.append((name, icon))
        print(f"CROPPED: {out_p}")

    if args.preview:
        cell_sz = 220
        grid = Image.new("RGB", (3 * cell_sz, 3 * cell_sz), (7, 13, 25))
        draw = ImageDraw.Draw(grid)
        for idx, (name, icon) in enumerate(cropped):
            r, c = divmod(idx, 3)
            x0, y0 = c * cell_sz, r * cell_sz
            draw.rectangle([x0 + 6, y0 + 6, x0 + cell_sz - 6, y0 + cell_sz - 6], outline=(55, 48, 34), width=1)
            thumb = icon.resize((156, 156), Image.Resampling.LANCZOS)
            grid.paste(thumb, (x0 + 32, y0 + 18), thumb)
            draw.text((x0 + 16, y0 + cell_sz - 28), name, fill=(229, 193, 123))
        grid.save(args.preview, quality=92)
        print(f"PREVIEW: {args.preview}")


if __name__ == "__main__":
    main()
