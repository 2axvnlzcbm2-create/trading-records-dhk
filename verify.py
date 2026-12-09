#!/usr/bin/env python3
"""공개 기록 확인 (누구나, 표준 라이브러리만) — 이 폴더에서:  python3 verify.py
1. manifests/ 의 매일 목록이 사슬로 이어지는지 (각 목록 둘째 줄의 '이전 목록 sha256' = 바로 앞 목록 파일의 sha256)
2. 목록에 적힌 공개 csv (proof/public/파일이름 = 이 폴더의 파일이름) 의 '그날 크기만큼 앞부분' sha256 = 목록 값 → 그날 이미 있던 내용
3. 목록 자체의 시각 (비트코인) 은 manifests/날짜.txt.ots — https://opentimestamps.org 에 .ots 를 올리고 같은 날짜 .txt 를 고르거나 ots verify
"""
import hashlib, sys
from pathlib import Path

R = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()
mans = sorted((R / "manifests").glob("*.txt"))
if not mans: sys.exit("manifests/ 에 목록이 없음")
prev, bad = None, 0
for m in mans:
    t = m.read_bytes(); lines = t.decode("utf-8").splitlines(); chain = "첫 목록"
    if prev is not None:
        h = lines[1].split() if len(lines) > 1 else []
        ok = len(h) > 4 and h[4] == sha(prev); chain = "OK" if ok else "다름!"; bad += not ok
    n = good = 0; notes = []
    for ln in lines:
        p = ln.split(" ", 3)
        if len(p) < 4 or p[0] not in ("full", "append", "same") or not (p[3].startswith("proof/public/") and p[3].endswith(".csv")): continue
        f = R / p[3][len("proof/public/"):]; n += 1; size = int(p[1])
        b = f.read_bytes() if f.is_file() else None
        if b is not None and len(b) >= size and sha(b[:size]) == p[2]: good += 1
        else: notes.append(f.name + (" 없음" if b is None else " 다름!")); bad += 1
    print(f"{m.name}: 사슬 {chain} · 공개 csv {good}/{n} 일치" + (" · " + ", ".join(notes) if notes else ""))
    prev = t
print("결과:", "모두 일치" if not bad else f"!! 문제 {bad}건")
print("비트코인 시각: manifests/날짜.txt.ots → https://opentimestamps.org 에 올리고 같은 날짜 .txt 고르기 (또는 ots verify)")
sys.exit(1 if bad else 0)
