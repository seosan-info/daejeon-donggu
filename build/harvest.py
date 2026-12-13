#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""카카오맵 공개 검색으로 대전 동구 상가(마트·운동·놀이터·키즈) 수집."""
import json, os, re, sys, time, urllib.parse, urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, 'raw')
UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
A = '대전 동구'

QUERIES = {
    'mart_big': [f'{A} 대형마트', f'{A} 이마트', f'{A} 롯데마트', f'{A} 홈플러스',
                 f'{A} 하나로마트', f'{A} 농협 하나로마트', f'{A} 코스트코', f'{A} 메가마트'],
    'mart_small': [f'{A} 슈퍼마켓', f'{A} 식자재마트', f'{A} 청과', f'{A} 정육점', f'{A} 반찬가게'],
    'mart_cvs': [f'{A} 편의점', f'{A} GS25', f'{A} CU편의점', f'{A} 세븐일레븐', f'{A} 이마트24'],
    'mart_life': [f'{A} 다이소', f'{A} 생활용품'],
    'mart_market': [f'{A} 전통시장', f'{A} 재래시장'],
    'fit_public': [f'{A} 수영장', f'{A} 체육센터', f'{A} 국민체육센터', f'{A} 구민체육센터',
                   f'{A} 테니스장', f'{A} 축구장', f'{A} 배드민턴', f'{A} 족구장'],
    'fit_gym': [f'{A} 헬스장', f'{A} 피트니스', f'{A} PT'],
    'fit_yoga': [f'{A} 요가', f'{A} 필라테스'],
    'fit_golf': [f'{A} 골프연습장', f'{A} 스크린골프', f'{A} 실내골프'],
    'fit_martial': [f'{A} 태권도', f'{A} 합기도', f'{A} 주짓수', f'{A} 복싱'],
    'park_play': [f'{A} 어린이공원', f'{A} 근린공원', f'{A} 놀이터', f'{A} 공원',
                  '대전 동구 어린이놀이터', '대전 동구 소공원'],
    'park_kids': [f'{A} 키즈카페', f'{A} 실내놀이터', f'{A} 어린이놀이시설',
                  f'{A} 키즈', f'{A} 실내체험'],
}


def search(q, page=1):
    url = 'https://search.map.kakao.com/mapsearch/map.daum?q=' + urllib.parse.quote(q) + f'&page={page}'
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode('utf-8', 'replace')).get('place') or []
        except Exception:
            time.sleep(1 + attempt)
    return []


def main():
    groups = sys.argv[1].split(',') if len(sys.argv) > 1 else list(QUERIES)
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 230
    cache_path = os.path.join(RAW, 'kakao_places.json')
    cache = json.load(open(cache_path, encoding='utf-8')) if os.path.exists(cache_path) else {}
    done_path = os.path.join(RAW, 'harvest_done.json')
    done = json.load(open(done_path, encoding='utf-8')) if os.path.exists(done_path) else []
    t0 = time.time()
    for g in groups:
        for q in QUERIES[g]:
            key = g + '|' + q
            if key in done:
                continue
            if time.time() - t0 > budget:
                print('budget', g, q, flush=True)
                json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False)
                json.dump(done, open(done_path, 'w', encoding='utf-8'), ensure_ascii=False)
                return
            got = 0
            for page in range(1, 8):
                places = search(q, page)
                if not places:
                    break
                stop = True
                for p in places:
                    addr = (p.get('address') or '') + ' ' + (p.get('new_address') or '')
                    if '동구' not in addr or '대전' not in addr:
                        continue
                    stop = False
                    pid = p.get('confirmid')
                    if pid and (pid not in cache or not cache[pid].get('lon')):
                        cache[pid] = {k: p.get(k) for k in
                                      ('confirmid', 'name', 'address', 'new_address', 'tel', 'lat', 'lon',
                                       'cate_name_depth1', 'cate_name_depth2', 'cate_name_depth3',
                                       'last_cate_name', 'brandName', 'homepage', 'addinfo_parking',
                                       'addinfo_nursery', 'meta_keywords_disp')}
                        cache[pid]['g'] = g
                        got += 1
                if stop:
                    break
                time.sleep(0.15)
            done.append(key)
            print(g, q, got, flush=True)
            json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump(done, open(done_path, 'w', encoding='utf-8'), ensure_ascii=False)
    print('total cached', len(cache))


if __name__ == '__main__':
    main()
