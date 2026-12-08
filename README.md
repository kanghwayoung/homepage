# 조국혁신당 미추홀구 지역위원회 홈페이지

미리보기: https://kanghwayoung.github.io/homepage/  
도메인 이전 절차: [MIGRATION.md](MIGRATION.md)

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
