"""
data_service.py - 실제 데이터 수집 서비스 모듈 (2단계)

역할:
  - 실제 데이터 소스(yfinance, 뉴스 RSS, Mistral API) 연동
  - 실패 시 목업 데이터로 자동 폴백
  - 캐시 서비스와 연동하여 당일 데이터 재사용

데이터 흐름:
  fetch_*() → 실제 소스 시도 (market_data / news_service / mistral_service)
            → 실패 시 mock_data 폴백
            → cache_service로 저장/재사용
"""

from services import mock_data, market_data, news_service, mistral_service
from services.cache_service import get_or_fetch, set_cached
from services.buffett_principles import (
    evaluate_buffett_principles,
    get_overall_buffett_score,
    rank_stocks_by_buffett,
    generate_buffett_recommendation_reason,
    get_buffett_top10_summary,
    calculate_buffett_entry_prices,
)


# ── 시황 및 뉴스 브리핑 ──────────────────────────────

def _fetch_briefing_real() -> dict:
    """실제 소스로 시황 브리핑 데이터 수집"""
    # 1. 지수 데이터 (yfinance) - 통일된 포맷: {key, name, close, change_pct}
    indices = market_data.get_index_data()
    # 2. 뉴스 (RSS)
    news_briefing = news_service.get_briefing()

    result = {
        "fetched_at": news_briefing.get("fetched_at", ""),
        "session": "실시간 브리핑",
        "overseas": news_briefing.get("overseas", []),
        "domestic": news_briefing.get("domestic", []),
        "indices": indices,  # 통일 포맷: key/name/close/change_pct
    }
    return result


def fetch_market_briefing(force_refresh: bool = False) -> tuple[dict, bool]:
    """
    전체 시황/뉴스 브리핑 데이터를 가져옵니다.
    실제 소스 실패 시 목업으로 폴백.
    반환: (데이터, 캐시 사용 여부)
    """
    if force_refresh:
        try:
            data = _fetch_briefing_real()
        except Exception:
            data = mock_data.get_market_briefing()
        set_cached("market_briefing", data)
        return data, False

    def _fetch():
        try:
            return _fetch_briefing_real()
        except Exception:
            return mock_data.get_market_briefing()

    return get_or_fetch("market_briefing", _fetch)


# ── 종목 분석 ────────────────────────────────────────

def _fetch_analysis_real(symbol: str, name: str) -> dict:
    """실제 데이터 기반 종목 분석 (시세 + 재무제표 + 뉴스 + AI)"""
    market = "overseas" if not (symbol.isdigit() and len(symbol) == 6) else "domestic"

    # 1. 기본 정보 (현재가, PER, ROE 등)
    stock_info = market_data.get_stock_info(symbol, market)
    # 2. 시세 히스토리 (6개월)
    price_hist = None
    try:
        price_hist = market_data.get_price_history(symbol, period="6mo", market=market)
    except Exception:
        pass
    # 3. 재무제표 (분기/연간 손익 + 재무상태표 + 현금흐름)
    financials = None
    try:
        financials = market_data.get_financials(symbol, market)
    except Exception:
        pass
    # 4. 관련 뉴스 (섹터 전망 수준으로 10건)
    stock_news = news_service.get_stock_news(name, max_items=10)

    # 5. Mistral AI 분석 (시세 + 재무제표 + 뉴스 전체 전달)
    analysis = mistral_service.analyze_stock(
        symbol, name,
        market_data={
            "info": stock_info,
            "price_history": {k: price_hist.get(k) for k in ("latest_close", "latest_ma20", "latest_ma60", "latest_ma200", "data_points")} if price_hist else None,
            "financials": financials,  # 분기/연간 재무제표 전체
        },
        news_items=stock_news,
    )

    # 실제 데이터 표시용 요약
    # 버핏식 분할 진입 가격대 계산
    analysis["buffett_entry_prices"] = calculate_buffett_entry_prices(stock_info)
    # 재무 추이 (연간)
    try:
        analysis["financial_trends"] = market_data.get_financial_trends(symbol, market)
    except Exception:
        analysis["financial_trends"] = None
    analysis["real_data"] = {
        "current_price": stock_info.get("current_price"),
        "change_pct": stock_info.get("change_pct"),
        "market_cap": stock_info.get("market_cap"),
        "pe_ratio": stock_info.get("pe_ratio"),
        "pb_ratio": stock_info.get("pb_ratio"),
        "roe": stock_info.get("roe"),
        "debt_to_equity": stock_info.get("debt_to_equity"),
        "sector": stock_info.get("sector"),
        "ma20": price_hist.get("latest_ma20") if price_hist else None,
        "ma200": price_hist.get("latest_ma200") if price_hist else None,
        "news_count": len(stock_news),
        "has_financials": financials is not None and bool(financials.get("quarterly") or financials.get("annual")),
    }
    return analysis


def fetch_stock_analysis(symbol: str, name: str, force_refresh: bool = False) -> tuple[dict, bool]:
    """
    종목 진입 판단 분석 데이터를 가져옵니다.
    실제 데이터 + AI 분석, 실패 시 목업 폴백.
    """
    key = f"stock_analysis_{symbol}"
    if force_refresh:
        try:
            data = _fetch_analysis_real(symbol, name)
        except Exception:
            data = mock_data.get_stock_analysis(symbol, name)
        set_cached(key, data)
        return data, False

    def _fetch():
        try:
            return _fetch_analysis_real(symbol, name)
        except Exception:
            return mock_data.get_stock_analysis(symbol, name)

    return get_or_fetch(key, _fetch)


# ── 종목 추천 ────────────────────────────────────────

# 섹터별 추천 종목 (한글명 포함, 섹터당 3~4개)
DOMESTIC_SECTORS = {
    "반도체": [
        ("005930", "삼성전자"), ("000660", "SK하이닉스"), ("009150", "삼성전기"), ("042700", "한미반도체"),
    ],
    "2차전지": [
        ("373220", "LG에너지솔루션"), ("051910", "LG화학"), ("086520", "에코프로"), ("247540", "에코프로비엠"),
    ],
    "바이오/제약": [
        ("207940", "삼성바이오로직스"), ("068270", "셀트리온"), ("326030", "SK바이오팜"), ("128940", "한미약품"),
    ],
    "플랫폼/IT": [
        ("035420", "네이버"), ("035720", "카카오"), ("259960", "크래프톤"), ("036570", "엔씨소프트"),
    ],
    "금융": [
        ("105560", "KB금융"), ("055550", "신한지주"), ("086790", "하나금융지주"), ("316140", "우리금융지주"),
    ],
    "조선/방산": [
        ("009540", "HD한국조선해양"), ("012450", "한화에어로스페이스"), ("042660", "한화오션"), ("329180", "현대로템"),
    ],
    "자동차/부품": [
        ("005380", "현대차"), ("000270", "기아"), ("012330", "현대모비스"), ("003670", "포스코퓨처엠"),
    ],
}

OVERSEAS_SECTORS = {
    "AI 반도체": [
        ("NVDA", "NVIDIA"), ("TSM", "TSMC"), ("AVGO", "Broadcom"), ("AMD", "AMD"),
    ],
    "빅테크": [
        ("MSFT", "Microsoft"), ("AAPL", "Apple"), ("GOOGL", "Alphabet"), ("AMZN", "Amazon"), ("META", "Meta"),
    ],
    "클라우드/인프라": [
        ("ORCL", "Oracle"), ("CRM", "Salesforce"), ("NOW", "ServiceNow"), ("PLTR", "Palantir"),
    ],
}


def _fetch_recommendations_real(market: str) -> dict:
    """섹터별 실제 재무데이터 기반 종목 추천 생성"""
    sectors_map = DOMESTIC_SECTORS if market == "domestic" else OVERSEAS_SECTORS
    result_sectors = []

    for sector_name, watch in sectors_map.items():
        stocks = []
        for rank, (symbol, kr_name) in enumerate(watch, 1):
            try:
                info = market_data.get_stock_info(symbol, market)
                roe = info.get("roe")
                roe_str = f"{roe * 100:.1f}%" if roe else "N/A"
                pe = info.get("pe_ratio")
                pe_str = f"{pe:.1f}" if pe else "N/A"

                stocks.append({
                    "rank": rank,
                    "name": kr_name,  # 한글명 우선
                    "symbol": symbol,
                    "sector": sector_name,
                    "roe": roe_str,
                    "per": pe_str,
                    "price": info.get("current_price"),
                    "change_pct": info.get("change_pct"),
                    "market_cap": info.get("market_cap"),
                    "reason": "",  # 아래에서 AI 생성
                })
            except Exception:
                stocks.append({
                    "rank": rank, "name": kr_name, "symbol": symbol,
                    "sector": sector_name, "roe": "N/A", "per": "N/A",
                    "price": None, "change_pct": None, "reason": "데이터 수집 실패",
                })

        # 섹터 내 종목들의 선정 이유를 AI가 생성
        if stocks:
            try:
                stock_summary = [{"name": s["name"], "symbol": s["symbol"],
                                  "roe": s["roe"], "per": s["per"],
                                  "change": f"{s['change_pct']:+.2f}%" if s.get("change_pct") is not None else "N/A"}
                                 for s in stocks]
                reason = mistral_service.get_recommendation_rationale(stock_summary, f"{market} {sector_name}")
            except Exception:
                reason = f"{sector_name} 섹터 내 재무지표(ROE/PER) 및 수급確認 종목"
        else:
            reason = ""

        result_sectors.append({
            "sector": sector_name,
            "reason": reason,
            "stocks": stocks,
        })

    return {
        "market": "국내" if market == "domestic" else "해외",
        "fetched_at": __import__("datetime").datetime.now().isoformat(),
        "banner": {
            "title": f"{'국내' if market == 'domestic' else '해외'} 섹터별 실시간 추천",
            "description": "yfinance 실제 재무지표(ROE/PER/현재가) 기반, Mistral AI 선정 이유 포함",
        },
        "sectors": result_sectors,
        "stocks": [s for sec in result_sectors for s in sec["stocks"]],  # 기존 호환용 flat 리스트
    }


def fetch_recommendations(market: str = "domestic", force_refresh: bool = False) -> tuple[dict, bool]:
    """
    재무제표 기반 종목 추천 데이터를 가져옵니다.
    실제 데이터 실패 시 목업 폴백.
    """
    key = f"recommendations_{market}"
    if force_refresh:
        try:
            data = _fetch_recommendations_real(market)
        except Exception:
            data = mock_data.get_recommendations(market)
        set_cached(key, data)
        return data, False

    def _fetch():
        try:
            return _fetch_recommendations_real(market)
        except Exception:
            return mock_data.get_recommendations(market)

    return get_or_fetch(key, _fetch)


# ── 섹터 전망 분석 ────────────────────────────────────

SECTOR_NEWS_COLLECT_COUNT = 25   # AI 분석용 실제 수집 건수 (섹터당)
SECTOR_NEWS_DISPLAY_COUNT = 4    # 화면 표시용 건수 (섹터당)


def _fetch_sector_analysis_real() -> dict:
    """
    섹터별 뉴스 수집(25건) → Mistral AI 전망 분석
    - AI 분석에는 섹터당 25건 전체 사용
    - 화면 표시용(display_news)은 상위 4건만 분리 저장
    """
    # 1. 섹터당 25건씩 수집 (AI 판단용)
    sector_news_full = news_service.get_sector_news(max_per_sector=SECTOR_NEWS_COLLECT_COUNT)
    # 2. 화면 표시용 4건만 분리
    sector_news_display = {
        sector: items[:SECTOR_NEWS_DISPLAY_COUNT]
        for sector, items in sector_news_full.items()
    }
    # 3. AI 분석 (전체 25건 사용)
    analysis = mistral_service.analyze_sector_outlook(sector_news_full)
    # 4. 결과에 표시용 뉴스와 실제 수집 건수 기록
    analysis["raw_news"] = sector_news_full          # 전체 (참고용)
    analysis["display_news"] = sector_news_display    # 화면 표시용 4건
    # 각 섹터에 실제 수집 건수 명시
    for s in analysis.get("sectors", []):
        s["news_count"] = len(sector_news_full.get(s.get("name", ""), []))
        s["display_count"] = min(s["news_count"], SECTOR_NEWS_DISPLAY_COUNT)
    return analysis


def fetch_sector_analysis(force_refresh: bool = False) -> tuple[dict, bool]:
    """
    섹터별 전망 분석 데이터를 가져옵니다.
    섹터별 뉴스 → AI 분석 → 캐시.
    반환: (분석 결과, 캐시 사용 여부)
    """
    key = "sector_analysis"
    if force_refresh:
        try:
            data = _fetch_sector_analysis_real()
        except Exception:
            data = {"sectors": [], "overall": "분석 실패", "fetched_at": __import__("datetime").datetime.now().isoformat()}
        set_cached(key, data)
        return data, False

    def _fetch():
        try:
            return _fetch_sector_analysis_real()
        except Exception:
            return {"sectors": [], "overall": "분석 실패", "fetched_at": __import__("datetime").datetime.now().isoformat()}

    return get_or_fetch(key, _fetch)


# ── 버핏 TOP 10 추천 ──────────────────────────────────

def _fetch_buffett_top10_real() -> dict:
    """
    버핏 6대원칙 기준으로 전체 종목 풀을 평가하여 TOP 10 추천 생성.
    - 국내/해외 전체 종목의 재무데이터 수집
    - 버핏 6대원칙 평가 (evaluate_buffett_principles)
    - 필터링 (ROE 10%↑, 부채비율 150%↓, 종합 50점↑)
    - 상위 10개 선정 + 각 종목 추천 이유 생성
    """
    from datetime import datetime

    # 전체 종목 풀 수집 (국내 + 해외)
    all_stocks = []
    for market, sectors_map in [("domestic", DOMESTIC_SECTORS), ("overseas", OVERSEAS_SECTORS)]:
        for sector_name, watch in sectors_map.items():
            for symbol, kr_name in watch:
                all_stocks.append({
                    "symbol": symbol,
                    "name": kr_name,
                    "market": market,
                    "sector": sector_name,
                })

    # 각 종목 평가 (실제 데이터 수집 - 실패 시 is_real=False로 기록)
    stocks_with_eval = []
    failed_stocks = []
    for stock in all_stocks:
        try:
            info = market_data.get_stock_info(stock["symbol"], stock["market"])
            # 가격 데이터 검증: None이거나 0이면 실패로 간주
            if not info.get("current_price") or info.get("current_price", 0) <= 0:
                raise ValueError(f"가격 데이터 없음: {stock['symbol']}")

            financials = None
            try:
                financials = market_data.get_financials(stock["symbol"], stock["market"])
            except Exception:
                pass

            buffett_eval = evaluate_buffett_principles(info, financials)
            overall = get_overall_buffett_score(buffett_eval)

            stocks_with_eval.append({
                "symbol": stock["symbol"],
                "name": stock["name"],
                "market": stock["market"],
                "sector": stock["sector"],
                "stock_info": info,
                "buffett_eval": buffett_eval,
                "overall": overall,
                "is_real": True,
            })
        except Exception as e:
            failed_stocks.append({
                "symbol": stock["symbol"],
                "name": stock["name"],
                "market": stock["market"],
                "sector": stock["sector"],
                "error": str(e)[:100],
                "is_real": False,
            })
            continue

    # 버핏 기준 필터링 + 정렬 + 상위 10개 (실제 데이터만)
    top10 = rank_stocks_by_buffett(stocks_with_eval)

    # 각 종목에 추천 이유 + 순위 추가
    for rank, item in enumerate(top10, 1):
        item["rank"] = rank
        item["reason"] = generate_buffett_recommendation_reason(
            item["stock_info"], item["buffett_eval"], item["overall"], rank
        )
        info = item["stock_info"]
        item["display"] = {
            "price": info.get("current_price"),
            "change_pct": info.get("change_pct"),
            "pe_ratio": info.get("pe_ratio"),
            "roe": info.get("roe"),
            "debt_to_equity": info.get("debt_to_equity"),
            "market_cap": info.get("market_cap"),
        }

    summary = get_buffett_top10_summary(top10)

    return {
        "fetched_at": datetime.now().isoformat(),
        "top10": top10,
        "failed": failed_stocks,  # 데이터 수집 실패 종목 (X 표시용)
        "summary": summary,
        "total_evaluated": len(stocks_with_eval),
        "total_failed": len(failed_stocks),
        "is_mock": False,
        "criteria": {
            "min_roe_pct": 10.0,
            "max_debt_to_equity": 150.0,
            "min_overall_score": 50.0,
            "principles_count": 6,
        },
    }


def fetch_buffett_top10(force_refresh: bool = False) -> tuple[dict, bool]:
    """
    버핏 6대원칙 기반 TOP 10 추천 데이터를 가져옵니다.
    실패 시 목업 폴백.
    반환: (데이터, 캐시 사용 여부)
    """
    key = "buffett_top10"
    if force_refresh:
        try:
            data = _fetch_buffett_top10_real()
        except Exception:
            data = mock_data.get_buffett_top10()
            data["is_mock"] = True
        set_cached(key, data)
        return data, False

    def _fetch():
        try:
            return _fetch_buffett_top10_real()
        except Exception:
            data = mock_data.get_buffett_top10()
            data["is_mock"] = True
            return data

    return get_or_fetch(key, _fetch)
