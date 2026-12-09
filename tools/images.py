#!/usr/bin/env python3
"""원본 이미지 → 웹용 WebP 에셋 생성 + 매핑(data/images.json)

- 화질 우선: 게시글 본문/카드뉴스는 1,000~1,200px 폭, 품질 82~86.
- 메인 히어로는 원본 백업(work/homepage-img-backup-2026-12-04)에서 2,048px로 다시 뽑는다.
- 원본은 src/ 에만 두고, 산출물은 assets/img/ 에 쓴다.
"""
import json
import os
import re
import urllib.parse
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(os.path.dirname(ROOT), "homepage-scrape", "raw")
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "assets", "img")

# 메인/서브 페이지에 쓰는 고정 이미지: (출력이름, 원본경로, 최대폭, 품질)
SITE_IMAGES = [
    ("hero-main.webp", os.path.join(SRC, "main.jpg"), 2048, 82),
    ("director.webp", os.path.join(SRC, "고01.jpg"), 1100, 82),
    ("michu-crew.webp", os.path.join(SRC, "001.jpg"), 900, 84),
    ("pinwheel.webp", os.path.join(SRC, "002.jpg"), 900, 84),
    ("join-card.webp", os.path.join(RAW, "uploads__h400.jpg"), 900, 84),
    ("tv-card.webp", os.path.join(RAW, "uploads__KakaoTalk_20261112_213058164.jpg"), 900, 84),
    ("meet-card.webp", os.path.join(RAW, "uploads__6.jpg"), 800, 84),
    ("chat-card.webp", os.path.join(RAW, "uploads__5.jpg"), 800, 84),
    ("banner-lets.webp", os.path.join(RAW, "uploads__1-1.jpg"), 1600, 84),
    ("banner-meet.webp", os.path.join(RAW, "uploads__2.jpg"), 1600, 84),
    ("banner-think.webp", os.path.join(RAW, "uploads__3.jpg"), 1600, 84),
    ("banner-team.webp", os.path.join(RAW, "uploads__4.jpg"), 1600, 84),
    ("favicon.png", os.path.join(RAW, "builder__img__config__파비콘3.png"), 0, 0),
]


def raw_path(url):
    p = urllib.parse.unquote(url).strip("/").replace("/", "__")
    return os.path.join(RAW, p)


def slug(url):
    base = os.path.basename(urllib.parse.unquote(url))
    base = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return base


def save_webp(src, dst, maxw, quality):
    im = Image.open(src)
    im = im.convert("RGBA") if im.mode in ("P", "LA", "RGBA") else im.convert("RGB")
    w, h = im.size
    if maxw and w > maxw:
        im = im.resize((maxw, round(h * maxw / w)), Image.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=6)
    return im.size


def main():
    os.makedirs(OUT, exist_ok=True)
    mapping = {}

    for name, src, maxw, q in SITE_IMAGES:
        dst = os.path.join(OUT, name)
        if name.endswith(".png"):
            with open(src, "rb") as f, open(dst, "wb") as g:
                g.write(f.read())
        else:
            save_webp(src, dst, maxw, q)
        mapping["site:" + name] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst)}
        print(f"{name:<26} {os.path.getsize(dst)//1024:>5}KB")

    # 히어로 인물 카드(원본 300×600, 1:2) → 2배(600×1200)·4배(1200×2400) 리샘플 WebP.
    # 화면 표시가 320×640(CSS px)이라 고해상도 화면에서는 원본만으로 모자라다.
    card_src = os.path.join(SRC, "director-card-300x600-2026-12-09.jpg")
    card_im = Image.open(card_src).convert("RGB")
    card_base = card_im.resize((600, 1200), Image.LANCZOS)
    for name, img in (("director-card-600.webp", card_base),
                      ("director-card-1200.webp", card_base.resize((1200, 2400), Image.LANCZOS))):
        dst = os.path.join(OUT, name)
        img.save(dst, "WEBP", quality=88, method=6)
        mapping["site:" + name] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst), "size": img.size}
        print(f"{name:<26} {img.size[0]}x{img.size[1]:<6} {os.path.getsize(dst)//1024:>5}KB")

    # 헤더용 로고 마크(파란 블록만 잘라내기: 원본 300x200 중 y 9~124, x 20~278)
    logo_src = os.path.join(RAW, "uploads__로고.jpg")
    im = Image.open(logo_src).convert("RGB").crop((20, 9, 278, 124))
    im.save(os.path.join(OUT, "logo-mark.png"), optimize=True)
    mapping["site:logo-mark.png"] = {"path": "assets/img/logo-mark.png", "bytes": os.path.getsize(os.path.join(OUT, "logo-mark.png"))}
    print(f"{'logo-mark.png':<26} {os.path.getsize(os.path.join(OUT, 'logo-mark.png'))//1024:>5}KB")

    posts = json.load(open(os.path.join(ROOT, "data", "posts.json"), encoding="utf-8"))
    urls = set()
    for p in posts:
        if p["thumb"]:
            urls.add(p["thumb"])
        for u in re.findall(r"__IMG__([^_].*?)__", p["body"]) if False else []:
            pass
        for u in re.findall(r"__IMG__(/[^ ]*?)__", p["body"]):
            urls.add(u)

    for u in sorted(urls):
        src = raw_path(u)
        if not os.path.exists(src):
            print("MISSING SOURCE", u)
            continue
        is_thumb = "/builder/img/board/" in u
        name = slug(u)
        if not name.endswith((".jpg", ".jpeg", ".png", ".webp")):
            name += ".jpg"
        name = os.path.splitext(name)[0] + ".webp"
        dst = os.path.join(OUT, name)
        maxw = 800 if is_thumb else 1200
        size = save_webp(src, dst, maxw, 84 if is_thumb else 86)
        mapping[u] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst), "size": size}
        print(f"{name:<50} {size[0]}x{size[1]:<6} {os.path.getsize(dst)//1024:>5}KB")

    with open(os.path.join(ROOT, "data", "images.json"), "w", encoding="utf-8") as f:
        json.dump(mapping, f, ensure_ascii=False, indent=1)
    total = sum(v["bytes"] for v in mapping.values())
    print(f"images: {len(mapping)}  total {total/1024/1024:.1f}MB")


if __name__ == "__main__":
    main()
