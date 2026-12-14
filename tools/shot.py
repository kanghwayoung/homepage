#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로컬 빌드 결과를 화면 폭별로 찍어 확인한다.

    python3 tools/shot.py <상대경로> <폭> <출력이름>

넘침(가로 스크롤)이 있으면 scrollWidth 와 함께 알려 준다.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/sysroot/usr/lib/x86_64-linux-gnu")


def shot(rel, width, name, full=True, height=1000):
    from playwright.sync_api import sync_playwright

    url = (SITE / rel).resolve().as_uri()
    out = HERE / f"_shot-{name}.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(url)
        page.wait_for_timeout(400)
        info = page.evaluate("""() => {
          const d = document.documentElement, b = document.body;
          const over = [];
          document.querySelectorAll('*').forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.width && (r.right > d.clientWidth + 0.5 || r.left < -0.5)) {
              over.push({tag: el.tagName, cls: el.className, left: Math.round(r.left), right: Math.round(r.right)});
            }
          });
          const nav = document.getElementById('siteNav');
          const act = document.querySelector('.header-actions');
          const nr = nav ? nav.getBoundingClientRect() : null;
          const ar = act ? act.getBoundingClientRect() : null;
          return {
            vw: d.clientWidth, scrollW: d.scrollWidth,
            nav: nr ? {left: Math.round(nr.left), right: Math.round(nr.right), h: Math.round(nr.height)} : null,
            actions: ar ? {left: Math.round(ar.left), right: Math.round(ar.right)} : null,
            links: [...document.querySelectorAll('.nav-link')].map(a => ({t: a.textContent.trim(), l: Math.round(a.getBoundingClientRect().left), r: Math.round(a.getBoundingClientRect().right)})),
            overflow: over.slice(0, 12)
          };
        }""")
        page.screenshot(path=str(out), full_page=full)
        b.close()
    print(name, width, "scrollW", info["scrollW"], "vw", info["vw"])
    print(" nav", info["nav"], "actions", info["actions"])
    print(" links", info["links"])
    if info["overflow"]:
        print(" OVERFLOW", info["overflow"])
    print(" ->", out)


if __name__ == "__main__":
    rel = sys.argv[1]
    w = int(sys.argv[2])
    name = sys.argv[3]
    shot(rel, w, name, full=(len(sys.argv) < 5))
