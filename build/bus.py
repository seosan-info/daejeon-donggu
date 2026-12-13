#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대전 동구 버스·지하철 노선표.

- 시내버스: 메인 사이트(daejeon-work)가 TAGO(도시코드 25)에서 받은 117개 노선 중
  동구 거점(대전역·대전복합터미널·동구청·판암역·대동역) 반경 2km 안에 정류장이 있는 노선만
- 노선도: routes_daejeon.json 정류장 목록을 같은 기준으로 걸러 routes.json 으로 저장
- 시외·고속·기차: 대전복합터미널(동구 동서대로 1689) 출발 노선과 대전역 열차 안내
- 지하철: 대전 도시철도 1호선 동구 구간 4개 역
"""
import json, math, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/workspace/daejeon-work'
OUT = os.path.join(BASE, 'data', 'bus.json')
OUT_R = os.path.join(BASE, 'routes.json')

ANCHORS = [
    ('대전역', 36.33229415, 127.43464452),
    ('대전복합터미널', 36.35032438, 127.43674997),
    ('동구청', 36.31177684, 127.45480491),
    ('판암역', 36.316961, 127.45842735),
    ('대동역', 36.32958578, 127.44283771),
]
RADIUS_KM = 2.0


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    d = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d))


def near(lat, lng):
    return any(hav((lat, lng), (a[1], a[2])) <= RADIUS_KM for a in ANCHORS)


def main():
    city = json.load(open(os.path.join(SRC, 'bus_daejeon.json'), encoding='utf-8'))['city']
    routes = json.load(open(os.path.join(SRC, 'routes_daejeon.json'), encoding='utf-8'))

    # 노선별 정류장 좌표 → 동구 거점 통과 여부
    by_no = {}
    for r in routes['routes']:
        hit = False
        for c in r.get('cs') or []:
            for st in c.get('stops') or []:
                try:
                    if len(st) >= 4 and near(float(st[2]), float(st[3])):
                        hit = True
                        break
                except Exception:
                    continue
            if hit:
                break
        by_no[r['no']] = by_no.get(r['no'], False) or hit

    keep, drop = [], []
    for r in city:
        if by_no.get(r['no']):
            keep.append(r)
        else:
            drop.append(r['no'])
    print('city routes', len(city), 'keep', len(keep), 'drop', len(drop))

    terminal = {
        'name': '대전복합터미널(고속·시외) · 대전역',
        'addr': '대전 동구 동서대로 1689(대전복합터미널) · 대전 동구 중앙로 215(대전역)',
        'tel': '대전복합터미널 042-628-2800 · 코레일 1544-7788',
        'date': '2026. 12. 13.',
    }
    inter = [
        {'id': 'dj-0', 'dest': '서울(경부·강남)', 'kind': '고속', 'fare': '예매처 확인', 'dur': '약 1시간 50분',
         'times': [], 'note': '대전복합터미널 출발 · 코버스에서 시각 확인', 'book': 'kobus'},
        {'id': 'dj-1', 'dest': '서울(동서울)', 'kind': '시외', 'fare': '예매처 확인', 'dur': '약 2시간',
         'times': [], 'note': '대전복합터미널 출발 · 버스타고에서 시각 확인', 'book': 'bustago'},
        {'id': 'dj-2', 'dest': '부산(부산역)', 'kind': '고속', 'fare': '예매처 확인', 'dur': '약 2시간 40분',
         'times': [], 'note': '대전복합터미널 출발', 'book': 'kobus'},
        {'id': 'dj-3', 'dest': '광주(유스퀘어)', 'kind': '고속', 'fare': '예매처 확인', 'dur': '약 2시간',
         'times': [], 'note': '대전복합터미널 출발', 'book': 'kobus'},
        {'id': 'dj-4', 'dest': '인천공항', 'kind': '공항', 'fare': '예매처 확인', 'dur': '약 2시간 30분',
         'times': [], 'note': '대전복합터미널 출발 · 공항버스 시각 확인', 'book': 'bustago'},
        {'id': 'dj-5', 'dest': '전주(시외)', 'kind': '시외', 'fare': '예매처 확인', 'dur': '약 1시간 10분',
         'times': [], 'note': '대전복합터미널·유성 출발 · 버스타고에서 시각 확인', 'book': 'bustago'},
        {'id': 'dj-6', 'dest': '대구(동대구)', 'kind': '고속', 'fare': '예매처 확인', 'dur': '약 1시간 40분',
         'times': [], 'note': '대전복합터미널 출발', 'book': 'kobus'},
        {'id': 'dj-7', 'dest': '서울역(KTX)', 'kind': '기차', 'fare': 'KTX 약 1시간', 'dur': '약 1시간',
         'times': [], 'note': '대전역 출발 · 코레일에서 시각 확인', 'book': 'korail'},
        {'id': 'dj-8', 'dest': '부산역(KTX)', 'kind': '기차', 'fare': 'KTX 약 1시간 30분', 'dur': '약 1시간 30분',
         'times': [], 'note': '대전역 출발 · 코레일에서 시각 확인', 'book': 'korail'},
        {'id': 'dj-9', 'dest': '서울(수서·SRT)', 'kind': '기차', 'fare': 'SRT 약 1시간', 'dur': '약 1시간',
         'times': [], 'note': '대전역 출발 · SRT에서 시각 확인', 'book': 'korail'},
        {'id': 'dj-10', 'dest': '오송(KTX)', 'kind': '기차', 'fare': 'KTX 약 20분', 'dur': '약 20분',
         'times': [], 'note': '대전역 출발 · 코레일에서 시각 확인', 'book': 'korail'},
    ]
    subway = [
        {'line': '1호선', 'st': '판암역', 'note': '1호선 기점 — 반석 방면 첫차 출발역, 환승주차장 있음'},
        {'line': '1호선', 'st': '신흥역', 'note': '판암~대전 구간'},
        {'line': '1호선', 'st': '대동역', 'note': '대동오거리 인근'},
        {'line': '1호선', 'st': '대전역', 'note': 'KTX·새마을·무궁화호 환승, 대전복합터미널은 버스로 이동'},
    ]

    city_out = [{'no': r['no'], 'dest': r.get('dest') or '', 'first': r.get('first') or '',
                 'last': r.get('last') or '', 'tp': r.get('note') or ''} for r in keep]
    city_out.sort(key=lambda x: (not x['no'].isdigit(), x['no'].rjust(4, '0')))

    json.dump({'city': city_out, 'terminal': terminal, 'inter': inter, 'subway': subway,
               'note': '국토교통부 TAGO(도시코드 25) 대전광역시 시내버스 노선 중 대전역·대전복합터미널·동구청·판암역·대동역 반경 2km 안에 정류장이 있는 노선입니다.',
               'src': 'TAGO 버스운행정보(2026-12-12) · 카카오맵 버스 · 2026-12-13 정리'},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    keep_routes = [r for r in routes['routes'] if by_no.get(r['no'])]
    json.dump({'updated': '2026-12-13', 'source': 'TAGO 국가대중교통정보센터 대전광역시(25) 경유정류소 · 카카오맵 버스노선',
               'routes': keep_routes},
              open(OUT_R, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('routes.json', len(keep_routes), '/', len(routes['routes']))
    print('dropped sample', drop[:20])


if __name__ == '__main__':
    main()
