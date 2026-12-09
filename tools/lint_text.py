# -*- coding: utf-8 -*-
"""카드 HTML 과 캡션에 '제작 과정 메모'가 새어 나갔는지 잰다.

독자가 보는 글에는 검증 과정·편집 사정·발행 사정이 들어가면 안 된다.
2026-12-07 본지 제32호 8면이 「적지 않은 것과 출처」로 채워져 나가
「LLM 세션 리셋하셔야 할 것 같아요」라는 댓글을 받았다. 그 뒤로 이 검사를 통과해야 내보낸다.

사용법:  python3 lint_text.py <카드.html> [post.json 또는 캡션 .txt] ...
          → 걸린 문장을 보여 주고, 하나라도 있으면 종료 코드 1
"""
import sys, re, json, html as H

BAD = [
 # 검증·제작 과정
 r'적지\s*(않|못)', r'쓰지\s*(않았|못했|않는다|않기로)', r'싣지\s*(않|못)', r'넣지\s*(않았|못했)',
 r'확인(되|하)지\s*(않|못)', r'확인이\s*안', r'출처(가|에|는)?\s*(없|어긋|엇갈|밝히지|적지|보충)', r'원문(이|에|은)\s*(없|보충|밝히지)',
 r'수치(가|는)?\s*없', r'문서(에|가|는)\s*(없|어긋|엇갈)', r'사전이\s*(그렇게|밝히지)', r'두\s*출처', r'세\s*출처', r'출처\s*(두|세)\s*곳',
 r'보수적', r'단정하지\s*않', r'새로\s*조사', r'조사한\s*것은', r'되짚지\s*못',
 # 편집·발행 사정
 r'발행이\s*(막|밀)', r'뒤늦게\s*(나갔|올랐)', r'밀린\s*(편|건|호)', r'시간대', r'하루\s*밀려', r'자리가\s*릴스에', r'대기(열|분)',
 r'push', r'queue', r'status\.json', r'작업대', r'세션', r'LLM', r'검수', r'problems', r'넘쳤', r'조판\s*중',
 r'버퍼', r'예약\s*작업', r'맥이', r'깃허브', r'GitHub',
]
PAT = re.compile('|'.join(BAD), re.I)

def strip_html(s):
    s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S)
    s = re.sub(r'<script.*?</script>', ' ', s, flags=re.S)
    s = re.sub(r'<svg.*?</svg>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return H.unescape(s)

def sentences(text):
    text = re.sub(r'\s+', ' ', text)
    return [t.strip() for t in re.split(r'(?<=[.다요오지]\s)|(?<=[.!?])\s', text) if t.strip()]

def check(name, text):
    hits = []
    for sen in sentences(text):
        m = PAT.search(sen)
        if m: hits.append((m.group(0), sen[:110]))
    return hits

def main(paths):
    total = 0
    for p in paths:
        raw = open(p, encoding='utf-8').read()
        if p.endswith('.json'):
            j = json.loads(raw); text = (j.get('title','') + '\n' + j.get('caption',''))
        elif p.endswith('.html'):
            text = strip_html(raw)
        else:
            text = raw
        hits = check(p, text)
        total += len(hits)
        for w, sen in hits:
            print(f'  ✗ {p}  [{w}]  {sen}')
    print(f'--- leaks: {total}')
    sys.exit(1 if total else 0)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    main(sys.argv[1:])
