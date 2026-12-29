# AI는 안 먹어 봤다

AI가 권한 매운 라면이 정말 그만큼 매운지, 시험 값과 먹어 본 사람의 판정으로 확인하는 웹입니다.

마트 라면 칸 앞에서 "맵찔이면 까르보불닭"이라는 AI 말을 믿어도 되나 싶을 때 엽니다. 둘 중 더 매운 쪽을 맞혀 보고, 먹어 본 라면을 누르면 다음에 도전할 한 그릇이 나옵니다. 먹은 뒤에는 AI 말이 맞았는지 판정합니다.

출처: [GenRank.com](https://www.genrank.com/ko-kr/q/food-instant-best-spicy-ramen)

## 쓰는 GenRank.com API

- `GET /api/v2/runs?language=ko&scope=national`: 새 측정 주가 끝났는지 봅니다.
- `GET /api/v2/questions/food-instant-best-spicy-ramen/results?language=ko&week=`: 그 주 AI 답과 답에 나온 라면 이름을 읽습니다.

한 번 돌 때 많아야 두 번 부릅니다. 저장소에는 어느 AI가 어떤 라면을 불렀는지와 짧은 인용만 있고, 답 원문은 없습니다. 추천 횟수는 비슷한 이름(예: 불닭볶음면 오리지널)을 묶어 직접 센 것이라 GenRank.com 순위표의 숫자와 조금 다릅니다.

## 매운 성분

[한국소비자원 시험(2026-11-10)](https://www.korea.kr/briefing/pressReleaseView.do?newsId=156788558)의 한 봉지당 캡사이신류 양입니다. 스프 1kg 기준은 국물 라면과 볶음면을 견줄 수 없어 쓰지 않습니다. 끓인 뒤 면만 재면 차이가 줄고, 느끼는 맛은 다를 수 있습니다.

## 실행

Node 20 이상, Python 3.10 이상, 구글 크롬이 있으면 됩니다. 설치할 패키지는 없습니다.

```bash
python3 scripts/build.py && node scripts/render.mjs && python3 -m http.server -d dist 8000
```

새 주 자료 받기:

```bash
GENRANK_API_KEY=... node scripts/fetch.mjs
```

시험:

```bash
node --test test/*.test.mjs
```

## 매주 갱신

`.github/workflows/weekly.yml`이 월요일과 화요일에 새 주를 받아 다시 올립니다. 추천 횟수, 기간, 처음 불린 라면이 바뀝니다. 받지 못하면 지난 주 자료를 보여 주고 화면에 그렇게 적습니다. AI 인용과 문제 네 개는 사람이 고른 것이라 측정 주를 함께 적어 둡니다.

## 한계

- 판정은 누른 기기에만 저장됩니다. 다른 사람의 판정은 모으지 않습니다.
- 한 주에 답이 여섯 개라 숫자가 흔들립니다. AI가 부른 이름은 품질이나 판매 순위가 아닙니다.
- 봉지 그림은 직접 그린 것이고 실제 포장이 아닙니다. 제조사, 소비자원과 관계없습니다.

## 만든 과정

자료 조사, 코드, 화면은 AI 코딩 도구 Claude Code로 만들었습니다. 사람이 한 일은 제출 전에 여기에 적습니다.

글꼴: Black Han Sans, IBM Plex Sans KR (SIL OFL 1.1). 코드: MIT.
