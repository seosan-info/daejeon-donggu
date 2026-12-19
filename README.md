# 대전 동구 생활정보 — `daejeon-donggu`

대전광역시 동구(법정동 가양·용전·용운·가오·판암·자양·대동·성남·홍도·낭월·삼성·신흥·천·원·중·대성·정·인·효·세천·대별·구도·추·소제·하소·상소·신안·직·신상·삼정동) 생활정보를 한 장에 모은 정적 사이트입니다.
`seosan-info` 공통 구조(9개 탭 · 2026-12-12 슬림 UI · 쿠팡 `intent://` 미사용 원본 링크)를 따릅니다.

- 주소: `https://seosan-info.github.io/daejeon-donggu/` (2026-12-19 `seosan-info/daejeon-donggu` 배포)
- 상단 허브: `/daejeon/?me=1` (대전 통합생활정보)
- 맨 위 노란 띠배너: `https://seosan-info.github.io/hotdeal/` (`data-hotdeal-topbar="1"`, 앱 모드에서는 `?app=1`)

## 탭과 수록량 (2026-12-13 기준)

| 탭 | 수량 | 출처 |
|---|---|---|
| 🏥 병의원·약국 | 469곳 (의원 343·약국 126 / 한의원 82·소아청소년과 81·치과 70·내과·가정의학과 37 / 🌙야간진료 18 · 🗓일·공휴일 26) | 건강보험심사평가원 공개자료 2026.9(병원·약국·세부정보·진료과목) |
| 🛒 마트·편의 | 845곳 (편의점 441 · 동네마트·식자재 319 · 대형마트·슈퍼 36 · 생활용품 30 · 전통시장 19) | 카카오맵 공개 검색 2026-12-13 + 대전광역시 수집분 |
| 💪 운동·체육 | 365곳 (태권도·무예 114 · 헬스·PT 101 · 골프·스크린골프 71 · 요가·필라테스 55 · 공공체육·수영 24) | 카카오맵 |
| 🛝 놀이터·키즈 | 62곳 (근린공원·놀이터 48 · 키즈카페·실내놀이터 14) | 카카오맵 |
| 🚗 아이 나들이 | 860곳 (1h 180 · 2h 420 · 3h 260) | 지역 사이트 수집 풀 + 대전 동구청 출발 OSRM 실제 도로 소요시간 ×1.03 |
| 🎉 축제·공연 | 52건 (공연 44 · 전시 6 · 축제·행사 2) | 동구 공연장(우송예술회관·작은극장 다함·대전청소년위캔센터·대전대학교)·대전광역시 행사안내 |
| 🎁 내주변할인 | 33개 브랜드 · 213개 지점 | 12월 공용 할인 이벤트(2026-12-13 최신 마스터) + 카카오맵 대전 동구 지점 |
| 🚌 버스노선표 | 시내버스 60개 노선 + 도시철도 1호선 동구 4개 역 + 대전복합터미널·대전역 11개 노선 | TAGO 대전광역시(도시코드 25) · 카카오맵 버스 |
| 🔥 실시간핫딜 | 12카드(전체 104개) | `hotdeal/deals.json` 실시간 연동 |

## 파일

- `index.html` — 빌드 산출물(데이터 내장, 약 2.1MB)
- `data-clinic.js` — 병의원·약국 분리 데이터(`window.DONGGU_CLINIC`)
- `guide/` — 탭별·동별 정적 SEO 페이지(동 19곳), `sitemap.xml`(30 URL)
- `routes.json` — 동구를 지나는 시내버스 노선의 정류장 순서(노선도 모달)
- `banner.jpg` · `og.jpg` — 대청호·식장산·전통시장을 그린 수채화풍 일러스트(생성 이미지)
- `sw.js` · `manifest.json` · 아이콘 — 홈 화면 추가용
- `tools/gen_guide.py` — `index.html`의 `DATA`를 읽어 `guide/`와 `sitemap.xml`을 다시 만든다
- `build/` — 수집·빌드·검증 스크립트(`clinics.py`·`harvest.py`·`shops.py`·`kids.py`·`events.py`·`deals.py`·`bus.py`·`build.py`·`verify.py`·`audit.py`·`syntax_check.py`)

## 빌드

```bash
python3 build/clinics.py            # 심평원 CSV → data/places.json (대전 동구만)
python3 build/harvest.py            # 카카오맵 동구 상가 수집(그룹별)
python3 build/shops.py              # → data/shops.json
python3 build/kids.py               # OSRM 밴드 계산 → data/kids_raw.json
python3 build/events.py             # → data/events.json
python3 build/deals.py              # → data/deals.json
python3 build/bus.py                # → data/bus.json · routes.json
python3 build/build.py              # 템플릿 + 데이터 → index.html / data-clinic.js / PWA 파일
python3 tools/gen_guide.py          # → guide/ · sitemap.xml
LD_LIBRARY_PATH=/workspace/work/libs/usr/lib/x86_64-linux-gnu:/workspace/work/libs2:/workspace/work/libs/lib/x86_64-linux-gnu \
  python3 build/verify.py           # Playwright 384·390px
python3 build/audit.py && python3 build/syntax_check.py
```

## 원칙

- 개인 휴대전화(010-)·개인 이메일·API 키는 넣지 않는다(빌드 단계에서 제거).
- 나들이 탭에는 `무료주차` 필터·태그·문구를 넣지 않는다. 요금·시간이 확인되지 않은 곳은 `요금 확인 필요`·`운영시간 확인 필요`로 남긴다.
- 축제·공연은 2026-12-13 ~ 2027-02-28에 끝나는 일정만 싣는다(2027-03-01 이후 종료 제외).
- 동 필터(`.townrow`)는 둥근 필 + 가로 1줄 스크롤(`flex-wrap: nowrap; overflow-x: auto`)이고, 수록 건수가 많은 동네부터 왼쪽에 놓는다. 켜진 칩을 다시 누르면 해제된다.
- 병의원 지도 버튼은 카카오맵 장소 검색 링크(이름+동+대전)를 쓴다.
- 위치 정렬 안내 줄(`#geobtn`/`#geomsg`)은 CSS로 숨기되 DOM에 남겨 차단 안내 문구와 위치 팝업이 계속 동작한다.
- 상단 할인정보 링크는 쿠팡 파트너스 활동의 일환으로 수수료를 받을 수 있다.

## 2MB 경량화 (2026-12-19)

- `index.html` 인라인 `DATA`(약 1.7~2.2MB)를 `data/*.json` 7개(`places`·`kids`·`parks`·`events`·`deals`·`bus`·`meta`)로 나눠 외부화했습니다. 메인 스크립트는 async IIFE 로 감싸 시작 시 `loadSiteData()` 로 병렬 fetch 합니다(대전 통합 허브 2026-12-14 변환과 같은 구조).
- `index.html` 2.1~2.6MB → 386~400KB. 배포 트리에서 2MB 초과 파일 0건.
- 빌드 원본 `data/*.json`(kids_raw·shops·kakao_extra 등)은 `build/datasrc/`로 옮겼고, `build/`·`raw/`·`verify-shots/`·`hira/`·`index.template.html` 은 `.gitignore` 로 추적에서 제외했습니다.
- 같은 날 06:00 정기 갱신 규칙대로 만료 할인·종료 축제를 정리하고(기준일 2026-12-19) `tools/gen_guide.py` 로 guide/·sitemap.xml 을 다시 만들었습니다. `tools/gen_guide.py` 는 `data/*.json` 을 읽도록 패치했습니다.
