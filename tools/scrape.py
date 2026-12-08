#!/usr/bin/env python3
"""kanghwayoung.com (닷홈빌더) 공개 화면 → data/posts.json

원칙:
- 실제 화면에 보이는 메뉴·목록·페이지네이션 링크만 따라간 결과(HTML 저장본)를 읽는다.
- 제목·작성일·본문은 손대지 않고 그대로 옮긴다(테스트 글 1건만 별도 표시).
- 본문 이미지 경로는 빌드 단계에서 로컬 에셋으로 치환한다.

입력: ../homepage-scrape/*.html, ../homepage-scrape/posts/*.html
출력: data/posts.json
"""
import html
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRAPE = os.path.join(os.path.dirname(ROOT), "homepage-scrape")

BOARDS = {
    "notice": {"section": "316", "name": "NOTICE", "ko": "공지"},
    "lets": {"section": "325", "name": "가치하자", "ko": "가치하자"},
    "meet": {"section": "327", "name": "가치만나", "ko": "가치만나"},
    "think": {"section": "381", "name": "가치생각", "ko": "가치생각"},
}

# 목록 페이지에서 확인한 순서(최신순). page2까지 눈으로 확인한 결과.
LIST_ORDER = {
    "notice": ["41", "35", "45", "40", "37", "2"],
    "lets": ["46", "44", "42", "39", "38", "36", "15", "13", "14", "17", "19",
             "23", "20", "22", "21", "24", "18", "16", "12", "9", "8"],
    "meet": ["53", "47", "51", "30", "25", "26", "31", "32", "28", "27", "29"],
    "think": ["55", "54", "52", "50", "49", "48"],
}

# 목록 2페이지에서만 보이는 글의 썸네일(브라우저로 2페이지를 눌러 확인)
THUMB_EXTRA = {
    ("lets", "8"): "/builder/img/board/1794736635_e37b5fd4d6ed3f36fde0.jpg",
}

# 테스트/더미 글 — 이관 제외(보고서에 명시)
EXCLUDE = {("notice", "2")}


def thumb_map(key):
    """목록 카드 썸네일 경로(게시판별)."""
    h = open(os.path.join(SCRAPE, key + ".html"), encoding="utf-8", errors="replace").read()
    out = {}
    for blk in re.split(r'<div class="gal gal-5">', h)[1:]:
        m = re.search(r'href="/board/view/(\d+)/\d+"', blk)
        bg = re.search(r"background-image:url\('([^']*)'\)", blk)
        if m and bg:
            out.setdefault(m.group(1), bg.group(1))
    for blk in re.split(r'<div class="table-row row">', h)[1:]:
        m = re.search(r'href="/board/view/(\d+)/\d+"', blk)
        bg = re.search(r"background-image:url\('([^']*)'\)", blk)
        if m and bg:
            out.setdefault(m.group(1), bg.group(1))
    for blk in re.split(r'<tr><td class="board-num">', h)[1:]:
        m = re.search(r'href="/board/view/(\d+)/\d+"', blk)
        bg = re.search(r'<img[^>]+src="([^"]+)"', blk)
        if m and bg:
            out.setdefault(m.group(1), bg.group(1))
    return out


def pinned_notices():
    """NOTICE 목록에서 '공지' 배지가 붙은 글(상단 고정)."""
    h = open(os.path.join(SCRAPE, "notice.html"), encoding="utf-8", errors="replace").read()
    out = set()
    for row in re.findall(r'<tr><td class="board-num">([\s\S]*?)</tr>', h):
        m = re.search(r'href="/board/view/(\d+)/', row)
        if m and "badge notice" in row:
            out.add(m.group(1))
    return out


def clean_body(raw):
    body = raw.strip()
    # 목록형/본문 요소以外의 빌더 잔재 제거
    body = re.sub(r"<script[\s\S]*?</script>", "", body)
    # 이미지 경로를 로컬 마커로 바꾼다: __IMG__<원본경로>__
    body = re.sub(r'(<img[^>]*?src=")([^"]+)(")', r"\1__IMG__\2__\3", body)
    return body


def parse_detail(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r'<div class="board-view">([\s\S]*?)<div class="file-list">', h)
    if not m:
        return None
    block = m.group(1)
    title = re.search(r'<div class="title" id="title">([\s\S]*?)</div>', block).group(1)
    title = html.unescape(re.sub(r"<[^>]+>", "", title)).strip()
    writer = re.search(r"<li><span>작성자</span> <span>(.*?)</span></li>", block)
    views = re.search(r"<li><span>조회수</span> <span>(.*?)</span></li>", block)
    date = re.search(r'<div class="date">(.*?)</div>', block).group(1).strip()
    i = block.find('board-content ck-content">')
    j = block.find('<div class="file-list">')
    body = block[i + len('board-content ck-content">'):j]
    body = re.sub(r"</div>\s*$", "", body)
    return {
        "title": title,
        "writer": html.unescape(writer.group(1).strip()) if writer else "",
        "views": int(views.group(1)) if views else None,
        "date": date,
        "body": clean_body(body),
    }


def main():
    posts = []
    pinned = pinned_notices()
    for key, meta in BOARDS.items():
        thumbs = thumb_map(key)
        for pid in LIST_ORDER[key]:
            p = parse_detail(os.path.join(SCRAPE, "posts", f"{meta['section']}-{pid}.html"))
            if not p:
                print("MISSING", key, pid, file=sys.stderr)
                continue
            p.update({
                "board": key,
                "board_name": meta["name"],
                "board_ko": meta["ko"],
                "section": meta["section"],
                "id": pid,
                "url_id": f"{meta['section']}-{pid}",
                "thumb": thumbs.get(pid) or THUMB_EXTRA.get((key, pid), ""),
                "excluded": (key, pid) in EXCLUDE,
                "pinned": pid in pinned,
            })
            posts.append(p)
    posts.sort(key=lambda x: (x["date"], int(x["id"])), reverse=True)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "posts.json"), "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=1)
    from collections import Counter
    c = Counter(p["board"] for p in posts if not p["excluded"])
    print("posts:", len(posts), "included:", sum(c.values()), dict(c))
    print("excluded:", [(p["board"], p["id"], p["title"]) for p in posts if p["excluded"]])


if __name__ == "__main__":
    main()
