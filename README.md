# 📈 주식 분석 대시보드 (개인용, Mistral 연동)

MTS 스타일의 정보 밀도 높은 주식 분석·브리핑·추천 대시보드입니다.

## 기능 (3대 핵심)

1. **📰 시황 브리핑** — 해외 증시 동향 + 국내 주요 뉴스 (오전 11시 기준)
2. **🎯 종목 진입 판단** — 실적·재무·이슈 종합 분석, 진입 신호/근거/리스크/분할 전략
3. **🏆 종목 추천** — 재무제표 확인 기반, 국내/해외 탭 분리

## 프로젝트 구조

```
stock_vibe_app/
├── app.py                  # 메인 진입점 (화면 레이아웃 조립)
├── config.py               # 환경변수, 경로, 기본 설정
├── requirements.txt        # 필요 패키지
├── .env.example            # 환경변수 예시 (.env로 복사 후 사용)
├── .gitignore
├── services/
│   ├── __init__.py
│   ├── mock_data.py        # 1단계 목업 데이터
│   ├── cache_service.py    # 날짜별 캐시 + 폴백
│   ├── data_service.py     # 데이터 수집 (시세/재무/뉴스)
│   └── mistral_service.py  # Mistral AI 분석 (추후 연동)
├── ui/
│   ├── __init__.py
│   └── components.py       # MTS 스타일 UI 컴포넌트
└── data/
    ├── cache/              # 날짜별 캐시 스냅샷 (자동 생성)
    └── watchlist/          # 관심 종목 저장소
```

## 실행 방법

```bash
# 1. 가상환경 생성 및 활성화
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 환경변수 설정 (선택)
copy .env.example .env        # Windows
# .env 파일에 MISTRAL_API_KEY 입력

# 4. 앱 실행
streamlit run app.py
```

## 데이터 흐름

```
app.py (화면)
  → services/data_service.py (데이터 요청)
      → services/cache_service.py (당일 캐시 확인)
          → 있으면: 캐시 반환
          → 없으면: services/mock_data.py (목업) 또는 실제 API 호출 → 캐시 저장
  → ui/components.py (MTS 스타일 렌더링)
```

## 개발 단계

- [x] 1단계: 목업 데이터 + 기능 분리 뼈대 + 실행 확인
- [ ] 2단계: Mistral API 실제 연동
- [ ] 3단계: 실제 시세/재무/뉴스 데이터 수집 모듈 연결
- [ ] 4단계: 클라우드 배포 (모바일 접속)
