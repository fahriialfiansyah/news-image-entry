"""Render an HTML file to a PNG screenshot with Playwright's headless Chromium shell.

Usage: python3 render/shoot.py page.html out.png [width] [height] [scale]
A scale above 1 renders at that device pixel ratio; the caller downsamples the result.
"""
import glob
import os
import subprocess
import sys


def chromium():
    found = sorted(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell')))
    if not found:
        raise SystemExit('chrome-headless-shell not found under ~/.cache/ms-playwright')
    return found[-1]


def shoot(html, png, width=1024, height=1024, scale=1):
    cmd = [
        chromium(), '--headless', '--no-sandbox', '--hide-scrollbars', '--disable-gpu',
        '--allow-file-access-from-files', '--font-render-hinting=none',
        f'--window-size={width},{height}', f'--force-device-scale-factor={scale}',
        '--virtual-time-budget=4000', f'--screenshot={os.path.abspath(png)}',
        'file://' + os.path.abspath(html),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


if __name__ == '__main__':
    a = sys.argv[1:]
    shoot(a[0], a[1], *(int(v) for v in a[2:5]))
