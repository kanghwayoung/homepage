#!/usr/bin/env python3
"""미리보기 페이지 /preview-banner/ 생성 — 홈 화면에 배너 슬라이드를 얹은 모습.

기존 index.html·다른 페이지·sitemap 은 건드리지 않는다. 이 스크립트는
preview-banner/index.html 한 파일만 쓴다.

  python3 tools/make_preview_banner.py

- build.py 의 page_home() 을 그대로 불러 쓰되, 한 단계 깊은 곳에 놓이므로
  상대 경로(up)만 한 칸 밀어 준다. 그래서 헤더·히어로·아래 섹션·푸터가
  라이브 홈과 같은 모습 그대로 나온다.
- 배너 섹션 마크업은 아래 BANNER_SECTION 에 있다. 홈에 정식으로 넣을 때는
  이 덩어리를 build.py 의 page_home() 안(히어로 다음)으로 옮기고
  assets/css/banner-slide.css · assets/js/banner-slide.js 를 공통 파일로 합치면 된다.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import build  # noqa: E402  (site.json·posts.json 을 읽는다)

DEPTH = 1            # preview-banner/ 아래에 놓이므로 한 단계 깊다
OUT = os.path.join(ROOT, "preview-banner", "index.html")
PREVIEW_URL = "https://kanghwayoung.com/preview-banner/"
ASSET_VER = build.BUILD_VER


# ── 배너 슬라이드 섹션 ────────────────────────────────────────
BANNER_SECTION = """
<section class="banner-band" aria-labelledby="bannerTitle">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">MICHU BANNER</p>
        <h2 id="bannerTitle">미추홀 소식 &amp; 쇼츠 배너</h2>
      </div>
    </div>

    <div class="banner-slider" data-banner-slider aria-roledescription="캐러셀" aria-label="미추홀 소식과 쇼츠 배너">
      <div class="banner-stage">
        <div class="banner-viewport">
          <div class="banner-track">

            <div class="banner-slide slide--michu">
              <a class="slide-inner" href="https://magazine.kanghwayoung.com/" target="_blank" rel="noopener">
                <span class="slide-media slide-media--cover">
                  <img src="../assets/img/michu-vol01.webp" alt="『월간 미추』 창간호 표지" width="900" height="1200" loading="lazy" decoding="async">
                </span>
                <span class="slide-body">
                  <span class="slide-kicker">월간 미추 · 창간호</span>
                  <span class="slide-title">미추홀의 한 달을 담은 온라인 소식지, 『월간 미추』</span>
                  <span class="slide-desc">2026년 12월 15일 창간 · 이후 매달 한 호</span>
                  <span class="slide-cta">월간 미추 보기 <span aria-hidden="true">→</span></span>
                </span>
              </a>
            </div>

            <div class="banner-slide slide--shorts">
              <a class="slide-inner" href="https://youtube.com/shorts/xcK0M-wQiXA" target="_blank" rel="noopener">
                <span class="slide-media slide-media--shorts">
                  <img src="../assets/img/banner-shorts-road.jpg" alt="미추홀 도로안전 리포트 No.1 쇼츠 화면" width="540" height="960" loading="lazy" decoding="async">
                  <span class="slide-play" aria-hidden="true"></span>
                </span>
                <span class="slide-body">
                  <span class="slide-kicker">쇼츠 · 50초</span>
                  <span class="slide-title">미추홀 도로안전 리포트 No.1 — 겨울 아침 빙판길, 그리고 발밑의 땅</span>
                  <span class="slide-desc">겨울 아침 빙판길과 땅속 빈 공간(공동) 문제를 50초 쇼츠로 정리했습니다.</span>
                  <span class="slide-cta">쇼츠 보기 <span aria-hidden="true">→</span></span>
                </span>
              </a>
            </div>

            <div class="banner-slide slide--meet">
              <a class="slide-inner" href="../notice/58.html">
                <span class="slide-media slide-media--date" aria-hidden="true">
                  <span class="date-label">12월</span>
                  <span class="date-day">26</span>
                  <span class="date-sub">토 · 15:00</span>
                </span>
                <span class="slide-body">
                  <span class="slide-kicker">당원 모임</span>
                  <span class="slide-title">미추홀 당원 모임 — 12월 송년모임, 그리고 1월 모임</span>
                  <span class="slide-desc">12월 26일(토) 15:00~18:00 · 1월 8일(금) 19:00 — 인천시당(남동구 미래로 45 7층)</span>
                  <span class="slide-cta">안내 보기 <span aria-hidden="true">→</span></span>
                </span>
              </a>
            </div>

          </div>
        </div>
        <button class="bnav bnav--prev" type="button" aria-label="이전 배너"><span aria-hidden="true">‹</span></button>
        <button class="bnav bnav--next" type="button" aria-label="다음 배너"><span aria-hidden="true">›</span></button>
      </div>
      <div class="banner-dots" role="group" aria-label="배너 선택"></div>
    </div>
  </div>
</section>
"""


def main():
    # 한 단계 깊은 곳(preview-banner/)에서도 경로가 맞도록 up() 만 한 칸 민다.
    build.up = lambda d: "../" * (d + DEPTH)

    html = build.page_home()

    # 1) 검색에 잡히지 않게 noindex, nofollow
    html = html.replace('<meta name="robots" content="index, follow">',
                        '<meta name="robots" content="noindex, nofollow">', 1)
    if 'content="noindex, nofollow"' not in html:
        raise SystemExit("robots 메타를 바꾸지 못했습니다.")

    # 2) canonical·og:url 을 미리보기 주소로
    html = html.replace('<link rel="canonical" href="https://kanghwayoung.com/">',
                        f'<link rel="canonical" href="{PREVIEW_URL}">', 1)
    html = html.replace('<meta property="og:url" content="https://kanghwayoung.com/">',
                        f'<meta property="og:url" content="{PREVIEW_URL}">', 1)

    # 3) 탭 제목에 미리보기임을 표시
    html = html.replace("<title>조국혁신당 미추홀구 지역위원회</title>",
                        "<title>배너 슬라이드 미리보기 · 조국혁신당 미추홀구 지역위원회</title>", 1)

    # 4) 배너 전용 CSS
    css_tag = f'<link rel="stylesheet" href="../assets/css/banner-slide.css?v={ASSET_VER}">\n'
    html = html.replace('<link rel="stylesheet" href="../assets/css/style.css?v=' , css_tag + '<link rel="stylesheet" href="../assets/css/style.css?v=', 1)

    # 5) 히어로 바로 아래에 배너 섹션 (section-tight 앞)
    marker = '<section class="section section-tight">'
    if marker not in html:
        raise SystemExit("히어로 뒤 section-tight 를 찾지 못했습니다.")
    if 'banner-band' in html:
        raise SystemExit("이미 배너 섹션이 들어 있습니다.")
    html = html.replace(marker, BANNER_SECTION + "\n" + marker, 1)

    # 6) 배너 전용 JS
    js_tag = f'<script src="../assets/js/banner-slide.js?v={ASSET_VER}" defer></script>\n'
    head_of_body_end = html.rfind("</body>")
    if head_of_body_end < 0:
        raise SystemExit("</body> 를 찾지 못했습니다.")
    html = html[:head_of_body_end] + js_tag + html[head_of_body_end:]

    # 7) 남은 0단계 상대경로가 없는지 확인
    for bad in ('href="assets/', 'src="assets/', 'href="notice/', 'srcset="assets/'):
        if bad in html:
            raise SystemExit("깊이 0 경로가 남아 있습니다: " + bad)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", os.path.relpath(OUT, ROOT), f"{len(html.encode('utf-8'))/1024:.1f}KB")


if __name__ == "__main__":
    main()
