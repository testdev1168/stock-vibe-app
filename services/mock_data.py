"""
mock_data.py - 1단계 목업 데이터 모듈

역할:
  - 실제 API(주식 시세, 뉴스, 재무제표 등)를 연결하기 전에
    화면이ちゃん히 동작하는지 확인하기 위한 가짜 데이터를 제공합니다.
  - 추후 실제 데이터 서비스가 완성되면 이 모듈은 사용되지 않습니다.

포함된 목업 데이터:
  - 시황/뉴스 브리핑 (해외 증시 + 국내 뉴스)
  - 종목 진입 판단 분석 결과
  -国内/해외 종목 추천 리스트
"""

from datetime import datetime


def get_market_briefing() -> dict:
    """
    전체 시황 및 뉴스 브리핑 목업 데이터를 반환합니다.
    실제 구현 시: 해외 증시 동향 + 국내 주요 뉴스를 크롤링/수집して 반환
    """
    return {
        "fetched_at": datetime.now().isoformat(),
        "session": "당일 오전 브리핑",
        "overseas": [
            {
                "market": "미국 나스닥",
                "change": "+1.24%",
                "headline": "AI 반도체 수요 호조로 나스닥 상승 마감",
                "summary": "엔비디아 실적 기대감이 지수를 끌어올렸습니다.",
            },
            {
                "market": "미국 S&P 500",
                "change": "+0.58%",
                "headline": "S&P 500, 연준 금리 인하 기대에 완만한 오름세",
                "summary": "연준議事록에서 인하 시사 발언이 이어졌습니다.",
            },
            {
                "market": "일본 닛kei 225",
                "change": "-0.31%",
                "headline": "엔화 강세로 닛케이 소폭 하락",
                "summary": "엔/달러 환율 상승이輸出주에 부담을 줬습니다.",
            },
        ],
        "domestic": [
            {
                "headline": "외국인, 3거래일 만에 순매수 전환",
                "summary": "코스피 2,500선 회복試도, 외국인 1,200억 순매수.",
                "impact": "긍정적",
            },
            {
                "headline": "반도체株, 실적 개선 기대에 강세",
                "summary": "삼성전자·SK하이닉스 동반 상승,機関 매수세 유입.",
                "impact": "긍정적",
            },
            {
                "headline": "바이오, 신약 임상 3상 결과 대기",
                "summary": "관련 종목 변동성 확대, 결과 발표 임박.",
                "impact": "중립적",
            },
        ],
    }


def get_stock_analysis(symbol: str, name: str) -> dict:
    """
    종목 진입 판단 목업 분석 결과를 반환합니다.
    실제 구현 시: Mistral AI가 재무/시세/이슈를 종합 분석하여 반환
    """
    return {
        "symbol": symbol,
        "name": name,
        "fetched_at": datetime.now().isoformat(),
        "signal": "분할 매수 유리",
        "signal_color": "green",
        "confidence": 78,
        "reasons": [
            "최근 4분기営業利益이 전년 동기 대비 32% 증가",
            "부채비율 85%로 업계 평균(120%) 대비 안정적",
            "최근 3개월 주가가 200일선 위에서 지지 확인",
            "최근 공시: 대규모 수주 계약 체결 (약 1조 원)",
        ],
        "risks": [
            "단기 과매수 구간 (RSI 68) - 조정 가능성",
            "원자재 가격 상승에 따른 마진 압박 우려",
            "경쟁사 신제품 출시로 점유율 하락 가능성",
        ],
        "strategy": "현재가 대비 -3% 구간부터 3회 분할 진입,目標수익률 +15%, 손절 -7%",
    }


def get_recommendations(market: str = "domestic") -> dict:
    """
    재무제표 기반 종목 추천 목업 데이터를 반환합니다.
    market: 'domestic'(국내) 또는 'overseas'(해외)
    """
    if market == "domestic":
        return {
            "market": "국내",
            "fetched_at": datetime.now().isoformat(),
            "banner": {
                "title": "국내 수급 집중 구간: 반도체 · 2차전지",
                "description": "외국인·기관 동반 순매수, 실적 개선 확인된 종목 중심",
            },
            "stocks": [
                {"rank": 1, "name": "삼성전자", "symbol": "005930", "sector": "반도체", "roe": "12.4%", "per": "14.2", "reason": "HBM 수주 본격화,利益率 개선確認"},
                {"rank": 2, "name": "SK하이닉스", "symbol": "000660", "sector": "반도체", "roe": "9.8%", "per": "11.5", "reason": "DDR5 전환 가속화 수혜"},
                {"rank": 3, "name": "LG에너지솔루션", "symbol": "373220", "sector": "2차전지", "roe": "7.2%", "per": "22.1", "reason": "북미IRA 수혜, 수주 잔고 充分"},
                {"rank": 4, "name": "NAVER", "symbol": "035420", "sector": "플랫폼", "roe": "10.1%", "per": "18.7", "reason": "광고·커머스 고성장 지속"},
                {"rank": 5, "name": "카카오", "symbol": "035720", "sector": "플랫폼", "roe": "-2.3%", "per": "N/A", "reason": "구조조정 효과 확인,kehr Cai симметрич 的 aprobado"},
            ],
        }
    else:
        return {
            "market": "해외",
            "fetched_at": datetime.now().isoformat(),
            "banner": {
                "title": "해외 수급 집중 구간: AI 반도체 · 빅테크",
                "description": "나스닥 AI関連株中心, 실적 모멘텀 확인 종목",
            },
            "stocks": [
                {"rank": 1, "name": "NVIDIA", "symbol": "NVDA", "sector": "AI 반도체", "roe": "58.2%", "per": "42.3", "reason": "데이터센터 GPU 수요 폭증 지속"},
                {"rank": 2, "name": "Microsoft", "symbol": "MSFT", "sector": "빅테크", "roe": "35.1%", "per": "32.1", "reason": "Azure AI 서비스 고성장"},
                {"rank": 3, "name": "TSMC", "symbol": "TSM", "sector": "반도체", "roe": "28.4%", "per": "18.9", "reason": "선단공정 수주 확대"},
                {"rank": 4, "name": "Amazon", "symbol": "AMZN", "sector": "빅테크", "roe": "22.7%", "per": "45.2", "reason": "AWS 클라우드 需要 회복세"},
                {"rank": 5, "name": "ASML", "symbol": "ASML", "sector": "장비", "roe": "31.5%", "per": "28.6", "reason": "EUV 장비 독점供給 지위"},
            ],
        }
