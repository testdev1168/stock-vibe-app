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
    워렌 버핏의 4대 투자원칙(장기 가치, 경제적 해자, 재무 건전성, 역발상)을 반영합니다.
    실제 구현 시: Mistral AI가 재무/시세/이슈를综合分析하여 반환
    """
    from services.buffett_principles import BUFFETT_PRINCIPLES
    return {
        "symbol": symbol,
        "name": name,
        "fetched_at": datetime.now().isoformat(),
        "signal": "분할 매수 유리",
        "signal_color": "green",
        "confidence": 78,
        "reasons": [
            "[장기 가치] 최근 4분기 영업이익이 전년 동기 대비 32% 증가, 10년 관점의収益성 유지",
            "[경제적 해자] 업계 선도 브랜드 파워와 높은 고객 전환비용으로 경쟁우위 확보",
            "[재무 건전성] 부채비율 85%로 업계 평균(120%) 대비 낮고, 영업현금흐름 풍부",
            "[역발상] 최근 3개월 주가가 200일선 위에서 지지 확인, 공포 구간 매수 기회",
            "최근 공시: 대규모 수주 계약 체결 (약 1조 원) - 장기収益성 minh chứng",
        ],
        "risks": [
            "단기 과매수 구간 (RSI 68) - 조정 가능성",
            "원자재 가격 상승에 따른 마진 압박 우려",
            "경쟁사 신제품 출시로 점유율 하락 가능성 - 해자 잠식 우려",
        ],
        "strategy": "현재가 대비 -3% 구간부터 3회 분할 진입, 목표수익률 +15%, 손절 -7%. 장기 보유 관점에서 3-5년 이상 보유 권장.",
        "buffett_entry_prices": {
            "current_price": 72000,
            "position_52": "중간",
            "entries": [
                {"stage": "1차 진입", "price": 68400, "weight": "30%", "desc": "현재가 -5% (3,600원 하락) - 단기 조정 시 소량 진입"},
                {"stage": "2차 진입", "price": 63400, "weight": "30%", "desc": "현재가 -12% 또는 MA20 지지선 - 조정 본격화 시 추가 진입"},
                {"stage": "3차 진입", "price": 57600, "weight": "40%", "desc": "현재가 -20% 또는 52주 저점 - 공포 구간 역발상 진입 (최대 비중)"},
            ],
            "stop_loss": 51800,
            "target": 90000,
            "reference_lines": {"ma20": 65000, "ma200": 58000, "low_52": 52000, "high_52": 85000},
        },
        "buffett_view": "워렌 버핏의 관점에서 보면, 이 종목은優良한 경제적 해자를 갖추고 있어 장기 투자에 적합합니다. 부채비율이 낮고 현금흐름이 풍부해 재무적으로 건전하며, 10년 이상 보유할 만한 비즈니스 모델을 갖추고 있습니다. 다만 현재 PER이 다소 높은 편이라, '시장이 공포에 빠졌을 때' 분할 매수하는 것이 좋겠습니다. 버핏은 'price is what you pay, value is what you get'이라 했듯이, 적정 가격에 매수하는 것이 중요합니다.",
        "buffett_evaluation": {
            "overall_score": 76.5,
            "grade": "B",
            "principles": {
                "long_term_value": {"score": 80, "status": "우수", "comment": "장기 수익성 성장 추세 확인, 대형주 안정성"},
                "economic_moat": {"score": 75, "status": "우수", "comment": "브랜드 파워 및 전환비용으로 경쟁우위 확보"},
                "financial_soundness": {"score": 70, "status": "양호", "comment": "부채비율 85% - 낮음, ROE 양호, 현금흐름 풍부"},
                "contrarian": {"score": 82, "status": "우수", "comment": "52주 저점 대비 25% 위치 - 공포 구간 매수 기회"},
                "circle_of_competence": {"score": 80, "status": "우수", "comment": "명확한 섹터(반도체), 단순한 비즈니스 모델"},
                "price_vs_value": {"score": 65, "status": "양호", "comment": "PER 14.2 - 적정 수준, 안전마진 존재"},
            },
        },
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


def get_buffett_top10() -> dict:
    """버핏 6대원칙 기반 TOP 10 추천 목업 데이터"""
    from datetime import datetime

    def _mk(rank, name, symbol, market, sector, grade, score, reason, price, change, pe, roe, dte):
        return {
            "rank": rank, "name": name, "symbol": symbol, "market": market, "sector": sector,
            "overall": {"grade": grade, "overall_score": score, "principles": {
                "long_term_value": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": "장기収益성 양호"},
                "economic_moat": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": "경쟁우위 존재"},
                "financial_soundness": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": f"부채비율 {dte}%"},
                "contrarian": {"score": 60, "status": "양호", "comment": "중립적 위치"},
                "circle_of_competence": {"score": 80, "status": "우수", "comment": f"명확한 섹터: {sector}"},
                "price_vs_value": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": f"PER {pe}"},
            }},
            "buffett_eval": {"principles": {
                "long_term_value": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": "장기収益성 양호"},
                "economic_moat": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": "경쟁우위 존재"},
                "financial_soundness": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": f"부채비율 {dte}%"},
                "contrarian": {"score": 60, "status": "양호", "comment": "중립적 위치"},
                "circle_of_competence": {"score": 80, "status": "우수", "comment": f"명확한 섹터: {sector}"},
                "price_vs_value": {"score": score, "status": "우수" if score >= 75 else "양호", "comment": f"PER {pe}"},
            }},
            "reason": reason,
            "display": {"price": price, "change_pct": change, "pe_ratio": pe, "roe": roe, "debt_to_equity": dte, "market_cap": 1e12},
        }

    top10 = [
        _mk(1, "NVIDIA", "NVDA", "overseas", "AI 반도체", "A", 88, "종합 A등급(88점). 경제적 해자(88점)에서 특히優秀 - GPU 독점적 지위와 AI 수요 폭증. 재무 건전성(85점) - 부채비율 25%로 優良.", 145000, 2.3, 42.3, 0.582, 25),
        _mk(2, "Microsoft", "MSFT", "overseas", "빅테크", "A", 85, "종합 A등급(85점). 장기 가치(85점) - 클라우드/AI 장기 성장성. 경제적 해자(82점) - 생태계 잠금효과.", 420, 1.5, 32.1, 0.351, 35),
        _mk(3, "삼성전자", "005930", "domestic", "반도체", "B", 78, "종합 B등급(78점). 장기 가치(80점) - HBM 수주 본격화. 재무 건전성(75점) - 부채비율 85%로 안정적.", 72000, -1.2, 14.2, 0.124, 85),
        _mk(4, "TSMC", "TSM", "overseas", "반도체", "B", 76, "종합 B등급(76점). 경제적 해자(78점) - 선단공정 독점技術. 장기 가치(75점) - AI 칩 수주 확대.", 180, 0.8, 18.9, 0.284, 45),
        _mk(5, "Apple", "AAPL", "overseas", "빅테크", "B", 74, "종합 B등급(74점). 경제적 해자(80점) - 브랜드 충성도最高. 재무 건전성(72점) - 현금창출력優秀.", 185, 0.5, 28.5, 0.45, 145),
        _mk(6, "SK하이닉스", "000660", "domestic", "반도체", "B", 72, "종합 B등급(72점). 장기 가치(75점) - HBM 점유율 확대. 경제적 해자(70점) - 기술력 기반 경쟁우위.", 145000, 1.8, 11.5, 0.098, 95),
        _mk(7, "KB금융", "105560", "domestic", "금융", "B", 70, "종합 B등급(70점). 재무 건전성(75점) - 건전한 자본비율. 가격과 가치(72점) - PER 5.2 저평가.", 58000, -0.5, 5.2, 0.132, 40),
        _mk(8, "Broadcom", "AVGO", "overseas", "AI 반도체", "B", 69, "종합 B등급(69점). 경제적 해자(72점) - 커스텀 AI 칩 과점. 장기 가치(70점) - AI 인프라 수혜.", 175, 2.1, 35.0, 0.38, 55),
        _mk(9, "한화에어로스페이스", "012450", "domestic", "조선/방산", "A", 80.8, "종합 A등급(80.8점). 버핏 6대원칙 충족 종목. 방산 수주 잔고 充分,長期 가치우수.", 716000, 1.58, 13.7, 0.150, 88),
        _mk(10, "네이버", "035420", "domestic", "플랫폼/IT", "C", 63, "종합 C등급(63점). 경제적 해자(68점) - 검색/커머스 생태계. 장기 가치(65점) - AI 转換 모멘텀.", 210000, -1.8, 18.7, 0.101, 80),
    ]

    return {
        "fetched_at": datetime.now().isoformat(),
        "top10": top10,
        "summary": {"avg_score": 74.3, "avg_grade": "B", "strongest_principle": "economic_moat", "count": 10},
        "total_evaluated": 37,
        "is_mock": True,
        "criteria": {"min_roe_pct": 10.0, "max_debt_to_equity": 150.0, "min_overall_score": 50.0, "principles_count": 6},
    }
