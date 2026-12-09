"""
portfolio_service.py - 내 포트폴리오 관리 + 버핏 원칙 평가 모듈

역할:
  - 보유 종목 저장/수정/삭제 (data/portfolio/portfolio.json)
  - 각 보유 종목의 버핏 6대원칙 평가
  - 포트폴리오 전체 버핏 점수 + 리밸런싱 제안
  - 분할 진입가 대비 현재가 알림 (1차/2차/3차/손절 도달 여부)
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from config import DATA_DIR
from services.buffett_principles import (
    evaluate_buffett_principles,
    get_overall_buffett_score,
    calculate_buffett_entry_prices,
)

PORTFOLIO_DIR = DATA_DIR / "portfolio"
PORTFOLIO_DIR.mkdir(parents=True, exist_ok=True)
PORTFOLIO_FILE = PORTFOLIO_DIR / "portfolio.json"


def load_portfolio() -> list:
    """저장된 포트폴리오 종목 리스트 반환"""
    if PORTFOLIO_FILE.exists():
        try:
            with open(PORTFOLIO_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_portfolio(portfolio: list) -> None:
    """포트폴리오 저장"""
    with open(PORTFOLIO_FILE, "w", encoding="utf-8") as f:
        json.dump(portfolio, f, ensure_ascii=False, indent=2)


def add_holding(symbol: str, name: str, quantity: float, avg_price: float, market: str = "domestic") -> dict:
    """보유 종목 추가. 동일 종목 있으면 수량/평단 합산."""
    portfolio = load_portfolio()
    for h in portfolio:
        if h["symbol"].upper() == symbol.upper():
            total_qty = h["quantity"] + quantity
            h["avg_price"] = (h["avg_price"] * h["quantity"] + avg_price * quantity) / total_qty
            h["quantity"] = total_qty
            h["updated_at"] = datetime.now().isoformat()
            save_portfolio(portfolio)
            return h
    holding = {
        "symbol": symbol.upper(),
        "name": name,
        "market": market,
        "quantity": quantity,
        "avg_price": avg_price,
        "added_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    portfolio.append(holding)
    save_portfolio(portfolio)
    return holding


def remove_holding(symbol: str) -> bool:
    """보유 종목 삭제"""
    portfolio = load_portfolio()
    new_portfolio = [h for h in portfolio if h["symbol"].upper() != symbol.upper()]
    if len(new_portfolio) < len(portfolio):
        save_portfolio(new_portfolio)
        return True
    return False


def update_holding(symbol: str, quantity: float = None, avg_price: float = None) -> bool:
    """보유 종목 수량/평단 수정"""
    portfolio = load_portfolio()
    for h in portfolio:
        if h["symbol"].upper() == symbol.upper():
            if quantity is not None:
                h["quantity"] = quantity
            if avg_price is not None:
                h["avg_price"] = avg_price
            h["updated_at"] = datetime.now().isoformat()
            save_portfolio(portfolio)
            return True
    return False


def evaluate_portfolio(portfolio: list, market_data_func=None) -> dict:
    """
    포트폴리오 전체를 버핏 6대원칙으로 평가.
    market_data_func: 종목 정보 조회 함수 (테스트용 주입 가능)
    """
    if market_data_func is None:
        from services import market_data
        market_data_func = market_data.get_stock_info

    holdings_eval = []
    total_value = 0
    total_eval_score = 0

    for h in portfolio:
        try:
            info = market_data_func(h["symbol"], h.get("market", "domestic"))
            current_price = info.get("current_price") or 0
            value = current_price * h["quantity"]
            total_value += value

            # 버핏 6대원칙 평가
            fin = None
            try:
                from services import market_data as md
                fin = md.get_financials(h["symbol"], h.get("market", "domestic"))
            except Exception:
                pass

            buffett_eval = evaluate_buffett_principles(info, fin)
            overall = get_overall_buffett_score(buffett_eval)
            entry_prices = calculate_buffett_entry_prices(info, current_price)

            # 손익률
            pnl_pct = ((current_price - h["avg_price"]) / h["avg_price"] * 100) if h["avg_price"] else 0

            # 진입가 대비 현재가 알림
            alerts = check_entry_alerts(current_price, entry_prices)

            holdings_eval.append({
                "symbol": h["symbol"],
                "name": h["name"],
                "market": h.get("market", "domestic"),
                "quantity": h["quantity"],
                "avg_price": h["avg_price"],
                "current_price": current_price,
                "value": value,
                "pnl_pct": round(pnl_pct, 2),
                "weight": 0,  # 아래에서計算
                "buffett_overall": overall,
                "buffett_eval": buffett_eval,
                "entry_prices": entry_prices,
                "alerts": alerts,
            })
            total_eval_score += overall["overall_score"] * value
        except Exception as e:
            holdings_eval.append({
                "symbol": h["symbol"],
                "name": h["name"],
                "error": str(e)[:80],
                "quantity": h["quantity"],
                "avg_price": h["avg_price"],
                "current_price": None,
                "value": 0,
                "alerts": [],
            })

    # 비중 계산
    for h in holdings_eval:
        if total_value > 0 and "value" in h:
            h["weight"] = round(h["value"] / total_value * 100, 1)

    # 포트폴리오 전체 버핏 점수 (가중평균)
    portfolio_score = round(total_eval_score / total_value, 1) if total_value > 0 else 0

    # 리밸런싱 제안
    rebalance = generate_rebalance_advice(holdings_eval, portfolio_score)

    return {
        "holdings": holdings_eval,
        "total_value": round(total_value, 0),
        "portfolio_buffett_score": portfolio_score,
        "portfolio_grade": "A" if portfolio_score >= 80 else "B" if portfolio_score >= 65 else "C" if portfolio_score >= 50 else "D" if portfolio_score >= 35 else "F",
        "rebalance": rebalance,
        "alerts_count": sum(len(h.get("alerts", [])) for h in holdings_eval),
        "evaluated_at": datetime.now().isoformat(),
    }


def check_entry_alerts(current_price: float, entry_prices: dict) -> list:
    """현재가가 분할 진입가/손절가에 도달했는지 알림 생성"""
    alerts = []
    if not entry_prices or "error" in entry_prices:
        return alerts

    entries = entry_prices.get("entries", [])
    for e in entries:
        if current_price <= e["price"]:
            alerts.append({
                "type": "entry_reached",
                "stage": e["stage"],
                "price": e["price"],
                "message": f"🎯 {e['stage']} 진입가 {e['price']:,.0f}원 도달! (현재 {current_price:,.0f}원)",
            })

    stop_loss = entry_prices.get("stop_loss")
    if stop_loss and current_price <= stop_loss:
        alerts.append({
            "type": "stop_loss",
            "price": stop_loss,
            "message": f"🛑 손절가 {stop_loss:,.0f}원 하회! (현재 {current_price:,.0f}원) - 손절 검토 필요",
        })

    return alerts


def generate_rebalance_advice(holdings: list, portfolio_score: float) -> list:
    """버핏 관점 리밸런싱 제안 생성"""
    advice = []
    if portfolio_score >= 75:
        advice.append("✅ 포트폴리오가 버핏 6대원칙 기준優秀합니다 (A/B등급). 장기 보유 유지 권장.")
    elif portfolio_score >= 50:
        advice.append("⚠️ 보통 수준입니다.質が 낮은 종목(해자/재무건전성 부실)을 정리하고優良 종목 비중을 늘리세요.")
    else:
        advice.append("🚨 버핏 기준 미달. 부채비율 높거나 ROE 낮은 종목부터 점진적으로 정리하세요.")

    # 저점수 종목指摘
    low_score = [h for h in holdings if "buffett_overall" in h and h["buffett_overall"]["overall_score"] < 50]
    for h in low_score[:3]:
        advice.append(f"📉 {h['name']}: 버핏 점수 {h['buffett_overall']['overall_score']}점 (D/F등급) - 해자 또는 재무건전성 부실")

    # 고비중 종목 경고 (단일 종목 40% 이상)
    for h in holdings:
        if h.get("weight", 0) > 40:
            advice.append(f"⚖️ {h['name']} 비중 {h['weight']}% - 단일 종목 집중 리스크. 분산 권장 (버핏도 분산투자原则)")

    return advice
