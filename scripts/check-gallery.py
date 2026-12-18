#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the gallery and decode every published image."""
from pathlib import Path
import re

from PIL import Image

root = Path(__file__).resolve().parents[1]
wallpapers = {p.relative_to(root) for p in (root / 'wallpapers').rglob('*.png')}
thumbnails = {p.relative_to(root) for p in (root / 'thumbnails').rglob('*.webp')}
expected = {Path('thumbnails') / p.relative_to('wallpapers').with_suffix('.webp') for p in wallpapers}
if not wallpapers or thumbnails != expected:
    raise SystemExit(f'Mismatched image pairs: {thumbnails ^ expected}')
gallery = (root / 'README.md').read_text()
references = {Path(path) for path in re.findall(r'\(((?:wallpapers|thumbnails)/[^)]+)\)', gallery)}
if references != wallpapers | thumbnails:
    raise SystemExit(f'Mismatched gallery references: {references ^ (wallpapers | thumbnails)}')
for line in gallery.splitlines():
    links = re.findall(r'\(((?:wallpapers|thumbnails)/[^)]+)\)', line)
    if not links:
        continue
    if len(links) != 3:
        raise SystemExit(f'Invalid gallery row: {line}')
    wallpaper, thumbnail, target = map(Path, links)
    if wallpaper != target or thumbnail != Path('thumbnails') / wallpaper.relative_to('wallpapers').with_suffix('.webp'):
        raise SystemExit(f'Mismatched gallery row: {line}')
for path in sorted(wallpapers | thumbnails):
    with Image.open(root / path) as image:
        if image.format != {'.png': 'PNG', '.webp': 'WEBP'}[path.suffix]:
            raise ValueError(f'Unexpected image format: {path}')
        image.verify()
    with Image.open(root / path) as image:
        image.load()
print(f'Validated {len(wallpapers)} wallpaper pairs')
