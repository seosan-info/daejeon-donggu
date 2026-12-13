#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대전 동구 생활정보 사이트 빌드 — 표준 템플릿(gwacheon 최신본) + 대전 동구 데이터 → index.html / data-clinic.js."""
import json, os, re, html, urllib.parse

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(BASE, 'index.template.html')
OUT = BASE
DATA = os.path.join(BASE, 'data')
J = lambda p: json.load(open(os.path.join(DATA, p), encoding='utf-8'))

KIDS_CAP = {'1h': 300, '2h': 420, '3h': 260}

# 확인된 값만 고정한다. 나머지는 '요금 확인 필요'·'운영시간 확인 필요'로 남긴다.
CURATE = [
    ('대전오월드', ('전체', '자유이용권 요금 확인 필요', '운영시간 확인 필요')),
    ('한밭수목원', ('전체', '무료', '09:00~18:00(동절기)')),
    ('국립중앙과학관', ('전체', '무료(유료 전시관 별도)', '09:30~17:30 · 월 휴관')),
    ('대전시립미술관', ('전체', '무료', '10:00~18:00 · 월 휴관')),
    ('엑스포과학공원', ('전체', '무료', '상시 개방')),
    ('계족산', ('전체', '무료', '상시 개방')),
    ('식장산', ('전체', '무료', '상시 개방')),
    ('장태산', ('전체', '무료(숙박·시설 별도)', '09:00~18:00')),
    ('대청호', ('전체', '무료', '상시 개방')),
    ('계룡산', ('전체', '무료(문화재관람료 별도)', '상시 개방')),
]


RELIG = ('불교', 'temple', '성당', '교회', '사찰')


def _merge_fragments(rows):
    """같은 명소의 시설 조각(예: 한밭수목원 관목원·수생식물원)을 대표 이름 하나로 합친다."""
    def nz(t):
        return re.sub(r'\s', '', t or '')
    keep = []
    for r in sorted(rows, key=lambda x: (len(nz(x['n'])), x['min'])):
        base = nz(r['n'])
        if any(nz(k['n']) and base.startswith(nz(k['n'])) and base != nz(k['n'])
               and len(base) - len(nz(k['n'])) <= 8 for k in keep):
            continue
        keep.append(r)
    keep.sort(key=lambda x: (x['min'], x['n']))
    return keep


def kids():
    src = [k for k in J('kids_raw.json')
           if not any(w in (k.get('kind') or '') or w == (k.get('kt') or '') for w in RELIG)]
    out = []
    for band in ('1h', '2h', '3h'):
        rows = _merge_fragments([k for k in src if k['band'] == band])
        out += rows[:KIDS_CAP[band]]
    for k in out:
        hit = None
        for pre, c in CURATE:
            if k['n'].startswith(pre):
                hit = c
                break
        if hit:
            k['age'], k['fee'], k['hours'] = hit
        elif any(w in (k.get('kind') or '') for w in ('공원', '자연', '산', '숲', '호수', '수목원')):
            k['age'] = k.get('age') or '전체'
            k['fee'] = k.get('fee') if k.get('fee') not in ('', '요금 확인 필요') else '무료(시설별 별도)'
            k['hours'] = k.get('hours') if k.get('hours') not in ('', '운영시간 확인 필요') else '상시 개방'
        elif any(w in k['n'] for w in ('키즈', '놀이', '플레이', '체험')):
            k['age'] = '이용 연령 확인 필요' if k.get('age') in ('', '전체') else k['age']
            k['fee'] = k.get('fee') if k.get('fee') != '요금 확인 필요' else '요금 확인 필요'
            k['hours'] = k.get('hours') if k.get('hours') != '운영시간 확인 필요' else '운영시간 확인 필요'
        k['tags'] = ' '.join([k['n'], k.get('region') or '', k.get('kind') or '',
                              k.get('age') or '', '나들이 아이 키즈 아이 나들이 대전 동구'])
        k.pop('drive_from', None)
        k['drive_from'] = '대전 동구청'
    return out


def bus_consts(b):
    city = b['city']
    return (
        'const TERM_INFO = ' + json.dumps(b['terminal'], ensure_ascii=False, separators=(',', ':')) + ';\n'
        'const TERM_ROUTES = ' + json.dumps(b['inter'], ensure_ascii=False, separators=(',', ':')) + ';\n'
        'const BUS = ' + json.dumps({'city': city}, ensure_ascii=False, separators=(',', ':')) + ';\n'
    )


def subway_html(b):
    rows = ''.join(
        f"<tr><td>{s['line']}</td><td>{s['st']}</td><td>{s.get('note') or '—'}</td></tr>"
        for s in b['subway'])
    return (
        '<div class="termnote"><b>대전 도시철도 1호선 · 동구 구간</b>'
        '<p>동구를 지나는 도시철도 1호선 역과 대전역 환승 안내입니다. 첫차·막차 시각과 출입구는 '
        '대전교통공사(djmetro.or.kr) 안내에서 확인하세요.</p>'
        '<div style="overflow-x:auto;margin-top:8px"><table style="border-collapse:collapse;width:100%;font-size:13px">'
        '<thead><tr><th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">노선</th>'
        '<th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">역</th>'
        '<th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">환승·안내</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div></div>')


def main():
    tpl = open(TPL, encoding='utf-8').read()
    clinics = J('places.json')
    shops = J('shops.json')
    kids_src = kids()
    events = J('events.json')
    deals = J('deals.json')
    bus = J('bus.json')

    # 개인 휴대전화(010-)는 싣지 않는다
    _mob = re.compile(r'01[016789]')
    for _p in shops:
        if _mob.search((_p.get('tel') or '').replace('-', '')):
            _p['tel'] = ''
    for _b in deals['brands']:
        for _s in _b['stores']:
            if _mob.search((_s.get('tel') or '').replace('-', '')):
                _s['tel'] = ''

    # 병의원·약국 지도 버튼 — 카카오맵 장소 검색 링크(이름+동+대전)
    for _p in clinics:
        _p['kakao'] = 'https://map.kakao.com/?q=' + urllib.parse.quote(f"{_p['n']} {_p.get('jibun') or ''} 대전")

    # 구·동 필터: 가로 1줄 스크롤 + 둥근 필 (2026-12-13 표준)
    tpl = tpl.replace('</head>', '<style>/* ── 구·읍·면·동 필터: 가로 1줄 스크롤 · 둥근 필 (2026-12-13) ── */\n'
                      '.townrow{display:flex;flex-wrap:nowrap;align-items:center;gap:6px;margin:10px 0 2px;padding:2px 0 4px;\n'
                      '  overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;scrollbar-width:none;-ms-overflow-style:none;\n'
                      '  scroll-snap-type:x proximity}\n'
                      '.townrow::-webkit-scrollbar{display:none}\n'
                      '.townrow button{appearance:none;-webkit-appearance:none;flex:0 0 auto;white-space:nowrap;scroll-snap-align:start;\n'
                      '  border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink2);\n'
                      '  font:inherit;font-size:12.8px;font-weight:700;letter-spacing:-.02em;line-height:1.15;padding:7px 13px;cursor:pointer;\n'
                      '  box-shadow:0 1px 1px rgba(22,33,28,.03);transition:background .16s,border-color .16s,color .16s,box-shadow .16s}\n'
                      '@media(hover:hover){.townrow button:hover{border-color:#ccd5cd;background:#fcfcf9}}\n'
                      '.townrow button[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff;\n'
                      '  box-shadow:0 6px 16px rgba(31,107,82,.24)}\n'
                      '.townrow button:focus-visible{outline:2px solid var(--green);outline-offset:2px}\n'
                      '@media(max-width:420px){.townrow button{font-size:12.2px;padding:7px 11px}}\n'
                      '.subrow.dongrow{display:flex;flex-wrap:nowrap;align-items:center;gap:6px;margin:2px -2px 0;padding:2px 2px 4px;\n'
                      '  overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;scrollbar-width:none;-ms-overflow-style:none}\n'
                      '.subrow.dongrow::-webkit-scrollbar{display:none}\n'
                      '.subrow.dongrow button{flex:0 0 auto;width:auto;min-height:34px;padding:7px 13px;border-radius:999px;white-space:nowrap;font-size:12.2px}\n'
                      '</style>\n</head>', 1)

    places = shops
    months = sorted({m for e in events for m in e.get('months', [])})
    meta = {
        'n_all': len(places) + len(clinics) + len(kids_src) + len(events),
        'n_place': len(places) + len(clinics),
        'n_kid': len(kids_src), 'n_park': 0, 'n_event': len(events),
        'n_deal': sum(len(b['stores']) for b in deals['brands']),
        'months': months, 'updated': '2026-12-13', 'events_updated': '2026-12-13',
        'kids_updated': '2026-12-13',
    }
    data = {'places': places, 'kids': kids_src, 'parks': [], 'events': events,
            'deals': deals, 'bus': {'city': bus['city']}, 'meta': meta}

    # ── 문자열 치환 (구체 → 일반 순서)
    def rep(s):
        pairs = [
            ('과천공용버스터미널', '대전복합터미널'), ('과천터미널', '대전복합터미널'),
            ('과천시청', '대전 동구청'), ('과천시', '대전 동구'), ('과천역', '대전역'),
            ('정부과천청사역', '시청역'), ('과천중앙공원', '대전중앙시장'),
            ('과천동', '가양동'), ('과천', '동구'),
            ('서울대공원과 관악산 자락, 국립현대미술관을 그린 수채화풍 일러스트', '대청호와 식장산, 대전 동구의 산과 물길을 그린 수채화풍 일러스트'),
            ('서울대공원·서울랜드·과학관 등 아이랑 갈 만한 곳', '대전오월드·국립중앙과학관·한밭수목원 등 아이랑 갈 만한 곳'),
            ('경기 통합생활정보', '대전 통합생활정보'), ('경기버스정보', '대전시 버스정보'),
            ('경기도·경기버스정보', '대전시 버스정보'), ('경기권 공통 구조', '공통 구조'),
            ('경기 과천', '대전 동구'), ('경기', '대전'),
            ('gwacheon', 'daejeon-donggu'), ('GWACHEON_CLINIC', 'DONGGU_CLINIC'),
            ('daejeon-donggu_nearstop', 'donggu_nearstop'),
        ]
        for a, b in pairs:
            s = s.replace(a, b)
        # 앞 치환이 만든 어색한 표기 정리
        s = s.replace('대전 동구 동구', '대전 동구').replace('동구 동구', '동구')
        return s

    tpl = rep(tpl)

    # 상단 허브 → 대전 통합생활정보
    tpl = tpl.replace('href="/gyeonggi/?me=1"', 'href="/daejeon/?me=1"')
    tpl = tpl.replace('data-hub-back="https://seosan-info.github.io/gyeonggi/"',
                      'data-hub-back="https://seosan-info.github.io/daejeon/"')

    # 제목·설명·키워드
    n_place = meta['n_place']
    title = f"대전 동구 생활정보 | 병의원·약국·마트·놀이터 {n_place:,}곳 · 축제·공연 {len(events)}건"
    desc = (f"대전 동구 생활 정보를 한 장에. 병의원·약국 {len(clinics):,}곳, "
            f"마트·편의 {sum(1 for p in places if p['g'].startswith('mart')):,}, "
            f"운동·체육 {sum(1 for p in places if p['g'].startswith('fit')):,}, "
            f"놀이터·키즈카페 {sum(1 for p in places if p['g'].startswith('park')):,}곳, "
            f"동구청에서 차로 3시간 안 아이 나들이 {len(kids_src):,}곳, 축제·공연·전시 {len(events)}건, "
            f"12월 할인·이벤트 {len(deals['brands'])}개 브랜드({meta['n_deal']}개 지점), "
            f"동구를 지나는 시내버스 {len(bus['city'])}개 노선과 대전복합터미널·대전역 안내까지 "
            f"2026년 12월 13일 기준 공개 자료와 지도 교차확인으로 정리했습니다.")
    kw = ("대전 동구, 동구 생활정보, 대전역, 대전복합터미널, 가양동, 용전동, 판암동, 용운동, 자양동, 성남동, "
          "가오동, 대전 동구 병원, 야간병원, 소아과, 아이랑 갈만한곳, 키즈카페, 대전오월드, 한밭수목원, "
          "국립중앙과학관, 식장산, 대청호, 계족산, 마트 휴무일, 축제, 대형마트, 시내버스")
    tpl = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(title) + '</title>', tpl, count=1)
    tpl = re.sub(r'<meta name="description" content="[^"]*">',
                 '<meta name="description" content="' + html.escape(desc, quote=True) + '">', tpl, count=1)
    tpl = re.sub(r'<meta name="keywords" content="[^"]*">',
                 '<meta name="keywords" content="' + html.escape(kw, quote=True) + '">', tpl, count=1)
    tpl = re.sub(r'<meta property="og:title" content="[^"]*">',
                 '<meta property="og:title" content="대전 동구 — 버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에">', tpl, count=1)
    tpl = re.sub(r'<meta name="twitter:title" content="[^"]*">',
                 '<meta name="twitter:title" content="대전 동구 — 버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에">', tpl, count=1)
    tpl = tpl.replace('동구 — 버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에',
                      '대전 동구 — 시내버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에')

    tpl = tpl.replace('<span class="mark">동구 생활정보</span>', '<span class="mark">대전 동구 생활정보</span>')

    # 동 선택 버튼 — 수록 건수 많은 동네부터 왼쪽에 놓는다
    from collections import Counter
    cnt = Counter()
    for p in places:
        cnt[p.get('jibun') or ''] += 1
    for p in clinics:
        cnt[p.get('jibun') or ''] += 1
    dongs = [d for d, n in cnt.most_common() if d and d.endswith('동') and n >= 5]
    town = '\n'.join(f'      <button type="button" data-town="{d}" aria-pressed="false">{d}</button>' for d in dongs)
    tpl = re.sub(r'<div class="townrow" id="townrow" role="group" aria-label="동 선택">.*?</div>',
                 '<div class="townrow" id="townrow" role="group" aria-label="동 선택">\n' + town + '\n    </div>',
                 tpl, flags=re.S)

    # 동 필터: 켜진 칩을 다시 누르면 해제 (2026-12-01 기준과 같게)
    tpl = tpl.replace("    state.town = b.dataset.town;\n    row.querySelectorAll('button')",
                      "    state.town = (b.getAttribute('aria-pressed') === 'true') ? 'all' : b.dataset.town;\n    row.querySelectorAll('button')")

    # 12/12 슬림 UI 패치가 .georow 를 DOM 에서 지워 #geomsg 까지 없앤다 → 숨김 상태로 남긴다
    tpl = tpl.replace('if (gr.parentNode) gr.parentNode.removeChild(gr);',
                      '/* .georow 는 CSS 로 숨기고 DOM 에는 남긴다(#geomsg 안내 유지) */')

    # 버스 상수 교체
    tpl = re.sub(r'const TERM_INFO = .*?\nconst TERM_ROUTES = .*?\n(?:const TERM_NOTE = .*?\n)?const BUS = \{.*?\};\nconst B_NOTE_CITY = .*?\nconst B_SRC_CITY = .*?\n',
                 lambda m: bus_consts(bus) +
                 'const TERM_NOTE = ' + json.dumps(subway_html(bus), ensure_ascii=False) + ';\n'
                 'const B_NOTE_CITY = "국토교통부 TAGO 대전광역시(도시코드 25) 시내버스 노선 중 대전역·대전복합터미널·동구청·판암역·대동역 반경 2km 안에 정류장이 있는 노선입니다. 실시간 도착은 아래 실시간 블록에서 확인하세요.";\n'
                 'const B_SRC_CITY = "TAGO 버스운행정보(도시코드 25) · 카카오맵 버스 · 2026-12-13";\n',
                 tpl, flags=re.S)

    tpl = tpl.replace("const TERM_NOTE = '';\n", '', 1)

    # 노선도 모달 — 동구를 지나는 노선 번호만
    tpl = re.sub(r'const ROUTE_NOS = \[.*?\];',
                 'const ROUTE_NOS = ' + json.dumps([r['no'] for r in bus['city']], ensure_ascii=False) + ';',
                 tpl, flags=re.S)

    # 실시간 버스(TAGO) — 대전 도시코드 25
    tpl = re.sub(r'const NS_DEF = \{ lat: [0-9.]+, lng: [0-9.]+ \};\s*/\*[^*]*\*/',
                 'const NS_DEF = { lat: 36.31177684, lng: 127.45480491 };   /* 대전 동구청 — 위치를 못 받을 때 */',
                 tpl, flags=re.S)
    tpl = re.sub(r'const NS_CITY = "[^"]*";\s*/\*[^*]*\*/',
                 'const NS_CITY = "25";   /* 대전 TAGO cityCode — 도착정보·정류장 호출에 항상 붙인다 */',
                 tpl, flags=re.S)
    tpl = re.sub(r"const NS_DEF_LABEL = '[^']*';", "const NS_DEF_LABEL = '대전 동구청';", tpl, count=1)
    tpl = re.sub(r'const BM_CITY = "[^"]*";[^\n]*',
                 'const BM_CITY = "25";   /* 국토부 TAGO · 대전광역시 */', tpl, count=1)
    hubs = [
        {'t': '대전역', 'ns': ['대전역', '대전역동광장', '대전역네거리']},
        {'t': '대전복합터미널', 'ns': ['대전복합터미널', '대전터미널', '복합터미널']},
        {'t': '동구청', 'ns': ['동구청', '대전동구청', '동구청입구']},
        {'t': '판암역', 'ns': ['판암역', '판암역1번출구', '판암역환승주차장']},
        {'t': '대동역', 'ns': ['대동역', '대동역오거리', '대동오거리']},
        {'t': '중앙시장', 'ns': ['대전중앙시장', '중앙시장', '신중앙시장']},
        {'t': '가양동', 'ns': ['가양동', '가양네거리', '동구청']},
        {'t': '용전동', 'ns': ['용전동', '용전네거리', '복합터미널']},
    ]
    hub_js = '\n'.join("  { t:'%s', ns:[%s] }," % (h['t'], ','.join("'%s'" % n for n in h['ns'])) for h in hubs)
    tpl = re.sub(r'const NS_HUBS = \[.*?\n\];',
                 'const NS_HUBS = [\n' + hub_js + '\n];', tpl, flags=re.S)

    # 할인 지도 검색 기준 지역
    tpl = re.sub(r"const DEAL_AREA = '[^']*';", "const DEAL_AREA = '대전 동구';", tpl, count=1)

    # 긴 병원·업체 이름이 카드 밖으로 넘치지 않게 (384px 가로 넘침 0)
    tpl = tpl.replace('</head>', '<style>/* 긴 이름 줄바꿈 — 가로 넘침 방지 */\n'
                      '.card h3,.card-id .chip{overflow-wrap:anywhere}\n'
                      '</style>\n</head>', 1)

    # 제보 폼 지역 값 · 데이터 출처
    tpl = tpl.replace('entry.1841348271=%EA%B3%BC%EC%B2%9C%EC%8B%9C', 'entry.1841348271=%EB%8C%80%EC%A0%84%20%EB%8F%99%EA%B5%AC')
    tpl = tpl.replace('데이터 출처: 건강보험심사평가원 · 국토교통부(TAGO)',
                      '데이터 출처: 건강보험심사평가원 · 카카오맵 · 국토교통부(TAGO)')

    # 데이터 주입
    tpl = tpl.replace('const DATA = __DATA__;',
                      'const DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';')

    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(tpl)
    open(os.path.join(OUT, 'manifest.json'), 'w', encoding='utf-8').write(json.dumps({
        'name': '대전 동구 생활정보', 'short_name': '동구 생활정보',
        'description': '대전 동구 병의원·약국·마트·운동부터 대전오월드·한밭수목원 나들이, 축제·공연, 시내버스·도시철도까지 한 장에.',
        'lang': 'ko', 'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'portrait',
        'background_color': '#f5f6f2', 'theme_color': '#1f6b52',
        'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
                  {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
                  {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]},
        ensure_ascii=False, indent=2) + '\n')
    open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8').write(
        open(os.path.join(OUT, 'manifest.json'), encoding='utf-8').read())
    open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8').write(
        'User-agent: *\nAllow: /\n\nSitemap: https://seosan-info.github.io/daejeon-donggu/sitemap.xml\n')
    open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(
        '/* 대전 동구 생활정보 — 최소 서비스워커 (홈 화면에 추가 설치 조건)\n'
        ' *\n * 설치 조건(HTTPS + 서비스워커)만 채우기 위한 파일입니다.\n'
        ' * 캐시에 아무것도 담지 않고, fetch 도 가로채지 않아요(fetch 이벤트 핸들러는 빈 껍데기).\n'
        ' * → 매일 갱신되는 병의원·할인·버스 정보가 캐시에 굳는 일이 없습니다.\n */\n'
        "self.addEventListener('install', () => self.skipWaiting());\n"
        "self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));\n"
        "self.addEventListener('fetch', () => {});\n")
    open(os.path.join(OUT, 'data-clinic.js'), 'w', encoding='utf-8').write(
        '/* 대전 동구 병의원·약국 %d곳 — 건강보험심사평가원 공개자료(2026.9.) 기준. */\n' % len(clinics) +
        'window.DONGGU_CLINIC = ' + json.dumps(clinics, ensure_ascii=False, separators=(',', ':')) + ';\n')

    print('places(shops)', len(places), 'clinics', len(clinics), 'kids', len(kids_src),
          'events', len(events), 'deals', len(deals['brands']), 'bus', len(bus['city']), 'dongs', len(dongs))
    for k in ('__DATA__', '과천', '경기', 'gwacheon', 'GWACHEON', '서울대공원', 'undefined', '충남', '서산', '동구 동구'):
        print('leftover', k, tpl.count(k))


if __name__ == '__main__':
    main()
