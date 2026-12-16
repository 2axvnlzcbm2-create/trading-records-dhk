# 자동매매 공개 기록 (금액 없음)

두 자동매매 봇의 기록을 금액 (USDT · 수량) 없이 시각 · 가격 · 비율 · % 로만 옮긴 것. 매일 새 줄만 덧붙이고, 매일 목록에 파일 크기 · sha256 을 적어 OpenTimestamps 로 비트코인에 도장 찍는다.

## 봇
- 봇1: 바이낸스 USDⓈ-M 선물 SOLUSDT, 4시간봉 이동평균 추세 (롱만), 실전 2026-10-22 부터. 원자료 = 거래소가 만든 체결 · 손익 기록 (읽기 전용 API).
- 봇2: 바이비트 USDT 무기한, 1시간봉 평균회귀 사다리 (롱만), 매일 거래대금 상위 50 종목. 2026-11-04 부터 모의 (mode=paper), 실전 전환 뒤 mode=live.

## 파일과 열
### bot1_fills.csv — 체결 하나씩
- fill_utc 체결 시각 (UTC) · symbol · side (buy / sell) · price 체결가
- notional_x_wallet 체결 명목 ÷ 그 시각 지갑 (배수) · maker 1 = 지정가 체결 · fee_pct_of_notional 수수료 ÷ 명목 (%) · trade_id 속한 거래 번호

### bot1_trades.csv — 거래 (포지션 0 → 열림 → 0) 하나씩
- entry_utc · exit_utc · hold_hours · entry_fills · exit_fills (체결 수)
- entry_avg · exit_avg 평균 진입 · 청산가 · price_move_pct 방향 × (청산 ÷ 진입 − 1) (%)
- exposure_x_wallet 진입 명목 ÷ 진입 때 지갑 · fee / funding / net_pct_wallet 수수료 · 펀딩 · 순손익 ÷ 진입 때 지갑 (%)
- trade_index 거래 순손익률을 차례로 곱한 지수 (1 에서 시작)

### bot1_daily.csv — UTC 하루씩
- SOLUSDT_close 그날 종가 (바이낸스 선물 일봉) · funded 그날 끝 (24:00 UTC) 선물 지갑에 자금이 있으면 1, 0 이면 0 · exposure_x_wallet 종가 기준 포지션 명목 ÷ 지갑
- day_pct 그날 봇1 손익 (체결 현금 흐름 + 포지션 × 종가 − 수수료 + 펀딩) ÷ 그날 시작 지갑 (%) — 시작에 0 이면 그날 처음 자금이 들어온 직후 지갑, 하루 내내 0 이면 0% · index day_pct 를 차례로 곱한 지수

### bot2_ladders.csv — 끝난 사다리 하나씩
- mode (paper / live) · start_utc 첫 체결 1시간봉 · end_utc 청산 1시간봉 · hours · steps 체결 차수
- exit_reason tp 익절 · sl 손절 · force 순위 이탈 청산 (manual = 수동) · skipped_steps 수량이 최소 단위보다 작아 건너뛴 차수
- entry_avg 평균 진입가 (순손익 · 수수료 · 펀딩 · 명목 · 청산가로 계산) · exit_price · price_move_pct (%)
- exposure_x_equity 최종 명목 ÷ 시작 자산 · capacity_x_equity 사다리 한도 ÷ 시작 자산 · fee / funding / net_pct_equity ÷ 시작 자산 (%)

### bot2_daily.csv — UTC 하루씩
- index 그날 마지막 정산 자산 ÷ 첫 자산 · day_pct · ladders_closed · tp · sl · other_exit · open_ladders 그날 끝 열린 사다리 · universe 그날 종목 수
- 실전 (mode=live, 2026-12-14 21:00 UTC 시작) 하루 줄: 매시 정산 자산의 변화에서 그 사이 거래소 입출금 (바이비트 통합 계좌 거래 기록 중 체결 · 펀딩 등 손익이 아닌 USDT 변화 = 이체) 을 빼고 나눈 비율을 곱한다 — day_pct = Π (자산_k − 입출금_k) ÷ 자산_(k−1) − 1, index = 실전 첫 정산부터의 곱. 입출금은 수익으로 세지 않는다. 정산 직후 몇십 초 안의 입출금은 다음 시간으로 셈 (그 시간 비율에 작은 오차).

## 정의 · 한계
- 지갑 = 거래소 계좌 지갑 잔고 (USDT, 미실현 손익 제외). 마지막 스냅샷에서 그 뒤의 손익 · 수수료 · 펀딩 · 입출금 흐름을 거꾸로 빼서 그 시각 값을 계산한다. 봇1 계좌에는 다른 종목 수동 매매가 있어 지갑 (분모) 에 그 몫이 들어가고, 봇1 수치 자체는 SOLUSDT 체결만 센다.
- 봇1 은 진입 크기를 계좌 전체 잔고로 정한다. 운용자가 자금을 다른 지갑 (현물 등) 으로 옮겨 선물 지갑이 0 인 동안 (funded 0) 에는 봇1 이 진입할 수 없다 — 그 동안 신호가 나와도 거래가 없다.
- 봇2 모의 (paper) 는 거래소 체결이 아니라 봇이 실시간 1시간봉으로 계산한 체결이다 (2026-11-04 ~ 12-07 점검: 바이비트 봉으로 다시 계산한 결과와 사다리 123 / 123 · 시간별 자산 811 / 811 일치).
- 끝난 지 1시간 지난 거래와 끝난 하루 (UTC) 만 적는다. 이미 적은 줄은 바꾸지 않는다 (csv 는 덧붙이기만). README.md · verify.py 는 설명 · 도구라 고쳐질 수 있다 (그날 판의 sha256 은 목록에 남음).

## 확인 방법 (누구나)
- 한 번에: 이 폴더에서 `python3 verify.py` → 매일 목록의 사슬과 공개 csv 의 그날 앞부분을 모두 대조 (아래 1 · 2 · 4).
1. 그날 목록 `manifests/YYYY-MM-DD.txt` 에 `full|append|same 크기 sha256 proof/public/파일이름` 줄이 있다 (proof/public/파일이름 = 이 폴더의 파일이름).
2. 지금 공개 파일의 앞 '크기' 바이트의 sha256 이 목록 값과 같으면 그 내용이 그날 이미 있었다: `head -c 크기 파일이름 | sha256sum`.
3. 목록 파일 자체의 시각은 `manifests/YYYY-MM-DD.txt.ots` (OpenTimestamps) 로 비트코인 블록에서 확인한다 — https://opentimestamps.org 에 .ots 를 올리고 같은 날짜 .txt 를 고르거나 `ots verify`. 목록에는 비공개 원자료의 sha256 도 있지만 내용은 드러나지 않는다.
4. 목록마다 전날 목록의 sha256 이 적혀 있어 빠진 날 · 바뀐 목록이 드러난다.
