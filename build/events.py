#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대전 동구 축제·공연·전시.

- 동구 안에서 열리는 공연·연극: 우송예술회관·작은극장 다함·대전청소년위캔센터·대전대학교 (공연예매처·공식 안내 확인)
- 대전권 공연·전시: 대전광역시 행사안내(2026-12-12 수집분)에서 2026-12-13 이후 ~ 2027-02-28 안에 끝나는 일정만
- 동구청(36.31177684, 127.45480491) 출발 OSRM 차량 소요시간
2027-03-01 이후 종료 일정은 넣지 않는다.
"""
import json, os, re, time, urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'events.json')
ORIGIN = (36.31177684, 127.45480491)   # 대전광역시 동구청
FROM = '대전 동구청'
TODAY = '2026-12-13'
END = '2027-02-28'

COORDS = {
    '우송예술회관': (36.33640769, 127.44622674, '대전 동구 동대전로 171'),
    '작은극장 다함': (36.30750967, 127.45553948, '대전 동구 대전로448번길 70'),
    '대전청소년위캔센터': (36.32699163, 127.43290554, '대전 동구 대전천동로 508'),
    '대전대학교 맥센터': (36.33598544, 127.46294287, '대전 동구 대학로 62'),
    '대전예술의전당 아트홀': (36.36627238, 127.38402981, '대전 서구 둔산대로 135'),
    '대전예술의전당 앙상블홀': (36.3661991, 127.38327621, '대전 서구 둔산대로 135'),
    '대전시립연정국악원 큰마당': (36.36637105, 127.38918265, '대전 서구 둔산대로 181'),
    '대전시립미술관': (36.36687254, 127.38571308, '대전 서구 둔산대로 155'),
    '대전시립박물관': (36.33686403, 127.33532405, '대전 유성구 도안대로 398'),
    '대전광역시청': (36.3505389, 127.38483485, '대전 서구 둔산로 100'),
    '대전중앙시장': (36.32955171, 127.43319925, '대전 동구 대전로 783'),
    '엑스포과학공원': (36.37716309, 127.38708336, '대전 유성구 대덕대로 480'),
    '상상아트홀': (36.32880635, 127.4234166, '대전 중구 대종로505번길 28'),
    '아신극장 2관': (36.3256099, 127.4279654, '대전 중구 대종로 458'),
    '이수아트홀': (36.34643227, 127.38789368, '대전 서구 문정로 78'),
    '런던스테이지': (36.32573637, 127.42787923, '대전 중구 대종로 460'),
}


def drive_min(lat, lng):
    url = (f'https://router.project-osrm.org/route/v1/driving/'
           f'{ORIGIN[1]},{ORIGIN[0]};{lng},{lat}?overview=false')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'donggu-build/1.0'}), timeout=30) as r:
                js = json.loads(r.read().decode())
            return max(1, round(js['routes'][0]['duration'] / 60 * 1.03))
        except Exception as e:
            print('osrm', e)
            time.sleep(2 + attempt)
    return None


def months_of(a, b):
    span = ['2026-12', '2027-01', '2027-02']
    y0, m0 = int(a[:4]), int(a[5:7])
    y1, m1 = int(b[:4]), int(b[5:7])
    cur, end, out = y0 * 12 + m0 - 1, y1 * 12 + m1 - 1, []
    while cur <= end:
        key = f'{cur // 12}-{cur % 12 + 1:02d}'
        if key in span:
            out.append(key)
        cur += 1
    return out


def item(name, kind, tlabel, venue, a, b, time_, age, fee, desc, link, status, exh=False, period=None):
    lat, lng, addr = COORDS[venue]
    p = period or (f"{a.replace('-', '.')} ~ {b.replace('-', '.')}" if a != b else a.replace('-', '.'))
    return {'tlabel': tlabel, 'kind': kind, 'name': name, 'region': '대전 동구' if '동구' in addr else '대전',
            'venue': venue, 'address': addr, 'period': p, 'time': time_, 'age': age, 'fee': fee,
            'desc': desc, 'link': link, 'status': status, 'months': months_of(a, b), 'exh': exh,
            'lat': lat, 'lng': lng, 'a': a, 'b': b}


LOCAL = [
    item('AILEE BAND CONCERT: I AM : WE ARE [대전]', 'perf', '공연', '우송예술회관', '2026-12-19', '2026-12-19',
         '토 17:00', '전체 관람가', 'R석 143,000원 · S석 132,000원',
         '가수 AILEE(에일리)의 밴드 콘서트 대전 공연. 우송예술회관에서 하루 저녁에 열립니다.',
         'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/', '확정(공연예매처 안내 2026-12-13)'),
    item('리얼스트릿 쇼케이스 vol.17', 'perf', '공연', '대전청소년위캔센터', '2026-12-19', '2026-12-19',
         '토 (시간 확인 필요)', '전체 관람가', 'R석 25,000원 · S석 10,000원',
         '2026 리얼스트릿 콘서트(GB concert Vol.17). 아이부터 청소년·전공생까지 춤을 배우는 학생들의 한 해 과정을 보여 주는 무대입니다.',
         'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/', '확정(공연예매처 안내 2026-12-13)'),
    item('V.O.S 전국투어 콘서트: 제2회 동창회 크리스마스 콘서트 [대전]', 'perf', '공연', '우송예술회관',
         '2026-12-24', '2026-12-24', '목 19:30', '전체 관람가',
         'R석 99,000원 · S석 77,000원 · A석 55,000원',
         '보컬그룹 V.O.S의 크리스마스 전국투어 대전 공연입니다.',
         'https://woosongart.wsu.ac.kr/main/index.jsp', '확정(우송예술회관 안내)'),
    item('더 보컬 [대전]', 'perf', '공연', '대전대학교 맥센터', '2026-12-25', '2026-12-25', '금 (시간 확인 필요)',
         '전체 관람가', 'VIP석 129,000원 · R석 109,000원',
         '크리스마스에 대전대학교 맥센터(MACC)에서 열리는 보컬 콘서트입니다.',
         'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/', '확정(공연예매처 안내 2026-12-13)'),
    item('연극 〈결혼하다〉 [대전]', 'perf', '공연', '작은극장 다함', '2026-12-29', '2026-12-31',
         '화~목 (회차 확인 필요)', '만 12세 이상', '전석 40,000원',
         '동구 작은극장 다함에서 연말 사흘 동안 올리는 연극입니다.',
         'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/', '확정(공연예매처 안내 2026-12-13)'),
    item('변진섭 전국투어 콘서트: 변천사 시즌 2.7 타임머신 [대전]', 'perf', '공연', '우송예술회관',
         '2027-01-02', '2027-01-02', '토 18:00', '전체 관람가',
         'VIP석 143,000원 · R석 121,000원 · S석 99,000원 · A석 77,000원',
         '가수 변진섭의 전국투어 대전 공연입니다.',
         'https://woosongart.wsu.ac.kr/main/index.jsp', '확정(우송예술회관 안내)'),
    item('손빈아 전국투어 콘서트: 더 라이브 [대전]', 'perf', '공연', '우송예술회관', '2027-01-30', '2027-01-30',
         '토 (시간 확인 필요)', '전체 관람가', 'SR석 154,000원 · R석 132,000원',
         '성악가 손빈아의 전국투어 콘서트 대전 공연입니다.',
         'https://woongsongart.wsu.ac.kr/main/index.jsp' if False else 'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/',
         '확정(공연예매처 안내 2026-12-13)'),
    item('연극 〈핫플러팅〉 [대전]', 'perf', '공연', '작은극장 다함', '2026-11-20', '2026-12-27',
         '회차 확인 필요', '만 12세 이상', '전석 45,000원',
         '동구 작은극장 다함에서 12월 27일까지 이어지는 연극입니다.',
         'https://mwohaji.com/%EB%8C%80%EC%A0%84%EB%8F%99%EA%B5%AC/', '확정(공연예매처 안내 2026-12-13)'),
]


def wide():
    src = json.load(open('/workspace/daejeon-work/events_daejeon.json', encoding='utf-8'))
    out = []
    for x in src:
        a, b = x.get('a'), x.get('b')
        if not a or not b:
            continue
        if b < TODAY or b > END or a > END:
            continue
        if a < TODAY:            # 이미 시작한 일정은 진행 중으로 표시
            a = a
        venue = x['venue'].strip()
        if '대전시청' in venue or '대전광역시 시청' in venue:
            venue = '대전광역시청'
        elif '중앙시장' in venue:
            venue = '대전중앙시장'
        elif '상상아트홀' in venue:
            venue = '상상아트홀'
        vkey = None
        for k in COORDS:
            if venue.startswith(k) or k in venue:
                vkey = k
                break
        if not vkey:
            print('venue?', venue)
            continue
        nm = x['name']
        kind = 'perf'
        nm2 = nm.replace('대전시립', '')          # '대전시립'의 '전시'를 전시로 오인하지 않는다
        exh = bool(re.search(r'상설전|기획전|소장품|열린수장고|회원전|작품전시|특별전|전시회|미술조명', nm2)) \
            or ('미술관' in x['venue'] or '박물관' in x['venue'] or '전시실' in x['venue'])
        if exh:
            kind = 'exhibition'
        if re.search(r'축제|축전|야시장|마라톤|페스티벌', nm2) and not exh:
            kind = 'festival'
        lat, lng, addr = COORDS[vkey]
        out.append({'tlabel': {'festival': '축제·행사', 'perf': '공연', 'exhibition': '전시'}[kind],
                    'kind': kind, 'name': nm, 'region': '대전 동구' if '동구' in addr else '대전',
                    'venue': vkey, 'address': addr, 'period': x['period'].replace('(진행 중)', '').strip(),
                    'time': x.get('time') or '시간 확인 필요', 'age': x.get('age') or '전체 관람가',
                    'fee': x.get('fee') or '요금 확인 필요', 'desc': x.get('desc') or '',
                    'link': x.get('link') or '', 'status': '확정(대전광역시 행사안내 2026-12-12)',
                    'months': months_of(a, b), 'exh': exh, 'lat': lat, 'lng': lng, 'a': a, 'b': b})
    return out


def main():
    L = LOCAL + wide()
    seen = set()
    uniq = []
    for e in L:
        k = (re.sub(r'\s', '', e['name']), e['a'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(e)
    for e in uniq:
        e['drive_min'] = drive_min(e['lat'], e['lng'])
        e['drive_from'] = FROM
        time.sleep(0.15)
    order = {'festival': 0, 'perf': 1, 'exhibition': 2}
    uniq.sort(key=lambda e: (e['b'], order.get(e['kind'], 9)))
    json.dump(uniq, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print('events', len(uniq), Counter(e['kind'] for e in uniq))
    for e in uniq:
        print(e['a'], e['b'], e['drive_min'], e['kind'], e['name'][:38], '|', e['venue'][:18])


if __name__ == '__main__':
    main()
