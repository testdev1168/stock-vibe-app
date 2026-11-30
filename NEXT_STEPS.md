# 내일 작업 이어서 할 때 (리눅스 노트북)

## 현재까지 완료
- 앱 코드 전체 완성 (Streamlit + Mistral AI + yfinance + 뉴스 RSS)
- 로컬 Git 초기화 + 첫 커밋 완료
- cloudflared 설치 완료

## 남은 작업 3단계

### 1. GitHub 저장소 생성 + push
GitHub.com 로그인 (testdev1168@gmail.com) → New repository → `stock-vibe-app` (Private) → Create 후:

```bash
cd C:\Users\jdh\Desktop\trade\stock_vibe_app   # 또는 리눅스에서 클론 후

git remote add origin https://github.com/testdev1168/stock-vibe-app.git
git branch -M main
git push -u origin main
```

### 2. 리눅스에서 클론 + 실행
```bash
git clone https://github.com/testdev1168/stock-vibe-app.git
cd stock-vibe-app
pip install -r requirements.txt
cp .env.example .env    # MISTRAL_API_KEY 입력
streamlit run app.py
```

### 3. Streamlit Cloud 영구 배포 (모바일 24시간 접속용)
1. https://share.streamlit.io/ 로그인
2. New app → 저장소 `testdev1168/stock-vibe-app` → Branch `main` → File `app.py`
3. Advanced settings → Secrets:
   ```
   MISTRAL_API_KEY = "mstrl_..."
   ```
4. Deploy → `https://stock-vibe-app.streamlit.app` 고정 URL

## 앱 구조 요약
```
stock_vibe_app/
├── app.py                  # 메인 (3탭: 브리핑/진입판단/추천)
├── config.py               # 환경변수, 경로
├── services/
│   ├── market_data.py      # yfinance 실제 시세/재무/지수
│   ├── news_service.py     # Google/Yahoo RSS 뉴스 + 섹터별 25건
│   ├── mistral_service.py  # Mistral AI 분석/번역 (REST 직접호출)
│   ├── data_service.py     # 캐시 연동 진입점
│   └── cache_service.py    # 날짜별 캐시 + 폴백
├── ui/components.py        # 다크테마 카드 UI
└── data/cache/             # 당일 캐시 (자동)
```
