# kanghwayoung.com 이전 체크리스트 (미리보기 → 정식 도메인)

현재는 GitHub Pages 미리보기(`https://kanghwayoung.github.io/homepage/`)이고, 검색엔진에는 잡히지 않도록
전 페이지 `noindex, nofollow` + `robots.txt` 전체 차단 상태입니다.

## 1. 데이터에서 주소 바꾸기

`data/site.json`

```json
"url": "https://kanghwayoung.com",
"preview": false
```

바꾼 뒤 다시 빌드해서 push합니다.

```bash
python3 build.py
git add -A && git commit -m "도메인 전환" && git push
```

이 한 번의 변경으로 다음이 모두 `kanghwayoung.com` 기준으로 다시 생성됩니다.

- 모든 페이지 `<link rel="canonical">`, `og:url`
- `sitemap.xml`(50개 URL) · `rss.xml` · `robots.txt`(차단 해제 + Sitemap 안내)
- 각 페이지 `robots` 메타가 `index, follow`로 전환

## 2. GitHub Pages 저장소 설정

- Settings → Pages → Custom domain 에 `kanghwayoung.com` 입력 → Save
- `Enforce HTTPS` 체크 (인증서 발급까지 몇 분~수십 분)
- `www` 주소도 쓰려면 Cloudflare에 `www` → `kanghwayoung.github.io` CNAME 유지

## 3. Cloudflare DNS (기존 닷홈 사이트를 끄기 전에)

- 현재: `@`·`www` A 레코드 → `112.175.184.51`(닷홈, Proxied)
- 전환: `@` A 레코드 4개 → GitHub Pages IP
  `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
  (Proxied 끄기 → DNS only. 켜 두면 GitHub 인증서 발급이 막힐 수 있음)
- `www` CNAME → `kanghwayoung.github.io` (DNS only)
- 기존 Cloudflare Cache Rules(HTML 15분 캐시)는 정적 사이트에는 필요 없으므로 정리

## 4. 전환 후 확인

- `https://kanghwayoung.com/` · `/notice/` · `/lets/46.html` · `/rss.xml` · `/sitemap.xml` 200 확인
- 구글 서치 콘솔·네이버 서치어드바이저에 새 `sitemap.xml` 제출, `kanghwayoung.com` 소유확인 유지
- 닷홈빌더는 당분간 그대로 두고(롤백 대비), 1~2주 안정화 후 정리

## 5. 남은 확인 사항

- `TEAM`의 네이버폼 QR: TEAM 배너 이미지(4.jpg) 안의 QR → `naver.me/F9h0QBOy` → `form.naver.com/response/G7bLur0gLCCgOFWJTDQg0g`
- `가치생각` 배너 이미지(3.jpg) 안의 QR → `naver.me/x3cpc7hN` (지역의견 폼)
- `가치만나` 배너 이미지(2.jpg) 안의 QR → `open.kakao.com/o/gtXM7IVi` (당원 소통방)
