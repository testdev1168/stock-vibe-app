# 📈 주식 분석 대시보드 (개인용, Mistral 연동)

MTS 스타일의 정보 밀도 높은 주식 분석·브리핑·추천 대시보드입니다.
워렌 버핏(버크셔 해서웨이) 주주서한(1977-2024)의 6대 투자원칙을 반영한 분석을 제공합니다.

## 🏛️ 버핏 6대 투자원칙 (주주서한 기반)

| 원칙 | 주주서한 핵심 인용 | 적용 위치 |
|------|----------------|----------|
| ⏳ 장기 가치 투자 | "favorable long-term prospects" (1977년) | AI 프롬프트, 평가 패널 |
| 🏰 경제적 해자 | "moat-around-the-castle" (1986년), "economic franchise" 3요건 (1991년) | ROE/PER 기반 평가 |
| 🛡️ 재무 건전성 | "without undue leverage" (1979년), "debt moderate in size" (1984년) | 부채비율/현금흐름 평가 |
| 🦁 역발상 투자 | "Be fearful when others are greedy" (1986/2004/2008년) | 52주 위치/단기 등락 평가 |
| 🧠 이해 가능한 범위 | "one that we can understand" (1977/1980년) | 섹터/산업 단순성 평가 |
| 💰 가격과 가치 | "price is what you give, value is what you get" (1983년) | PER/PBR 안전마진 평가 |

📖 **원문 발췌**: `docs/berkshire_key_principles.md` (원본: 프로젝트 루트의 `Berkshire-Hathaway-Letters-to-Shareholders-to2024.md`, 2.8MB)

## 기능 (4대 핵심)

1. **📰 시황 브리핑** — 해외 증시 동향 + 국내 주요 뉴스 (오전 11시 기준)
2. **🎯 종목 진입 판단** — 실적·재무·이슈 종합 분석 + 버핏 6대 원칙 평가 (종합 등급 표시)
3. **🏆 종목 추천** — 재무제표 확인 기반, 국내/해외 탭 분리, 버핏 관점 선정 근거 포함
4. **👑 버핏 TOP 10** — 버핏 6대원칙(주주서한 기반)으로 전체 종목 평가 후 기준 부합 TOP 10 추천 + 종목별 추천 이유

## 프로젝트 구조

```
stock_vibe_app/
├── app.py                  # 메인 진입점 (3탭 + 버핏 6원칙 사이드바)
├── config.py               # 환경변수, 경로, 기본 설정
├── requirements.txt        # 필요 패키지
├── .env.example            # 환경변수 예시
├── .gitignore
├── docs/
│   └── berkshire_key_principles.md  # 주주서한 핵심 인용구 정리
├── services/
│   ├── __init__.py
│   ├── mock_data.py        # 목업 데이터 (버핏 6원칙 반영)
│   ├── cache_service.py    # 날짜별 캐시 + 폴백
│   ├── data_service.py     # 데이터 수집 진입점
│   ├── market_data.py      # yfinance 실제 시세/재무/지수
│   ├── news_service.py     # Google/Yahoo RSS 뉴스
│   ├── mistral_service.py  # Mistral AI 분석 (버핏 주주서한 프롬프트 적용)
│   └── buffett_principles.py  # 버핏 6대 원칙 정의 + 주주서한 인용 + 평가 모듈
├── ui/
│   ├── __init__.py
│   └── components.py       # MTS 스타일 UI + 버핏 6원칙 평가 패널
└── data/
    ├── cache/              # 날짜별 캐시 스냅샷 (자동 생성)
    └── watchlist/          # 관심 종목 저장소
```

## 실행 방법

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # MISTRAL_API_KEY 입력
streamlit run app.py
```

## 데이터 흐름

```
app.py (화면)
  → services/data_service.py (데이터 요청)
      → services/cache_service.py (당일 캐시 확인)
          → 있으면: 캐시 반환
          → 없으면: 실제 API 호출 → 캐시 저장
  → services/mistral_service.py (AI 분석 - 버핏 6원칙 프롬프트 적용)
  → services/buffett_principles.py (데이터 기반 6원칙 평가)
  → ui/components.py (MTS 스타일 + 버핏 원칙 패널 렌더링)
```
