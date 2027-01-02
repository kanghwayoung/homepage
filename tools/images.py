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
from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(os.path.dirname(ROOT), "homepage-scrape", "raw")
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "assets", "img")

# 메인/서브 페이지에 쓰는 고정 이미지: (출력이름, 원본경로, 최대폭, 품질)
SITE_IMAGES = [
    ("hero-main.webp", os.path.join(SRC, "main.jpg"), 2048, 82),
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
    # 공지 58 본문 포스터(사용자 원본 895×1120): 원본 해상도 그대로, 화질 92
    ("notice-58-poster.webp", os.path.join(SRC, "notice-58-poster-2026-12-11.jpg"), 0, 92),
    # 미추홀 도로안전 리포트 No.2 카드뉴스 8장(사용자 원본 1080×1350) → 1000×1250, 화질 86
    ("road-safety-no2-01.webp", os.path.join(SRC, "road-safety-no2-01.jpg"), 1000, 86),
    ("road-safety-no2-02.webp", os.path.join(SRC, "road-safety-no2-02.jpg"), 1000, 86),
    ("road-safety-no2-03.webp", os.path.join(SRC, "road-safety-no2-03.jpg"), 1000, 86),
    ("road-safety-no2-04.webp", os.path.join(SRC, "road-safety-no2-04.jpg"), 1000, 86),
    ("road-safety-no2-05.webp", os.path.join(SRC, "road-safety-no2-05.jpg"), 1000, 86),
    ("road-safety-no2-06.webp", os.path.join(SRC, "road-safety-no2-06.jpg"), 1000, 86),
    ("road-safety-no2-07.webp", os.path.join(SRC, "road-safety-no2-07.jpg"), 1000, 86),
    ("road-safety-no2-08.webp", os.path.join(SRC, "road-safety-no2-08.jpg"), 1000, 86),
    # 목록 썸네일(가로 1144×800 → 800×559), 화질 84
    ("road-safety-no2-thumb.webp", os.path.join(SRC, "road-safety-no2-thumb.jpg"), 800, 84),
    ("road-safety-no2-shorts-thumb.webp", os.path.join(SRC, "road-safety-no2-shorts-thumb.jpg"), 800, 84),
    # 『월간 미추』 창간호 지역문화진흥법 카드뉴스 3장(원본 1080×1350) → 1000×1250, 화질 86
    ("localculture-01.webp", os.path.join(SRC, "localculture-01.jpg"), 1000, 86),
    ("localculture-02.webp", os.path.join(SRC, "localculture-02.jpg"), 1000, 86),
    ("localculture-03.webp", os.path.join(SRC, "localculture-03.jpg"), 1000, 86),
    # 『월간 미추』 창간호 2027 미추홀구 예산·현안 카드뉴스 7장(원본 1080×1080 정사각) → 1000×1000, 화질 86
    ("issue-2027-01.webp", os.path.join(SRC, "issue-2027-01.jpg"), 1000, 86),
    ("issue-2027-02.webp", os.path.join(SRC, "issue-2027-02.jpg"), 1000, 86),
    ("issue-2027-03.webp", os.path.join(SRC, "issue-2027-03.jpg"), 1000, 86),
    ("issue-2027-04.webp", os.path.join(SRC, "issue-2027-04.jpg"), 1000, 86),
    ("issue-2027-05.webp", os.path.join(SRC, "issue-2027-05.jpg"), 1000, 86),
    ("issue-2027-06.webp", os.path.join(SRC, "issue-2027-06.jpg"), 1000, 86),
    ("issue-2027-07.webp", os.path.join(SRC, "issue-2027-07.jpg"), 1000, 86),
    # 쇼츠 레일 세로 썸네일(원본 1080×1920 → 270×480), 화질 84
    ("shorts-banmin.webp", os.path.join(SRC, "shorts-banmin.jpg"), 270, 84),
    # 쇼츠 레일 세로 썸네일 — 2027 새해 인사 쇼츠(Mm8Dfc0FnRk), 원본 1080×1920 → 270×480, 화질 84
    ("shorts-newyear-2027.webp", os.path.join(SRC, "shorts-newyear-2027.png"), 270, 84),
    # 쇼츠 레일 세로 썸네일 — 「민주주의는 공짜가 아니다 01/72」 쇼츠(fXQzza8IRZA), 원본 1080×1920 → 270×480, 화질 84
    ("shorts-democracy-01.webp", os.path.join(SRC, "shorts-democracy-01.jpg"), 270, 84),
    # 쇼츠 레일 세로 썸네일 — 「민주주의는 공짜가 아니다 02/72」 쇼츠(DcTCQfcx8RA), 원본 1080×1920 → 270×480, 화질 84
    ("shorts-democracy-02.webp", os.path.join(SRC, "shorts-democracy-02.jpg"), 270, 84),
    # 목록 썸네일(가로 1144×800 → 800×559), 화질 84
    ("localculture-thumb.webp", os.path.join(SRC, "localculture-thumb.jpg"), 800, 84),
    ("localculture-shorts-thumb.webp", os.path.join(SRC, "localculture-shorts-thumb.jpg"), 800, 84),
    ("issue-2027-thumb.webp", os.path.join(SRC, "issue-2027-thumb.jpg"), 800, 84),
    # 공지 68 「모아모아 더 혁신」 썸네일 — 플랫폼 og:image 원본(1200×630 PNG) 그대로, 화질 90
    ("themore-20261218.webp", os.path.join(SRC, "themore-20261218.png"), 0, 90),
    # 가치만나 12월 시당 송년모임 사진 4장(2026-12-26) — 원본 해상도 그대로(2048×1365·1153×2048), 화질 90
    ("meet-20261226-year-end-cake-cut.webp", os.path.join(SRC, "meet-20261226-year-end-cake-cut.jpg"), 0, 90),
    ("meet-20261226-year-end-cake.webp", os.path.join(SRC, "meet-20261226-year-end-cake.jpg"), 0, 90),
    ("meet-20261226-year-end-member-1.webp", os.path.join(SRC, "meet-20261226-year-end-member-1.jpg"), 0, 90),
    ("meet-20261226-year-end-member-2.webp", os.path.join(SRC, "meet-20261226-year-end-member-2.jpg"), 0, 90),
]


def raw_path(url):
    p = urllib.parse.unquote(url).strip("/").replace("/", "__")
    return os.path.join(RAW, p)


def slug(url):
    base = os.path.basename(urllib.parse.unquote(url))
    base = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return base


# 이름별 채도 배율(1.0=원본). 히어로 배경은 색조만 빼고 남색·빨강 기운을 약하게 남긴다.
DESATURATE = {"hero-main.webp": 0.5}


def save_webp(src, dst, maxw, quality, color=1.0):
    im = Image.open(src)
    im = im.convert("RGBA") if im.mode in ("P", "LA", "RGBA") else im.convert("RGB")
    if color != 1.0:
        im = ImageEnhance.Color(im).enhance(color)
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
            save_webp(src, dst, maxw, q, DESATURATE.get(name, 1.0))
        mapping["site:" + name] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst)}
        print(f"{name:<26} {os.path.getsize(dst)//1024:>5}KB")

    # Playwright로 그리는 표지(tools/michu_cover.py 산출물)는 원본 jpg가 없어 여기서 다시 뽑지 않고
    # 이미 있는 assets/img 파일을 그대로 매핑에 올린다(공지 본문에서 __IMG__site:… 로 쓴다).
    for name, size in (("michu-vol01.webp", (1800, 2400)),):
        dst = os.path.join(OUT, name)
        if os.path.exists(dst):
            mapping["site:" + name] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst), "size": list(size)}
            print(f"{name:<26} {size[0]}x{size[1]:<6} {os.path.getsize(dst)//1024:>5}KB (carry)")

    # 히어로 인물 카드(원본 1024×2048, 1:2): 표시 크기는 CSS 300×600 그대로 두고
    # 화질용으로 2배본 600×1200과 원본급 1024×2048 두 벌을 만든다(srcset).
    card_src = os.path.join(SRC, "director-card-1024x2048-2026-12-09.jpg")
    card_im = Image.open(card_src).convert("RGB")
    for name, w, q in (("director-card-600.webp", 600, 88), ("director-card-1024.webp", 1024, 82)):
        im = card_im.resize((w, round(card_im.size[1] * w / card_im.size[0])), Image.LANCZOS) \
            if card_im.size[0] != w else card_im.copy()
        dst = os.path.join(OUT, name)
        im.save(dst, "WEBP", quality=q, method=6)
        mapping["site:" + name] = {"path": "assets/img/" + name, "bytes": os.path.getsize(dst), "size": im.size}
        print(f"{name:<26} {im.size[0]}x{im.size[1]:<6} {os.path.getsize(dst)//1024:>5}KB")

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
