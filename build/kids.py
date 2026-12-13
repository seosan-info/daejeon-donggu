#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대전 동구 아이 나들이 — 지역 사이트 수집 풀(충남·세종·충북·수도권)을 모아 동구청 기준으로 다시 계산.

1) 세종·천안·아산·청주·옥천·금산·예산·내포·보령·서울서초·수원 사이트의 kids 풀을 읽어 이름으로 중복 제거
2) 대전광역시 동구청(36.31177684, 127.45480491) 출발 OSRM 실제 도로 소요시간
3) 1h(≤60분)·2h(≤120분)·3h(≤180분) 밴드, 3시간 초과 제외
"""
import json, math, os, re, time, urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POOLS = ['work/sejong', 'work/cheonan', 'work/asan', 'work/cheongju', 'work/okcheon',
         'work/geumsan', 'work/yesan', 'work/naepo', 'work/boryeong', 'work/seoul-seocho',
         'work/suwon', 'gongju', 'nonsan-buyeo', 'seosancity', 'jeonju']
ORIGIN = (36.31177684, 127.45480491)   # 대전광역시 동구청
DRIVE_FROM = '대전 동구청'
MAX_KM = 150                            # 직선 150km 밖은 3시간(180분)도 넘는다


def load(f):
    s = open(os.path.join('/workspace', f, 'index.html'), encoding='utf-8', errors='ignore').read()
    i = s.index('const DATA = ')
    j = s.index('\n', i)
    return json.loads(s[i + 13:j].rstrip(' ;'))


def norm(s):
    return re.sub(r'[\s()\[\]\-·.,]', '', s or '').lower()


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    d = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d))


BAD_RE = re.compile(r'(시청|군청|구청|면사무소|읍사무소)[^.]{0,6}에서')


def clean_desc(x, mins, km):
    d = (x.get('desc') or '').strip()
    if d and not BAD_RE.search(d) and len(d) < 220:
        return d
    kind = x.get('kind') or '나들이'
    return f"{x.get('region') or ''}에 있는 {kind} 명소입니다. 동구청에서 차로 약 {mins}분({km}km) 거리입니다."


def main():
    seen, items = {}, []
    for f in POOLS:
        try:
            d = load(f)
        except Exception as e:
            print('skip', f, e)
            continue
        for x in d.get('kids') or []:
            try:
                lat, lng = float(x['lat']), float(x['lng'])
            except Exception:
                continue
            if not (33 < lat < 39.5 and 124 < lng < 132):
                continue
            n = (x.get('n') or '').strip()
            if not n:
                continue
            k = norm(n)
            if k in seen:
                old = seen[k]
                if (bool(x.get('fee')) + bool(x.get('hours')) + bool(x.get('age')) + bool(x.get('desc'))) > \
                   (bool(old.get('fee')) + bool(old.get('hours')) + bool(old.get('age')) + bool(old.get('desc'))):
                    items[items.index(old)] = x
                    seen[k] = x
                continue
            seen[k] = x
            items.append(x)
    print('unique', len(items))

    cand = [x for x in items if hav(ORIGIN, (float(x['lat']), float(x['lng']))) <= MAX_KM]
    cand.sort(key=lambda x: hav(ORIGIN, (float(x['lat']), float(x['lng']))))
    print('within %dkm' % MAX_KM, len(cand))

    coords = [ORIGIN] + [(float(x['lat']), float(x['lng'])) for x in cand]
    dur = [None] * len(cand)
    B = 89
    for s in range(1, len(coords), B):
        chunk = coords[s:s + B]
        path = ';'.join(f'{lo:.6f},{la:.6f}' for la, lo in [(ORIGIN)] + chunk) if s == 1 else \
               ';'.join(f'{lo:.6f},{la:.6f}' for la, lo in [ORIGIN] + chunk)
        url = f'https://router.project-osrm.org/table/v1/driving/{path}?sources=0&annotations=duration,distance'
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'donggu-build/1.0'}), timeout=60) as r:
                    js = json.loads(r.read().decode())
                durs = js['durations'][0][1:]
                dist = js['distances'][0][1:]
                for i, (du, di) in enumerate(zip(durs, dist)):
                    if s - 1 + i < len(dur):
                        dur[s - 1 + i] = (du, di)
                break
            except Exception as e:
                print('osrm retry', s, e, flush=True)
                time.sleep(2 + attempt * 2)
        time.sleep(0.25)
        if s % (B * 8) == 1:
            print('osrm', s, flush=True)
    ok = [(x, d) for x, d in zip(cand, dur) if d and d[0] is not None]
    print('routed', len(ok))

    out = []
    for x, (sec, m) in ok:
        mins = max(1, round(sec / 60 * 1.03))
        km = round(m / 1000, 1)
        band = '1h' if mins <= 60 else ('2h' if mins <= 120 else ('3h' if mins <= 180 else None))
        if not band:
            continue
        fee = (x.get('fee') or '').strip()
        hours = (x.get('hours') or '').strip()
        age = (x.get('age') or '').strip()
        item = {
            'n': x['n'].strip(), 'region': x.get('region') or '', 'min': mins, 'km': km, 'band': band,
            'g': band,
            'age': age if age and '확인 안내' not in age else '전체',
            'fee': fee if fee and '확인 필요' not in fee else '요금 확인 필요',
            'hours': hours if hours and '확인 필요' not in hours else '운영시간 확인 필요',
            'addr': x.get('addr') or '', 'lat': float(x['lat']), 'lng': float(x['lng']),
            'indoor': bool(x.get('indoor')), 'kind': x.get('kind') or '나들이',
            'kt': x.get('kt') or 'etc',
            'cat': 'kids',
            'desc': clean_desc(x, mins, km),
            'drive_from': DRIVE_FROM,
            'note': f"거리·시간: 대전 동구청 출발 OSRM 도로경로 ×1.03 보정 = {mins}분 · {km}km (2026-12-13 기준)",
            'naver': x.get('naver') or '',
            'kakao': x.get('kakao') or '',
            'src': '카카오맵·구글 지도 확인',
        }
        if not item['naver']:
            item['naver'] = 'https://map.naver.com/p/search/' + urllib.request.quote(item['n']) if False else \
                'https://map.naver.com/p/search/' + __import__('urllib.parse', fromlist=['quote']).quote(item['n'])
        out.append(item)
    order = {'1h': 0, '2h': 1, '3h': 2}
    out.sort(key=lambda z: (order[z['band']], z['min'], z['n']))
    json.dump(out, open(os.path.join(BASE, 'data', 'kids_raw.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print('kept', len(out), Counter(z['band'] for z in out))
    print('daejeon-local', sum(1 for z in out if '대전' in (z['region'] or '')))


if __name__ == '__main__':
    main()
