"""
backtest_service.py - 버핏 전략 백테스팅 모듈

역할:
  - 과거 N년치 데이터를 yfinance로 수집
  - 버핏 6대원칙 필터(ROE 10%↑, 부채비율 150%↓) 적용 종목 선별
  - 분할 매수 전략(현재가 -5%/-12%/-20%) 시뮬레이션
  - 결과: 연도별 수익률, MDD, 승률, 버핏 전략 vs 단순 보유 비교
"""

from datetime import datetime, timedelta
from typing import Optional
import yfinance as yf
import pandas as pd

from services.market_data import to_yahoo_symbol

# 백테스팅 대상 종목 (국내 대표 10개)
BACKTEST_STOCKS = [
    ("005930", "삼성전자", "domestic"),
    ("000660", "SK하이닉스", "domestic"),
    ("012450", "한화에어로스페이스", "domestic"),
    ("035420", "네이버", "domestic"),
    ("105560", "KB금융", "domestic"),
    ("005380", "현대차", "domestic"),
    ("NVDA", "NVIDIA", "overseas"),
    ("MSFT", "Microsoft", "overseas"),
    ("AAPL", "Apple", "overseas"),
    ("TSM", "TSMC", "overseas"),
]


def run_buffett_backtest(years: int = 3, initial_capital: float = 10_000_000) -> dict:
    """
    버핏 전략 백테스팅 실행.
    각 종목별로: 과거 데이터에서 버핏 필터 통과 여부 확인 → 분할 매수 시뮬레이션
    """
    results = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * years)

    for symbol, name, market in BACKTEST_STOCKS:
        try:
            yahoo_sym = to_yahoo_symbol(symbol, market)
            ticker = yf.Ticker(yahoo_sym)
            hist = ticker.history(start=start_date, end=end_date)
            if hist.empty or len(hist) < 60:
                continue

            info = ticker.info
            roe = info.get("returnOnEquity")
            dte = info.get("debtToEquity")

            # 버핏 필터: ROE 10%↑, 부채비율 150%↓
            roe_val = (roe * 100) if roe and roe < 1 else (roe or 0)
            passes_filter = (roe_val >= 10) and (dte is None or float(dte) <= 150)

            # 가격 데이터
            closes = hist["Close"]
            first_price = float(closes.iloc[0])
            last_price = float(closes.iloc[-1])

            # 단순 보유 수익률
            hold_return = (last_price - first_price) / first_price * 100

            # 분할 매수 시뮬레이션 (버핏식: -5%, -12%, -20% 구간에서 30/30/40% 투자)
            entry1 = first_price * 0.95
            entry2 = first_price * 0.88
            entry3 = first_price * 0.80

            # 각 진입가 아래로 내려갔는지 확인 (분할 매수 실행 여부)
            invested = 0.0
            shares = 0.0
            capital = initial_capital / len(BACKTEST_STOCKS)  # 종목당 동일 자본

            # 1차 진입
            if closes.min() <= entry1:
                invest_amt = capital * 0.30
                shares += invest_amt / entry1
                invested += invest_amt
                # 2차 진입
                if closes.min() <= entry2:
                    invest_amt = capital * 0.30
                    shares += invest_amt / entry2
                    invested += invest_amt
                    # 3차 진입
                    if closes.min() <= entry3:
                        invest_amt = capital * 0.40
                        shares += invest_amt / entry3
                        invested += invest_amt
                else:
                    # 2차 미도달 시 잔여 70%는 1차에追加
                    pass

            if shares > 0:
                final_value = shares * last_price
                strategy_return = (final_value - invested) / invested * 100 if invested > 0 else 0
            else:
                # 진입 실패 시 현금 보유 (0% 수익)
                strategy_return = 0
                final_value = 0

            # MDD (최대 낙폭)
            cummax = closes.cummax()
            drawdown = (closes - cummax) / cummax * 100
            mdd = float(drawdown.min())

            results.append({
                "symbol": symbol,
                "name": name,
                "passes_buffett_filter": passes_filter,
                "roe_pct": round(roe_val, 1),
                "debt_to_equity": round(float(dte), 1) if dte else None,
                "period_return_pct": round(hold_return, 2),
                "strategy_return_pct": round(strategy_return, 2),
                "mdd_pct": round(mdd, 2),
                "entry1_triggered": bool(closes.min() <= entry1),
                "entry2_triggered": bool(closes.min() <= entry2),
                "entry3_triggered": bool(closes.min() <= entry3),
                "invested": bool(shares > 0),
            })
        except Exception:
            continue

    # 전략 전체 수익률 (버핏 필터 통과 종목만, 분할매수 적용)
    filtered = [r for r in results if r["passes_buffett_filter"]]
    if filtered:
        avg_strategy = sum(r["strategy_return_pct"] for r in filtered) / len(filtered)
        avg_hold = sum(r["period_return_pct"] for r in filtered) / len(filtered)
    else:
        avg_strategy = 0
        avg_hold = 0

    return {
        "period_years": years,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "stocks": results,
        "summary": {
            "total_stocks": len(results),
            "buffett_filter_passed": len(filtered),
            "avg_strategy_return": round(avg_strategy, 2),
            "avg_hold_return": round(avg_hold, 2),
            "strategy_vs_hold": round(avg_strategy - avg_hold, 2),
        },
        "evaluated_at": datetime.now().isoformat(),
    }
