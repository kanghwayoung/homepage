#!/usr/bin/env python3
"""kanghwayoung.com 정적 사이트 빌드.

data/site.json + data/posts.json + assets/img → HTML/RSS/Sitemap.
- preview=true 이면 전 페이지 noindex,nofollow + robots.txt 전체 차단.
- 도메인 이전 시 site.json 의 url 을 https://kanghwayoung.com 으로, preview 를 false 로 바꾸고 다시 빌드한다.
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE  # build.py 는 사이트 루트에 있다

SITE = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))
POSTS = [p for p in json.load(open(os.path.join(ROOT, "data", "posts.json"), encoding="utf-8")) if not p["excluded"]]
IMAGES = json.load(open(os.path.join(ROOT, "data", "images.json"), encoding="utf-8"))

KST = timezone(timedelta(hours=9))
BOARD_ORDER = ["notice", "team", "lets", "meet", "think"]
BUILD_STAMP = datetime.now(KST).strftime("%Y-%m-%d")
BUILD_VER = datetime.now(KST).strftime("%Y%m%d%H%M")

# Cloudflare Web Analytics — 모든 페이지 </body> 직전에 들어간다.
ANALYTICS = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "53d130d9d09e46b39c6a2bd04a82e6a7"}'></script><!-- End Cloudflare Web Analytics -->"""


def up(depth):
    return "../" * depth


def asset(name, depth):
    return up(depth) + "assets/img/" + name


def url_for(path, depth):
    """사이트 내 상대 링크."""
    return up(depth) + path if path else (up(depth) or "./")


def abs_url(path=""):
    base = SITE["url"].rstrip("/")
    return base + ("/" + path.lstrip("/") if path else "/")


def esc(s):
    return html.escape(s, quote=True)


def plain(fragment, limit=200):
    t = re.sub(r"<[^>]+>", " ", fragment)
    t = html.unescape(re.sub(r"\s+", " ", t)).strip()
    return t[:limit].rstrip() + ("…" if len(t) > limit else "")


def fmt_date(iso, style="dot"):
    d = datetime.strptime(iso, "%Y-%m-%d %H:%M:%S")
    if style == "dot":
        return d.strftime("%Y.%m.%d")
    if style == "full":
        return d.strftime("%Y.%m.%d %H:%M")
    if style == "rfc":
        return format_datetime(d.replace(tzinfo=KST))
    return iso


def pad2(n):
    return f"{n:02d}"


# ─────────────────────────── 공통 조각 ───────────────────────────

def head(title, desc, depth, canonical_path, og_image="hero-main.webp", body_class="", force_noindex=False):
    t = title + " · " + SITE["site_name"] if title else SITE["site_name"]
    robots = '<meta name="robots" content="noindex, nofollow">' if (SITE["preview"] or force_noindex) else '<meta name="robots" content="index, follow">'
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(SITE['keywords'])}">
<meta name="author" content="{esc(SITE['site_name'])}">
<meta name="google-site-verification" content="ePry7kT6VJftiw8mS8Sss7jrcvI0BmTjewnPHwSBhy0">
<meta name="naver-site-verification" content="21f69dd4b27289d44b4db4f668fe07b91a93e7cc">
{robots}
<link rel="canonical" href="{esc(abs_url(canonical_path))}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE['site_name'])}">
<meta property="og:title" content="{esc(t)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(abs_url(canonical_path))}">
<meta property="og:image" content="{esc(abs_url('assets/img/' + og_image))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{asset('favicon.png', depth)}">
<link rel="stylesheet" href="{up(depth)}assets/css/style.css?v={BUILD_VER}">
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">본문 바로가기</a>
"""


def header(depth, active):
    items = []
    for m in SITE["menus"]:
        cls = "nav-link" + (" is-active" if m["key"] == active else "")
        items.append(f'<a class="{cls}" href="{url_for(m["path"], depth)}">{esc(m["ko"])}</a>')
    nav = "\n        ".join(items)
    return f"""
<header class="site-header" id="siteHeader">
  <div class="header-top">
    <div class="wrap header-top-inner">
      <a class="brand" href="{url_for('', depth)}" aria-label="{esc(SITE['site_name'])} 홈">
        <img class="brand-mark" src="{asset('logo-original.png', depth)}" alt="" width="300" height="200">
      </a>
    </div>
  </div>
</header>
<div class="header-bar" id="headerBar">
  <div class="wrap header-inner">
    <nav class="nav" id="siteNav" aria-label="주 메뉴">
      {nav}
    </nav>
    <div class="header-actions">
      <a class="btn btn-primary btn-sm" href="{esc(SITE['links']['join'])}" target="_blank" rel="noopener">입당하기</a>
      <a class="ic-btn" href="{url_for('search/', depth)}" aria-label="글 검색">
        <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16.5 16.5 21 21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </a>
      <button class="nav-toggle" id="navToggle" aria-label="메뉴 열기" aria-expanded="false" aria-controls="siteNav">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</div>
<main id="main">
"""


def footer(depth):
    menus = "\n      ".join(
        f'<li><a href="{url_for(m["path"], depth)}">{esc(m["ko"])}</a></li>' for m in SITE["menus"]
    )
    links = SITE["links"]
    party_channels = [
        ("입당하기", links["join"]),
        ("조국혁신당", links["party"]),
        ("불싸조TV", links["youtube_party"]),
        ("당원 소통방", links["kakao_open"]),
    ]
    chair_channels = [
        ("유튜브", links["youtube_personal"]),
        ("페이스북", links["facebook"]),
        ("인스타그램", links["instagram"]),
        ("네이버 블로그", links["blog"]),
    ]

    def channel_list(items):
        return "\n      ".join(
            f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in items
        )

    ch = channel_list(party_channels)
    ch_chair = channel_list(chair_channels)
    return f"""
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="f-brand">
      <p class="f-note">{esc(SITE['footer_note'])}</p>
      <ul class="f-links">
        <li>
          <a class="f-link" href="{esc(links['monthly'])}" target="_blank" rel="noopener">
            <img class="f-link-mark" src="{asset('michu-mark.webp', depth)}" alt="월간 미추" width="44" height="44">
            <span class="f-link-name">월간 미추 · 12월 15일 창간</span><span class="f-link-ico" aria-hidden="true">↗</span>
          </a>
        </li>
        <li>
          <a class="f-link" href="{esc(links['kakao_channel'])}" target="_blank" rel="noopener">
            <img class="f-link-mark" src="{asset('michu-mark.webp', depth)}" alt="" width="44" height="44">
            <span class="f-link-name">카카오톡 채널 추가 · 월간 미추 구독</span><span class="f-link-ico" aria-hidden="true">↗</span>
          </a>
        </li>
      </ul>
    </div>
    <div class="f-col">
      <p class="f-title">메뉴</p>
      <ul>
      {menus}
      </ul>
    </div>
    <div class="f-col f-col-channels">
      <p class="f-title">채널</p>
      <ul>
      {ch}
      </ul>
    </div>
    <div class="f-col f-col-chair">
      <p class="f-title">지역위원장</p>
      <ul>
      {ch_chair}
      </ul>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <p>{esc(SITE['copyright'])}</p>
    <a class="f-top" href="#top">맨 위로 ↑</a>
  </div>
</footer>
<button class="to-top" id="toTop" aria-label="맨 위로">↑</button>
<script src="{up(depth)}assets/js/site.js?v={BUILD_VER}" defer></script>
{ANALYTICS}
</body>
</html>
"""


SECTION_TO_BOARD = {"316": "notice", "325": "lets", "327": "meet", "381": "think"}


def rewrite_old_links(text, depth):
    """옛 홈페이지 내부 주소(/board/view/{id}/{section})를 새 주소로 바꾼다."""
    def repl(m):
        pid, section = m.group(1), m.group(2)
        board = SECTION_TO_BOARD.get(section)
        if not board:
            return m.group(0)
        return f"{up(depth)}{board}/{pid}.html"

    return re.sub(r"https?://(?:www\.)?kanghwayoung\.com/board/view/(\d+)/(\d+)", repl, text)


def resolve_body(body, depth):
    """본문 이미지 경로 → 로컬 에셋, 유튜브 임베드 감싸기, 지연 로딩."""
    def img(m):
        whole, src = m.group(0), m.group(1)
        local = None
        if src.startswith("__IMG__"):
            key = src[7:-2]
            entry = IMAGES.get(key)
            if entry:
                local = up(depth) + entry["path"]
            else:
                print("UNMAPPED IMAGE", key, file=sys.stderr)
        if not local:
            return whole
        whole = whole.replace(src, local)
        if "loading=" not in whole:
            whole = whole.replace("<img", '<img loading="lazy" decoding="async"', 1)
        return whole

    out = re.sub(r'<img[^>]*src="([^"]+)"', img, body)
    out = rewrite_old_links(out, depth)
    out = re.sub(r"<iframe([^>]*)></iframe>", lambda m: f'<div class="video-frame"><iframe{m.group(1)} loading="lazy"></iframe></div>', out)
    return out.strip()


def card(p, depth, show_board=True):
    board_ko = next(x["ko"] for x in SITE["menus"] if x["key"] == p["board"])
    img = None
    if p["thumb"]:
        entry = IMAGES.get(p["thumb"])
        if entry:
            img = up(depth) + entry["path"]
    thumb = f'<img src="{img}" alt="" loading="lazy" decoding="async">' if img else '<span class="no-thumb">기록</span>'
    board = f'<span class="card-board">{esc(board_ko)}</span>' if show_board else ""
    return f"""
      <a class="card" href="{up(depth)}{p['board']}/{p['id']}.html">
        <div class="card-thumb">{thumb}</div>
        <div class="card-body">
          {board}
          <h3 class="card-title">{esc(p['title'])}</h3>
          <time class="card-date" datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time>
        </div>
      </a>"""


def notice_thumb(p, depth):
    """공지 행 목록에 보여 줄 썸네일(이미지가 등록된 글만)."""
    entry = IMAGES.get(p.get("thumb") or "")
    if not entry:
        return ""
    return (f'<span class="row-thumb"><img src="{up(depth)}{entry["path"]}" alt="" '
            f'loading="lazy" decoding="async"></span>')


def section_head(kicker, title, more_path, depth, more_label="더보기", sub=""):
    more = ""
    if more_path is not None:
        more = f'<a class="more" href="{url_for(more_path, depth)}">{more_label} <span aria-hidden="true">→</span></a>'
    sub_html = f'<p class="sec-sub">{esc(sub)}</p>' if sub else ""
    return f"""
      <div class="sec-head">
        <div>
          <p class="kicker">{esc(kicker)}</p>
          <h2>{esc(title)}</h2>
          {sub_html}
        </div>
        {more}
      </div>"""


# ─────────────────────── 푸터 위 2줄 배너 띠 ───────────────────────

def promo_band(depth):
    """홈 맨 아래(푸터 바로 위) 2줄 배너 레일.

    윗줄 = 카드 쇼츠 링크, 아랫줄 = 홍보배너. 두 줄 모두 한 줄에 여러 개가
    나란히 보이는 가로 레일이고, 화면보다 많아지면 화살표로 옆으로 넘긴다.
    섹션 제목은 붙이지 않는다.
    """
    shorts = "".join(f"""
            <a class="promo-card" href="{esc(s['url'])}" target="_blank" rel="noopener">
              <span class="promo-card-thumb">
                <img src="{asset(s['img'], depth)}" alt="" width="270" height="480" loading="lazy" decoding="async">
                <span class="promo-card-play" aria-hidden="true"></span>
              </span>
              <span class="promo-card-title">{esc(s['title'])}</span>
            </a>""" for s in SITE["home_shorts"])

    def banner_card(b):
        inner = (f'<span class="promo-ad-title">{esc(b["title"])}</span>'
                 f'<span class="promo-ad-note">{esc(b["note"])}</span>')
        if b.get("url"):
            return (f'<a class="promo-card promo-card--ad" href="{esc(b["url"])}"'
                    f' target="_blank" rel="noopener">{inner}<span class="promo-ad-go" aria-hidden="true">↗</span></a>')
        return f'<div class="promo-card promo-card--ad">{inner}</div>'

    banners = "".join(banner_card(b) for b in SITE["home_banners"])

    def rail(cards_html, label, count, kind="", desktop=4, tablet=3, mobile=2):
        """한 줄에 desktop장(태블릿 tablet장, 좁은 화면 mobile장)씩 보이는 가로 레일."""
        prev = nxt = ""
        if count > 1:
            prev = (f'\n      <button class="promo-arrow promo-arrow--prev" type="button" aria-label="이전 {label}">'
                    '<span aria-hidden="true">‹</span></button>')
            nxt = (f'\n      <button class="promo-arrow promo-arrow--next" type="button" aria-label="다음 {label}">'
                   '<span aria-hidden="true">›</span></button>')
        kind_attr = f' data-kind="{kind}"' if kind else ""
        cols = (f'--cols:{min(count, desktop)};--cols-t:{min(count, tablet)};'
                f'--cols-m:{min(count, mobile)}')
        return f"""
    <div class="promo-rail" data-rail{kind_attr} style="{cols}" aria-label="{label}">{prev}
      <div class="promo-viewport">
        <div class="promo-track">{cards_html}
        </div>
      </div>{nxt}
    </div>"""

    return f"""
<section class="promo-band" aria-label="쇼츠와 홍보배너">
  <div class="wrap">{rail(shorts, '쇼츠', len(SITE['home_shorts']), desktop=4, mobile=2)}{rail(banners, '홍보배너', len(SITE['home_banners']), kind='ad', desktop=3, tablet=2, mobile=1)}
  </div>
</section>"""


# ─────────────────────────── 페이지 ───────────────────────────

def page_home(accent=False):
    depth = 0
    by = {b: [p for p in POSTS if p["board"] == b] for b in BOARD_ORDER}
    creed = "<br>".join(esc(x) for x in SITE["creed"])
    cards = "\n".join(f"""
        <a class="feature" href="{esc(c['url'])}" target="_blank" rel="noopener">
          <div class="feature-thumb"><img src="{asset(c['img'], depth)}" alt="{esc(c['alt'])}" loading="lazy" decoding="async"></div>
          <div class="feature-body">
            <span class="chip">{esc(c['kicker'])}</span>
            <h3>{esc(c['title'])}</h3>
            <p>{esc(c['desc'])}</p>
            <span class="link-cta">{esc(c['cta'])} <span aria-hidden="true">→</span></span>
          </div>
        </a>""" for c in SITE["home_cards"])

    think_cards = "".join(card(p, depth) for p in by["think"][:3])
    lets_cards = "".join(card(p, depth) for p in by["lets"][:3])
    meet_cards = "".join(card(p, depth) for p in by["meet"][:3])
    notice_rows = ""
    for p in by["notice"][:5]:
        t = notice_thumb(p, depth)
        notice_rows += f"""
          <li>
            <a href="{up(depth)}notice/{p['id']}.html"{' class="has-thumb"' if t else ''}>
              {t}
              <span class="row-badge{' is-pin' if p['pinned'] else ''}">{'공지' if p['pinned'] else '소식'}</span>
              <span class="row-title">{esc(p['title'])}</span>
              <time class="row-date" datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time>
            </a>
          </li>"""

    crew = SITE["crew"]
    body = f"""
<section class="hero">
  <img class="hero-bg" src="{asset('hero-main.webp', depth)}" alt="국회 앞에서 함께한 조국혁신당 미추홀구 지역위원회" fetchpriority="high">
  <div class="hero-shade"></div>
  <div class="wrap hero-inner">
    <div class="hero-copy">
      <p class="eyebrow"><span class="dot"></span>REBUILDING KOREA PARTY</p>
      <h1>우리의 강령</h1>
      <p class="creed">{creed}</p>
      <div class="hero-actions">
        <a class="btn btn-light" href="{esc(SITE['links']['join'])}" target="_blank" rel="noopener">입당하기</a>
        <a class="btn btn-ghost" href="{url_for('team/', depth)}">지역위원회 소개</a>
      </div>
    </div>
    <figure class="hero-portrait">
      <img src="{asset('director-card-600.webp', depth)}"
           srcset="{asset('director-card-600.webp', depth)} 600w, {asset('director-card-1024.webp', depth)} 1024w"
           sizes="300px"
           alt="지역위원장 강화영" width="300" height="600" fetchpriority="high">
    </figure>
  </div>
</section>

<section class="section section-tight">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">함께하기</p>
        <h2>지금, 함께하는 자리</h2>
      </div>
    </div>
    <div class="feature-grid">{cards}
    </div>
  </div>
</section>

<section class="section crew-band">
  <div class="wrap crew-inner">
    <div class="crew-media">
      <img src="{asset(crew['img1'], depth)}" alt="{esc(crew['img1_alt'])}" loading="lazy">
      <img src="{asset(crew['img2'], depth)}" alt="{esc(crew['img2_alt'])}" loading="lazy">
    </div>
    <div class="crew-copy">
      <p class="kicker">MICHU CREW</p>
      <h2>{esc(crew['title'])}</h2>
      <p>{esc(crew['desc'])}</p>
      <a class="btn btn-primary" href="{url_for('lets/', depth)}">가치하자 보기</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    {section_head('THINK', '가치생각', 'think/', depth, sub='칼럼 · 카드뉴스 · 영상')}
    <div class="card-grid">{think_cards}
    </div>
  </div>
</section>

<section class="section section-soft">
  <div class="wrap">
    {section_head("LET'S", '가치하자', 'lets/', depth, sub='미추크루와 함께하는 지역 활동')}
    <div class="card-grid">{lets_cards}
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    {section_head('NOTICE', '공지사항', 'notice/', depth, sub='지역위원회 소식')}
    <ul class="row-list notice-row-list">{notice_rows}
    </ul>
  </div>
</section>

<section class="section section-soft">
  <div class="wrap">
    {section_head('MEET', '가치만나', 'meet/', depth, sub='당원과 주민이 만나는 자리')}
    <div class="card-grid">{meet_cards}
    </div>
  </div>
</section>
{promo_band(depth)}
"""
    recent = POSTS[:4]
    cls = "page-home accent-pink" if accent else "page-home"
    return head("", SITE["description"], depth, "", body_class=cls,
                force_noindex=accent) + header(depth, "home") + body + footer(depth)


def page_board(board):
    depth = 1
    menu = next(m for m in SITE["menus"] if m["key"] == board)
    posts = [p for p in POSTS if p["board"] == board]
    banner_map = {"lets": "banner-lets.webp", "meet": "banner-meet.webp",
                  "think": "banner-think.webp", "team": "banner-team.webp"}
    banner = ""
    if board in banner_map:
        banner = f"""
  <div class="wrap page-banner">
    <img src="{asset(banner_map[board], depth)}" alt="{esc(menu['ko'])} 안내" loading="eager">
  </div>"""

    if board == "notice":
        rows = ""
        for p in posts:
            t = notice_thumb(p, depth)
            rows += f"""
        <li class="post-row">
          <a href="{p['id']}.html"{' class="has-thumb"' if t else ''}>
            {t}
            <span class="row-badge{' is-pin' if p['pinned'] else ''}">{'공지' if p['pinned'] else '소식'}</span>
            <span class="row-title">{esc(p['title'])}</span>
            <time class="row-date" datetime="{p['date'][:10]}">{fmt_date(p['date'], 'full')}</time>
          </a>
        </li>"""
        listing = f'<ul class="row-list post-row-list">{rows}\n        </ul>'
    elif board == "think":
        items = []
        for i, p in enumerate(posts):
            entry = IMAGES.get(p["thumb"], {})
            img = f'<img src="{up(depth)}{entry["path"]}" alt="" loading="lazy">' if entry else ""
            items.append(f"""
        <li class="editorial-item">
          <a class="editorial-link" href="{p['id']}.html">
            <div class="editorial-thumb">{img}</div>
            <div class="editorial-text">
              <time datetime="{p['date'][:10]}">{fmt_date(p['date'])}</time>
              <h3>{esc(p['title'])}</h3>
              <p>{esc(plain(p['body'], 130))}</p>
              <span class="link-cta">읽기 <span aria-hidden="true">→</span></span>
            </div>
          </a>
        </li>""")
        listing = f'<ul class="editorial-list">{"".join(items)}\n        </ul>'
    else:
        cards = "".join(card(p, depth, show_board=False) for p in posts)
        listing = f'<div class="card-grid card-grid-3">{cards}\n        </div>'

    count = f'<p class="board-count">전체 <strong>{len(posts)}</strong>건</p>'
    body = f"""
  <section class="page-head">
    <div class="wrap">
      <p class="kicker">{esc(menu['en'])}</p>
      <h1>{esc(menu.get('h1') or menu['ko'])}</h1>
      <p class="lede">{esc(menu['desc'])}</p>
    </div>
  </section>{banner}
  <section class="section board-section">
    <div class="wrap">
      {count}
      {listing}
    </div>
  </section>
"""
    return head(menu["ko"], menu["desc"], depth, menu["path"], banner_map.get(board, "hero-main.webp"),
                body_class=f"page-{board}") + header(depth, board) + body + footer(depth)


def page_post(p):
    depth = 1
    board = p["board"]
    menu = next(m for m in SITE["menus"] if m["key"] == board)
    siblings = [x for x in POSTS if x["board"] == board]
    idx = siblings.index(p)
    newer = siblings[idx - 1] if idx > 0 else None
    older = siblings[idx + 1] if idx + 1 < len(siblings) else None

    def nav_card(x, label, arrow):
        if not x:
            return '<span class="post-nav-empty"></span>', label
        return (f'<a class="post-nav-card" href="{x["id"]}.html"><span class="pn-label">{label}</span>'
                f'<span class="pn-title">{esc(x["title"])}</span><time>{fmt_date(x["date"])}</time></a>', label)

    prev_html, _ = nav_card(newer, "최근 글", "←")
    next_html, _ = nav_card(older, "이전 글", "→")
    body_html = resolve_body(p["body"], depth)

    body = f"""
  <article class="post">
    <div class="wrap post-head">
      <nav class="breadcrumb" aria-label="위치"><a href="{url_for('', depth)}">홈</a><span>/</span><a href="{url_for(menu['path'], depth)}">{esc(menu['ko'])}</a></nav>
      <p class="kicker">{esc(menu['ko'])}</p>
      <h1 class="post-title">{esc(p['title'])}</h1>
      <div class="post-meta">
        <span>{esc(p['writer'] or '관리자')}</span>
        <time datetime="{p['date'][:10]}">{fmt_date(p['date'], 'full')}</time>
      </div>
    </div>
    <div class="wrap-narrow post-body">
      {body_html}
    </div>
    <div class="wrap-narrow post-nav">
      {prev_html}
      {next_html}
    </div>
    <div class="wrap-narrow post-actions">
      <a class="btn btn-outline" href="{url_for(menu['path'], depth)}">목록으로</a>
    </div>
  </article>
"""
    desc = plain(p["body"], 150) or p["title"]
    og = "hero-main.webp"
    if p["thumb"] and p["thumb"] in IMAGES:
        og = os.path.basename(IMAGES[p["thumb"]]["path"])
    return head(p["title"], desc, depth, f"{menu['path']}{p['id']}.html", og,
                body_class=f"page-{board}") + header(depth, board) + body + footer(depth)


def page_team():
    depth = 1
    t = SITE["team"]
    links = SITE["links"]
    committees = "\n".join(f"<li>{esc(c)}</li>" for c in t["committees"])
    points = "\n".join(f"<li>{esc(c)}</li>" for c in t["form_points"])
    body = f"""
  <section class="page-head">
    <div class="wrap">
      <p class="kicker">TEAM</p>
      <h1>지역위원회 조직</h1>
      <p class="lede">{esc(t['intro'])}</p>
    </div>
  </section>
  <div class="wrap page-banner">
    <img src="{asset('banner-team.webp', depth)}" alt="조직 참여 안내" loading="eager">
  </div>

  <section class="section">
    <div class="wrap team-grid">
      <div class="team-committees">
        <p class="kicker">조직</p>
        <h2>지역위원회 위원회</h2>
        <ul class="committee-list">
          {committees}
        </ul>
      </div>
      <div class="team-form">
        <div class="form-card" id="apply">
          <p class="kicker">네이버폼</p>
          <h2>상설위원장 지원 · 추천</h2>
          <p class="form-lead">네이버폼으로 작성을 원하시면 위의 QR코드를 인식해 주세요.</p>
          <a class="btn btn-primary btn-block" href="{esc(links['naver_form'])}" target="_blank" rel="noopener">네이버폼으로 작성하기</a>
          <p class="form-note">{esc(t['form_note'])}</p>
          <ul class="form-points">
            {points}
          </ul>
        </div>
      </div>
    </div>
  </section>
"""
    return head("TEAM", "조국혁신당 미추홀구 지역위원회 상설위원회·특별위원회·동별협의회 안내와 지원·추천 폼.",
                depth, "team/", "banner-team.webp", body_class="page-team") + header(depth, "team") + body + footer(depth)


def page_michu():
    """월간 미추 — 3×3 잡지 표지 선반.

    data/site.json 의 michu_issues 를 그대로 읽어 칸을 만든다.
    발간된 호는 cover·url 을 채우고 status 를 published 로, 아직 나오지 않은 호는
    status 를 planned 로 두면 빈 표지 틀이 된다. 새 호가 나오면 배열 끝에 한 칸 더한다.
    """
    depth = 1
    menu = next(m for m in SITE["menus"] if m["key"] == "michu")
    cells = []
    for it in SITE["michu_issues"]:
        title = f"{it['year']}년 {it['month']}월호"
        if it["label"]:
            title += f" · {it['label']}"
        vol = f"Vol.{it['vol']}"
        if it["status"] == "published" and it["cover"]:
            cells.append(f"""
      <a class="issue" href="{esc(it['url'])}" target="_blank" rel="noopener">
        <div class="issue-cover">
          <img src="{asset(it['cover'], depth)}" alt="월간 미추 {esc(title)} 표지" width="900" height="1200" loading="lazy" decoding="async">
        </div>
        <div class="issue-meta">
          <p class="issue-vol">{esc(vol)}</p>
          <h2 class="issue-title">{esc(title)}</h2>
          <p class="issue-date">{esc(it['date'])} 창간</p>
        </div>
      </a>""")
        else:
            cells.append(f"""
      <div class="issue is-planned">
        <div class="issue-cover issue-cover-blank" aria-hidden="true">
          <span class="blank-vol">{esc(vol)}</span>
          <span class="blank-mark">MICHU</span>
          <span class="blank-date">{esc(it['date'])}</span>
        </div>
        <div class="issue-meta">
          <p class="issue-vol">{esc(vol)}</p>
          <h2 class="issue-title">{esc(title)}</h2>
          <p class="issue-date">{esc(it['date'])} 발행 예정</p>
        </div>
      </div>""")
    grid = "".join(cells)
    body = f"""
  <section class="page-head">
    <div class="wrap">
      <p class="kicker">{esc(menu['en'])}</p>
      <h1>{esc(menu.get('h1') or menu['ko'])}</h1>
      <p class="lede">{esc(menu['desc'])}</p>
    </div>
  </section>
  <section class="section michu-section">
    <div class="wrap">
      <div class="michu-grid">{grid}
      </div>
      <p class="michu-note">표지를 누르면 그 호가 열립니다. 매달 한 호씩 발행합니다.</p>
    </div>
  </section>
"""
    return head("월간 미추", menu["desc"], depth, menu["path"], "michu-vol01.webp",
                body_class="page-michu") + header(depth, "michu") + body + footer(depth)


def page_search():
    depth = 1
    body = """
  <section class="page-head">
    <div class="wrap">
      <p class="kicker">SEARCH</p>
      <h1>글 검색</h1>
      <p class="lede">제목과 본문에서 찾습니다.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap-narrow">
      <div class="search-box">
        <input type="search" id="searchInput" placeholder="검색어를 입력하세요." aria-label="검색어">
      </div>
      <p class="search-count" id="searchCount"></p>
      <ul class="search-results" id="searchResults"></ul>
    </div>
  </section>
"""
    return head("검색", "지역위원회 홈페이지 글 검색", depth, "search/", "hero-main.webp",
                body_class="page-search") + header(depth, "") + body + footer(depth)


def page_404():
    depth = 0
    body = f"""
  <section class="section notfound">
    <div class="wrap">
      <p class="kicker">404</p>
      <h1>페이지를 찾을 수 없습니다</h1>
      <p>주소가 바뀌었거나 없는 페이지입니다. 아래 메뉴에서 찾아보세요.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{url_for('', depth)}">홈으로</a>
        <a class="btn btn-outline" href="{url_for('notice/', depth)}">공지 보기</a>
      </div>
    </div>
  </section>
"""
    return head("페이지를 찾을 수 없습니다", "404", depth, "404.html") + header(depth, "") + body + footer(depth)


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  {path:<34} {len(content.encode('utf-8'))/1024:6.1f}KB")


def build_rss():
    items = []
    for p in POSTS[:20]:
        menu = next(m for m in SITE["menus"] if m["key"] == p["board"])
        items.append(f"""    <item>
      <title>{esc(p['title'])}</title>
      <link>{esc(abs_url(f"{menu['path']}{p['id']}.html"))}</link>
      <guid isPermaLink="true">{esc(abs_url(f"{menu['path']}{p['id']}.html"))}</guid>
      <category>{esc(menu['ko'])}</category>
      <pubDate>{fmt_date(p['date'], 'rfc')}</pubDate>
      <description>{esc(plain(p['body'], 180))}</description>
    </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{esc(SITE['site_name'])}</title>
    <link>{esc(abs_url())}</link>
    <description>{esc(SITE['description'])}</description>
    <language>ko</language>
    <lastBuildDate>{format_datetime(datetime.now(KST))}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
    write("rss.xml", xml)


def build_sitemap():
    urls = [("", BUILD_STAMP, "1.0")]
    for m in SITE["menus"]:
        if m["path"]:
            urls.append((m["path"], BUILD_STAMP, "0.9"))
    urls.append(("search/", BUILD_STAMP, "0.3"))
    for p in POSTS:
        menu = next(m for m in SITE["menus"] if m["key"] == p["board"])
        urls.append((f"{menu['path']}{p['id']}.html", p["date"][:10], "0.7"))
    body = "\n".join(
        f"  <url><loc>{esc(abs_url(u))}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>"
        for u, d, pr in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n')


def build_robots():
    if SITE["preview"]:
        write("robots.txt", "User-agent: *\nDisallow: /\n")
    else:
        write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {abs_url('sitemap.xml')}\n")


def build_search_index():
    rows = []
    for p in POSTS:
        menu = next(m for m in SITE["menus"] if m["key"] == p["board"])
        rows.append({
            "t": p["title"], "b": menu["ko"], "d": fmt_date(p["date"]),
            "u": f"{menu['path']}{p['id']}.html", "x": plain(p["body"], 200),
        })
    write("assets/search-index.json", json.dumps(rows, ensure_ascii=False))


def build_meta():
    write(".nojekyll", "")
    write("README.md", f"""# {SITE['site_name']} 홈페이지

`build.py` 로 생성하는 정적 사이트입니다. 손으로 고치지 말고 데이터를 고친 뒤 다시 빌드하세요.

- `data/site.json` — 사이트 설정·메뉴·소개 문구·링크
- `data/posts.json` — 게시글(제목/작성일/본문 HTML). `tools/scrape.py` 로 기존 홈페이지에서 옮겨 적었습니다.
- `tools/images.py` — 원본 이미지 → `assets/img/*.webp`
- `build.py` — HTML·RSS·사이트맵 생성

```bash
python3 tools/images.py
python3 build.py
```

미리보기 중에는 `data/site.json` 의 `preview: true` 로 전 페이지 `noindex, nofollow` + `robots.txt` 전체 차단 상태입니다.
도메인(`kanghwayoung.com`) 이전 시 `url` 을 `https://kanghwayoung.com` 으로, `preview` 를 `false` 로 바꿔 다시 빌드합니다.
""")


def main():
    print("build:", SITE["url"], "preview" if SITE["preview"] else "live")
    write("index.html", page_home())
    write("pink.html", page_home(accent=True))
    for b in ["notice", "lets", "meet", "think"]:
        write(f"{b}/index.html", page_board(b))
        for p in [x for x in POSTS if x["board"] == b]:
            write(f"{b}/{p['id']}.html", page_post(p))
    write("team/index.html", page_team())
    write("michu/index.html", page_michu())
    write("search/index.html", page_search())
    write("404.html", page_404())
    build_rss()
    build_sitemap()
    build_robots()
    build_search_index()
    build_meta()
    print("done")


if __name__ == "__main__":
    main()
