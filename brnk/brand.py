#!/usr/bin/env python3
"""BRNK branding patch. Run from the repo root after checkout (with submodules).
Replaces RustDesk icons with the BRNK "B." icon and sets the app name to BRNK Remote."""
import os, re, sys
from PIL import Image, ImageDraw

APP = "BRNK Remote"
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-white-trans-only.png")

def build_icon():
    raw = Image.open(LOGO).convert("RGBA")
    b = raw.crop((37, 317, 449, 609))
    dot = raw.crop((1650, 529, 1740, 609))
    gap = int(raw.width * 0.012)
    mark = Image.new("RGBA", (b.width + gap + dot.width, b.height), (0, 0, 0, 0))
    mark.alpha_composite(b, (0, 0))
    mark.alpha_composite(dot, (b.width + gap, b.height - dot.height))
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, S - 1, S - 1), 220, fill=(10, 10, 10, 255))
    k = min(S * 0.62 / mark.width, S * 0.56 / mark.height)
    m = mark.resize((round(mark.width * k), round(mark.height * k)), Image.LANCZOS)
    im.alpha_composite(m, ((S - m.width) // 2, (S - m.height) // 2))
    return im, mark

def save_png(im, path, size):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    im.resize((size, size), Image.LANCZOS).save(path)
    print("icon", path, size)

def main():
    icon, mark = build_icon()
    for p, s in [("res/icon.png", 1024), ("res/mac-icon.png", 1024), ("res/128x128@2x.png", 256),
                 ("res/128x128.png", 128), ("res/64x64.png", 64), ("res/32x32.png", 32),
                 ("flutter/assets/icon.png", 1024)]:
        if os.path.exists(p) or p.startswith("res/"):
            save_png(icon, p, s)
    ico_sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (96, 96), (128, 128), (256, 256)]
    for p in ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"]:
        icon.resize((256, 256), Image.LANCZOS).save(p, sizes=ico_sizes); print("ico", p)
    icon.resize((32, 32), Image.LANCZOS).save("res/tray-icon.ico", sizes=[(32, 32)]); print("ico res/tray-icon.ico")
    icon.save("flutter/macos/Runner/AppIcon.icns"); print("icns flutter/macos/Runner/AppIcon.icns")

    # app name shown in the app (hbb_common is a submodule, patched at build time only)
    cfg = "libs/hbb_common/src/config.rs"
    s = open(cfg, encoding="utf-8").read()
    s2 = s.replace('RwLock::new("RustDesk".to_owned())', 'RwLock::new("%s".to_owned())' % APP, 1)
    assert s2 != s or 'RwLock::new("%s".to_owned())' % APP in s, "APP_NAME line not found"
    open(cfg, "w", encoding="utf-8").write(s2); print("name", cfg)

    # Windows file properties
    rc = "flutter/windows/runner/Runner.rc"
    s = open(rc, encoding="utf-8", errors="ignore").read()
    s = s.replace('"RustDesk Remote Desktop"', '"%s"' % APP).replace('VALUE "ProductName", "RustDesk"', 'VALUE "ProductName", "%s"' % APP)
    open(rc, "w", encoding="utf-8").write(s); print("name", rc)

    # macOS display name (bundle folder stays RustDesk.app so the build scripts keep working)
    pl = "flutter/macos/Runner/Info.plist"
    s = open(pl, encoding="utf-8").read()
    if "CFBundleDisplayName" not in s:
        s = s.replace("<key>CFBundleName</key>", "<key>CFBundleDisplayName</key>\n\t<string>%s</string>\n\t<key>CFBundleName</key>" % APP, 1)
    open(pl, "w", encoding="utf-8").write(s); print("name", pl)

if __name__ == "__main__":
    main()
