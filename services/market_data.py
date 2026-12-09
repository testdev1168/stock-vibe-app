"""
market_data.py - yfinance 기반 실제 시세/재무/지수 데이터 수집 모듈 (2단계)

역할:
  - Yahoo Finance(yfinance)를 통해 실제 시세, 재무지표, 지수 데이터 수집
  - 한국 종목: 티커 뒤에 .KS (코스피) 또는 .KQ (코스닥) 자동 판별
  - 미국 종목: 티커 그대로 사용
  - 실패 시 예외를 발생시키고, 호출자가 목업 데이터로 폴백

주요 함수:
  - to_yahoo_symbol(): 한국 티커 → 야후 심볼 변환 (005930 → 005930.KS)
  - get_stock_info(): 종목 기본 정보 (현재가, 시총, PER, ROE 등)
  - get_price_history(): 최근 N일 시세
  - get_financials(): 분기/연간 재무제표
  - get_index_data(): 주요 지수 (코스피, 나스닥 등)
  - get_market_summary(): 해외 지수 +国内 지수 요약
"""

import yfinance as yf
import pandas as pd
from datetime import datetime
from typing import Optional


# ── 티커 변환 ────────────────────────────────────────

# 주요 한국 종목 티커 → 거래소 매핑 (코스피 기본, 코스닥만 .KQ)
# 네이버(035420), 카카오(035720)는 코스피 상장 종목
KOSDAQ_TICKERS = {"086520", "247540", "091990"}  # 에코프로, 에코프로비엠, 셀트리온헬스케어 등 코스닥


def to_yahoo_symbol(symbol: str, market: str = "domestic") -> str:
    """
    종목 티커를 Yahoo Finance 심볼로 변환.
    - 한국: 숫자 6자리면 .KS (또는 코스닥 목록이면 .KQ)
    - 해외: 그대로 반환
    """
    symbol = symbol.strip().upper()
    if market == "overseas":
        return symbol
    # 한국 종목: 6자리 숫자
    if symbol.isdigit() and len(symbol) == 6:
        suffix = ".KQ" if symbol in KOSDAQ_TICKERS else ".KS"
        return f"{symbol}{suffix}"
    # 이미 .KS/.KQ 포함 시 그대로
    if symbol.endswith(".KS") or symbol.endswith(".KQ"):
        return symbol
    return symbol


# ── 종목 기본 정보 ───────────────────────────────────

def get_stock_info(symbol: str, market: str = "domestic") -> dict:
    """
    종목의 현재가, 시가총액, PER, ROE, 부채비율 등 기본 재무지표를 가져옵니다.
    """
    yahoo_symbol = to_yahoo_symbol(symbol, market)
    ticker = yf.Ticker(yahoo_symbol)
    info = ticker.info

    # 시세 히스토리에서 현재가 보정 (info에 없을 수 있음)
    current_price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
    hist = ticker.history(period="5d")
    if current_price is None or current_price == 0:
        if not hist.empty:
            current_price = float(hist["Close"].iloc[-1])
    # 전일 종가도 히스토리에서 보정
    prev_close = info.get("previousClose")
    if prev_close is None and not hist.empty and len(hist) > 1:
        prev_close = float(hist["Close"].iloc[-2])
    elif prev_close is None and not hist.empty:
        prev_close = float(hist["Close"].iloc[-1])

    # 전일 종가 대비 등락률
    prev_close = info.get("previousClose")
    change_pct = None
    if current_price and prev_close:
        change_pct = round((current_price - prev_close) / prev_close * 100, 2)

    return {
        "symbol": symbol,
        "yahoo_symbol": yahoo_symbol,
        "name": info.get("longName") or info.get("shortName") or symbol,
        "current_price": current_price,
        "prev_close": prev_close,
        "change_pct": change_pct,
        "market_cap": info.get("marketCap"),
        "pe_ratio": info.get("trailingPE") or info.get("forwardPE"),
        "pb_ratio": info.get("priceToBook"),
        "roe": info.get("returnOnEquity"),
        "debt_to_equity": info.get("debtToEquity"),
        "dividend_yield": info.get("dividendYield"),
        "sector": info.get("sector", ""),
        "industry": info.get("industry", ""),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        "fetched_at": datetime.now().isoformat(),
    }


# ── 시세 히스토리 ─────────────────────────────────────

def get_price_history(symbol: str, period: str = "3mo", market: str = "domestic") -> dict:
    """
    최근 기간의 시세データ (시가/고가/저가/종가/거래량)
    """
    yahoo_symbol = to_yahoo_symbol(symbol, market)
    ticker = yf.Ticker(yahoo_symbol)
    hist = ticker.history(period=period)

    if hist.empty:
        raise ValueError(f"시세 데이터 없음: {yahoo_symbol}")

    # 이동평균선 계산
    hist["MA20"] = hist["Close"].rolling(window=20).mean()
    hist["MA60"] = hist["Close"].rolling(window=60).mean()
    hist["MA200"] = hist["Close"].rolling(window=200).mean()

    latest = hist.iloc[-1]
    return {
        "symbol": symbol,
        "period": period,
        "latest_close": float(latest["Close"]),
        "latest_ma20": float(latest["MA20"]) if pd.notna(latest["MA20"]) else None,
        "latest_ma60": float(latest["MA60"]) if pd.notna(latest["MA60"]) else None,
        "latest_ma200": float(latest["MA200"]) if pd.notna(latest["MA200"]) else None,
        "data_points": len(hist),
        "history": hist.reset_index().to_dict(orient="records"),
        "fetched_at": datetime.now().isoformat(),
    }


# ── 재무제표 ─────────────────────────────────────────

def get_financials(symbol: str, market: str = "domestic") -> dict:
    """
    분기/연간 재무제표 데이터 (매출, 영업이익, 순이익 등)
    """
    yahoo_symbol = to_yahoo_symbol(symbol, market)
    ticker = yf.Ticker(yahoo_symbol)

    result = {"symbol": symbol, "fetched_at": datetime.now().isoformat()}

    # 분기 손익계산서 (지표별 dict 형태: {지표명: {날짜: 값}})
    try:
        q_fin = ticker.quarterly_financials
        if q_fin is not None and not q_fin.empty:
            result["quarterly"] = q_fin.to_dict(orient="index")
    except Exception:
        pass

    # 연간 손익계산서
    try:
        a_fin = ticker.financials
        if a_fin is not None and not a_fin.empty:
            result["annual"] = a_fin.to_dict(orient="index")
    except Exception:
        pass

    # 분기 재무상태표
    try:
        q_bs = ticker.quarterly_balance_sheet
        if q_bs is not None and not q_bs.empty:
            result["quarterly_balance"] = q_bs.to_dict(orient="index")
    except Exception:
        pass

    # 현금흐름표
    try:
        q_cf = ticker.quarterly_cashflow
        if q_cf is not None and not q_cf.empty:
            result["quarterly_cashflow"] = q_cf.to_dict(orient="index")
    except Exception:
        pass

    return result


# ── 지수 데이터 ──────────────────────────────────────

INDEX_SYMBOLS = {
    "kospi": "^KS11",
    "kosdaq": "^KQ11",
    "nasdaq": "^IXIC",
    "sp500": "^GSPC",
    "dow": "^DJI",
    "nikkei": "^N225",
    "hangseng": "^HSI",
    "shanghai": "000001.SS",
}

INDEX_NAMES = {
    "kospi": "코스피",
    "kosdaq": "코스닥",
    "nasdaq": "나스닥",
    "sp500": "S&P 500",
    "dow": "다우존스",
    "nikkei": "닛케이225",
    "hangseng": "항셍",
    "shanghai": "상하이종합",
}


def get_index_data(period: str = "5d") -> list:
    """
    주요 지수의 최근 시세와 등락률을 가져옵니다.
    """
    results = []
    for key, symbol in INDEX_SYMBOLS.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            if hist.empty:
                continue
            latest = hist.iloc[-1]
            prev = hist.iloc[-2] if len(hist) > 1 else latest
            change_pct = round((latest["Close"] - prev["Close"]) / prev["Close"] * 100, 2)
            results.append({
                "key": key,
                "name": INDEX_NAMES[key],
                "close": round(float(latest["Close"]), 2),
                "change_pct": change_pct,
            })
        except Exception:
            continue
    return results


def get_market_summary() -> dict:
    """
    시황 요약: 해외 주요 지수 + 국내 지수動向
    """
    indices = get_index_data()
    overseas = [i for i in indices if i["key"] in ("nasdaq", "sp500", "dow", "nikkei")]
    domestic = [i for i in indices if i["key"] in ("kospi", "kosdaq")]

    return {
        "fetched_at": datetime.now().isoformat(),
        "overseas": [
            {
                "market": o["name"],
                "change": f"{'+' if o['change_pct'] >= 0 else ''}{o['change_pct']}%",
                "close": o["close"],
                "headline": f"{o['name']} {o['close']} ({'+' if o['change_pct'] >= 0 else ''}{o['change_pct']}%)",
                "summary": "",
            }
            for o in overseas
        ],
        "domestic_indices": domestic,
    }


# ── 재무 추이 (연간) ──────────────────────────────────

def get_financial_trends(symbol: str, market: str = "domestic") -> dict:
    """
    연간 재무제표에서 핵심 지표의 연도별 추이를 추출.
    반환: {"years": [...], "revenue": [...], "operating_income": [...], "net_income": [...], "roe": [...], "debt_ratio": [...]}
    """
    yahoo_symbol = to_yahoo_symbol(symbol, market)
    ticker = yf.Ticker(yahoo_symbol)

    result = {"years": [], "revenue": [], "operating_income": [], "net_income": [], "roe": [], "debt_ratio": [], "eps": []}

    try:
        fin = ticker.financials  # 연간 손익계산서
        bs = ticker.balance_sheet  # 연간 재무상태표
        cf = ticker.cashflow  # 연간 현금흐름

        if fin is None or fin.empty:
            return result

        years = [str(c.year) for c in fin.columns]
        result["years"] = years

        def _get_row(df, keywords):
            for kw in keywords:
                for idx in df.index:
                    if kw.lower() in str(idx).lower():
                        return df.loc[idx].tolist()
            return [None] * len(df.columns)

        # 매출
        rev = _get_row(fin, ["Total Revenue", "Operating Revenue"])
        result["revenue"] = [round(v / 1e8, 1) if v else None for v in rev]  # 억원 단위

        # 영업이익
        op = _get_row(fin, ["Operating Income", "EBIT"])
        result["operating_income"] = [round(v / 1e8, 1) if v else None for v in op]

        # 순이익
        ni = _get_row(fin, ["Net Income", "Net Income Common"])
        result["net_income"] = [round(v / 1e8, 1) if v else None for v in ni]

        # ROE = 순이익 / 자본
        if bs is not None and not bs.empty:
            equity = _get_row(bs, ["Stockholders Equity", "Total Equity"])
            roe_vals = []
            for n, e in zip(ni, equity):
                if n and e and e != 0:
                    roe_vals.append(round(n / e * 100, 1))
                else:
                    roe_vals.append(None)
            result["roe"] = roe_vals

            # 부채비율 = 부채 / 자본 * 100
            debt = _get_row(bs, ["Total Debt", "Long Term Debt"])
            dr_vals = []
            for d, e in zip(debt, equity):
                if d and e and e != 0:
                    dr_vals.append(round(d / e * 100, 1))
                else:
                    dr_vals.append(None)
            result["debt_ratio"] = dr_vals

        # EPS
        eps = _get_row(fin, ["Diluted EPS", "Basic EPS"])
        result["eps"] = [round(v, 0) if v else None for v in eps]

    except Exception:
        pass

    return result
