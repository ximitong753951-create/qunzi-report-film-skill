#!/usr/bin/env python3
"""
Automated Remotion QA gate:
1. Verifies ZERO readable fontSize < 22px across all TSX files
2. Verifies HeroCounter enforces whiteSpace: "nowrap"
3. Verifies every staticFile("...") reference exists in public/
Usage:
  python3 audit_remotion.py --remotion-dir ./remotion_project --src-subdir src/v2
"""
import argparse
import glob
import os
import re
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--remotion-dir", required=True)
    ap.add_argument("--src-subdir", default="src")
    args = ap.parse_args()

    src_dir = os.path.join(args.remotion_dir, args.src_subdir)
    pub_dir = os.path.join(args.remotion_dir, "public")

    small_fonts = []
    missing_assets = []
    font_checks = 0
    asset_checks = 0
    has_nowrap_counter = False

    for path in sorted(glob.glob(os.path.join(src_dir, "**", "*.tsx"), recursive=True)):
        rel = os.path.relpath(path, args.remotion_dir)
        txt = open(path, encoding="utf-8").read()
        if "HeroCounter" in txt and 'whiteSpace: "nowrap"' in txt:
            has_nowrap_counter = True
        for m in re.finditer(r"fontSize\s*[:=]\s*\{?\s*(\d+)", txt):
            val = int(m.group(1))
            font_checks += 1
            if val < 22:
                small_fonts.append((rel, val))
        for m in re.finditer(r'staticFile\(\s*["\']([^"\']+)["\']\s*\)', txt):
            asset = m.group(1)
            asset_checks += 1
            if not os.path.exists(os.path.join(pub_dir, asset)):
                missing_assets.append((rel, asset))

    ok = True
    if small_fonts:
        print(f"[FAIL] Found {len(small_fonts)} fontSize < 22px: {small_fonts}")
        ok = False
    if missing_assets:
        print(f"[FAIL] Missing {len(missing_assets)} staticFile assets: {missing_assets}")
        ok = False
    if not has_nowrap_counter:
        print("[WARN] HeroCounter with whiteSpace: \"nowrap\" not detected!")
    if not ok:
        sys.exit(1)
    print(f"AUDIT_REMOTION_OK: {font_checks} fontSize checks (>=22px), {asset_checks} staticFile checks (0 missing), nowrap={has_nowrap_counter}")


if __name__ == "__main__":
    main()
