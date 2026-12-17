#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""『월간 미추』 창간호(Vol.01 · 2026. 12) 표지 이미지 생성.

HTML/CSS로 표지를 짜고 Playwright(Chromium)로 900×1200(3:4)을 2배 해상도로
찍어 assets/img/michu-vol01.webp 로 저장한다.

    python3 tools/michu_cover.py

- 마스트헤드는 매거진이 쓰는 벡터 워드마크(work/michu-web/assets/img/michu-wordmark.svg)의
  외곽선을 그대로 쓰고 색만 바꾼다(어두운 표지라 아이보리).
- 이달의 사진은 work/michu-web/assets/img/month-2026-12-1.jpg. 잘라내지 않고
  표지 전체에 깔되 아래를 기준으로 맞춰 오른쪽 아래 서명(KANG HWA YOUNG)이 살아남게 한다.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = "/workspace/sysroot/usr/lib/x86_64-linux-gnu"

HERE = Path(__file__).resolve().parent
SITE = HERE.parent                      # work/homepage-web
ROOT = SITE.parent                      # work
WORDMARK = ROOT / "michu-web" / "assets" / "img" / "michu-wordmark.svg"
PHOTO = ROOT / "michu-web" / "assets" / "img" / "month-2026-12-1.jpg"
FONTS = ROOT / "magazine-logo" / "fonts"
OUT_PNG = HERE / "_cover-vol01.png"
OUT_WEBP = SITE / "assets" / "img" / "michu-vol01.webp"
HTML = HERE / "_cover-vol01.html"

INK = "#F6F1E7"      # 표지 위 아이보리 잉크
DIM = "rgba(246, 241, 231, .70)"
PINK = "#E2477F"     # 톤다운 핫핑크 #D6287B — 어두운 바탕에서 읽히도록 밝기만 조금 올림
BG = "#16171A"


def wordmark() -> str:
    svg = WORDMARK.read_text(encoding="utf-8")
    inner = svg[svg.index(">") + 1: svg.rindex("</svg>")]
    inner = inner.replace('fill="#2E2E34"', f'fill="{INK}"')
    inner = inner.replace('fill="#D6287B"', f'fill="{PINK}"')
    vb = re.search(r'viewBox="([^"]+)"', svg).group(1)
    return f'<svg class="wordmark" viewBox="{vb}" role="img" aria-label="MICHU">{inner}</svg>'


COVERLINES = [
    ("여순 10·19 역사 연재", "제1편에서 제4편까지"),
    ("미추홀 도로안전 리포트", "빙판길 위, 그리고 땅 아래"),
    ("예술인의 창작권", "공제사업 · 활동증명 · 창작지원"),
    ("자립준비청년, 우리별", "퇴소하는 아이들을 위한 집"),
]

HTML_TPL = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<style>
@font-face {{ font-family: "CoverSerif"; src: url("file://{serif}"); }}
@font-face {{ font-family: "CoverSans"; src: url("file://{sans}"); }}
@font-face {{ font-family: "CoverDisplay"; src: url("file://{display}"); }}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 900px; height: 1200px; }}
body {{
  background: {bg}; font-family: "CoverSans"; color: {ink};
  -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision;
}}

.cover {{ position: relative; width: 900px; height: 1200px; overflow: hidden; }}
.photo {{
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; object-position: 50% 100%;
}}
.shade {{
  position: absolute; inset: 0;
  background:
    linear-gradient(180deg, rgba(12,12,14,.90) 0%, rgba(12,12,14,.55) 16%, rgba(12,12,14,.05) 34%, rgba(12,12,14,0) 44%),
    linear-gradient(0deg, rgba(12,12,14,.96) 0%, rgba(12,12,14,.84) 16%, rgba(12,12,14,.46) 34%, rgba(12,12,14,0) 52%),
    linear-gradient(90deg, rgba(12,12,14,.55) 0%, rgba(12,12,14,.18) 34%, rgba(12,12,14,0) 58%);
}}

.masthead {{ position: absolute; top: 52px; left: 60px; right: 60px; }}
.meta-row {{
  display: flex; justify-content: space-between; align-items: baseline;
  font-size: 12.5px; letter-spacing: .28em; color: {dim}; text-transform: uppercase;
}}
.rule {{ margin: 14px 0 0; }}
.rule i {{ display: block; height: 1px; background: rgba(246,241,231,.55); }}
.rule i + i {{ margin-top: 3px; height: 2px; background: {pink}; }}

.wordmark {{ display: block; width: 552px; height: auto; margin: 26px 0 0 -7px; }}
.title-kr {{
  margin-top: 16px; font-family: "CoverSerif"; font-size: 27px;
  letter-spacing: .52em; color: {ink}; text-indent: .52em;
}}
.issue-meta {{
  margin-top: 12px; font-size: 13px; letter-spacing: .18em; color: {dim};
}}

.lines {{ position: absolute; left: 60px; right: 60px; bottom: 168px; }}
.lines .bar {{ width: 46px; height: 3px; background: {pink}; margin-bottom: 26px; }}
.line {{ display: flex; gap: 18px; align-items: baseline; }}
.line + .line {{ margin-top: 18px; }}
.line .no {{
  font-family: "CoverDisplay"; font-size: 15px; color: {pink};
  letter-spacing: .06em; padding-top: 2px;
}}
.line .txt h2 {{
  font-family: "CoverSerif"; font-size: {h1}px; font-weight: 400;
  letter-spacing: -.01em; line-height: 1.25; color: {ink};
}}
.line.small .txt h2 {{ font-size: {h2}px; }}
.line .txt p {{ margin-top: 5px; font-size: 12.5px; letter-spacing: .10em; color: {dim}; }}

.foot {{
  position: absolute; left: 60px; bottom: 54px;
  border-top: 1px solid rgba(246,241,231,.32); padding-top: 15px;
  font-size: 13px; letter-spacing: .12em; color: {dim};
}}
.foot p {{ line-height: 1.5; }}
.foot b {{ font-weight: 400; color: {ink}; letter-spacing: .10em; }}
.foot span {{ display: block; font-size: 11.5px; letter-spacing: .16em; margin-top: 3px; }}
.foot .heart {{ color: {pink}; }}
</style>
</head>
<body>
<div class="cover">
  <img class="photo" src="file://{photo}" alt="">
  <div class="shade"></div>

  <div class="masthead">
    <div class="meta-row"><span>Monthly Magazine</span><span>Vol. 01 &middot; 2026. 12</span></div>
    <div class="rule"><i></i><i></i></div>
    {wordmark}
    <div class="title-kr">월간 미추</div>
    <div class="issue-meta">창간호 &middot; 2026년 12월 15일</div>
  </div>

  <div class="lines">
    <div class="bar"></div>
    {lines}
  </div>

  <div class="foot">
    <p><b>발행인 강화영</b></p>
    <span>조국혁신당 미추홀구지역위원장</span>
  </div>
</div>
</body>
</html>
"""


def build_html(h1=38, h2=27):
    lines = []
    for i, (title, sub) in enumerate(COVERLINES, start=1):
        cls = "line" if i == 1 else "line small"
        lines.append(f'<div class="{cls}"><span class="no">{i:02d}</span>'
                     f'<div class="txt"><h2>{title}</h2><p>{sub}</p></div></div>')
    html = HTML_TPL.format(
        serif=FONTS.joinpath("DMSerifDisplay-Regular.ttf"),
        sans="/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
        display=FONTS.joinpath("DMSerifDisplay-Regular.ttf"),
        bg=BG, ink=INK, dim=DIM, pink=PINK, photo=PHOTO,
        wordmark=wordmark(), lines="\n    ".join(lines), h1=h1, h2=h2,
    )
    # 한글 제목은 명조(Noto Serif CJK KR)로 — 라틴 전용 DM Serif에는 한글이 없다.
    html = html.replace('font-family: "CoverSerif";', 'font-family: "CoverKr", "CoverSerif";')
    html = html.replace('@font-face { font-family: "CoverSans";',
                        '@font-face { font-family: "CoverKr"; src: url("file:///usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"); }\n'
                        '@font-face { font-family: "CoverSans";')
    HTML.write_text(html, encoding="utf-8")


def render():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
        page = b.new_page(viewport={"width": 900, "height": 1200}, device_scale_factor=2)
        page.goto(HTML.as_uri())
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT_PNG), clip={"x": 0, "y": 0, "width": 900, "height": 1200})
        b.close()
    print("png", OUT_PNG, OUT_PNG.stat().st_size)


def register_mapping(size):
    """표지를 data/images.json 매핑에 올린다 — 공지 본문에서 __IMG__site:michu-vol01.webp__ 로 쓴다."""
    import json
    p = SITE / "data" / "images.json"
    mapping = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    mapping["site:" + OUT_WEBP.name] = {
        "path": "assets/img/" + OUT_WEBP.name,
        "bytes": OUT_WEBP.stat().st_size,
        "size": list(size),
    }
    p.write_text(json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")


def to_webp():
    from PIL import Image
    im = Image.open(OUT_PNG).convert("RGB")
    im.save(OUT_WEBP, "WEBP", quality=90, method=6)
    register_mapping(im.size)
    print("webp", OUT_WEBP, im.size, OUT_WEBP.stat().st_size)


if __name__ == "__main__":
    build_html()
    render()
    to_webp()
