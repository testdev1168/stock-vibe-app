"""
app.py - 메인 진입점 및 화면 레이아웃 (UX 개선 버전)

개선점:
  - 사이드바: 데이터 소스/상태, 마지막 업데이트, 유망 섹터 요약
  - 분석 탭: 세션 상태 유지 (rerun해도 결과 안 사라짐), 분석 히스토리
  - 추천 탭: 섹터 전망 연계 (유망 섹터 강조), 정렬 옵션
  - 브리핑 탭: 통합 새로고침, 로딩 상태 개선
  - 푸터: 데이터 출처 + 면책 문구
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from config import APP_TITLE, APP_ICON, WATCHLIST_DIR, is_api_key_configured
from services import data_service
from ui import components

# ── 페이지 설정 ──────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 세션 상태 초기화 ──────────────────────────────────
if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []  # 최근 분석 기록
if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = None     # 마지막 분석 결과 (유지용)

WATCHLIST_FILE = WATCHLIST_DIR / "watchlist.json"


def load_watchlist() -> list:
    if WATCHLIST_FILE.exists():
        try:
            with open(WATCHLIST_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_watchlist(watchlist: list) -> None:
    with open(WATCHLIST_FILE, "w", encoding="utf-8") as f:
        json.dump(watchlist, f, ensure_ascii=False, indent=2)


# ── 사이드바 ─────────────────────────────────────────
def render_sidebar() -> list:
    st.sidebar.markdown(f"# {APP_ICON} {APP_TITLE}")

    # 상태 표시
    if not is_api_key_configured():
        st.sidebar.error("⚠️ Mistral API 키 없음 — 목업 모드")
    else:
        st.sidebar.success("🤖 Mistral AI 연결됨")

    # 데이터 소스
    with st.sidebar.expander("📡 데이터 소스", expanded=False):
        st.caption("• 시세/재무: Yahoo Finance (yfinance)")
        st.caption("• 뉴스: Google News / Yahoo RSS")
        st.caption("• AI 분석: Mistral API")
        st.caption("• 캐시: 당일 데이터 재사용")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⭐ 관심 종목")

    watchlist = load_watchlist()

    # 추가 폼 (중복 체크)
    with st.sidebar.form("add_watchlist"):
        new_name = st.text_input("종목명", placeholder="예: 삼성전자")
        new_symbol = st.text_input("티커", placeholder="예: 005930 또는 AAPL")
        submitted = st.form_submit_button("+ 추가")
        if submitted and new_name and new_symbol:
            if any(w["symbol"].upper() == new_symbol.upper() for w in watchlist):
                st.sidebar.warning("이미 등록된 종목입니다.")
            else:
                watchlist.append({"name": new_name, "symbol": new_symbol.upper()})
                save_watchlist(watchlist)
                st.sidebar.rerun()

    # 목록 (카드 스타일)
    if watchlist:
        for i, w in enumerate(watchlist):
            col1, col2 = st.sidebar.columns([5, 1])
            with col1:
                st.markdown(f"**{w['name']}** <span style='color:#6c7086;font-size:11px;'>{w['symbol']}</span>", unsafe_allow_html=True)
            with col2:
                if st.button("✕", key=f"del_{i}", help="삭제"):
                    watchlist.pop(i)
                    save_watchlist(watchlist)
                    st.sidebar.rerun()
    else:
        st.sidebar.caption("관심 종목이 없습니다.")

    st.sidebar.markdown("---")
    st.sidebar.caption(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M')} 기준")
    return watchlist


# ── 탭 1: 시황 브리핑 ─────────────────────────────────
def render_briefing_tab():
    st.markdown('<div class="section-header">📰 시황 브리핑</div>', unsafe_allow_html=True)

    col_btn, col_info = st.columns([1, 4])
    with col_btn:
        refresh = st.button("🔄 전체 새로고침", key="refresh_all", use_container_width=True)
    with col_info:
        st.caption("지수 + 섹터 전망 + 뉴스 한 번에 갱신 (당일 캐시 사용)")

    # 지수 + 뉴스
    with st.spinner("시황 데이터 로딩 중..."):
        briefing, from_cache = data_service.fetch_market_briefing(force_refresh=refresh)
    cache_badge = "💾 캐시" if from_cache else "🆕 실시간"
    st.caption(f"데이터: {cache_badge}")

    components.render_top_summary_bar(briefing)
    st.divider()

    # 섹터 전망
    with st.spinner("섹터별 뉴스 25건씩 수집 + AI 분석 중... (약 10-20초)"):
        sector_analysis, sector_cached = data_service.fetch_sector_analysis(force_refresh=refresh)
    st.caption(f"섹터 분석: {'💾 캐시' if sector_cached else '🆕 실시간'}")

    components.render_sector_outlook(sector_analysis)
    st.divider()

    components.render_news_briefing(briefing)


# ── 탭 2: 종목 진입 판단 ─────────────────────────────
def render_analysis_tab(watchlist: list):
    st.markdown('<div class="section-header">🎯 종목 진입 판단</div>', unsafe_allow_html=True)

    # 입력 영역
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        symbol_input = st.text_input("티커/심볼", placeholder="005930 또는 AAPL", key="symbol_input")
    with col2:
        name_input = st.text_input("종목명 (선택)", placeholder="자동 또는 직접 입력", key="name_input")
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_clicked = st.button("🔍 분석", type="primary", use_container_width=True)

    # 관심 종목 퀵 선택 (버튼 나열)
    if watchlist:
        st.caption("관심 종목에서 선택:")
        quick_cols = st.columns(min(len(watchlist), 6))
        for i, w in enumerate(watchlist[:6]):
            with quick_cols[i]:
                if st.button(f"{w['name'][:6]}", key=f"quick_{w['symbol']}", use_container_width=True):
                    st.session_state.symbol_input = w["symbol"]
                    st.session_state.name_input = w["name"]
                    st.rerun()

    # 분석 실행
    if analyze_clicked:
        if not symbol_input:
            st.error("티커를 입력해주세요.")
            return
        name = name_input or symbol_input
        with st.spinner(f"{name} ({symbol_input}) 분석 중... 시세+재무제표+뉴스+AI"):
            analysis, from_cache = data_service.fetch_stock_analysis(symbol_input, name, force_refresh=True)
        st.session_state.last_analysis = analysis
        # 히스토리에 추가 (중복 제거)
        st.session_state.analysis_history = [
            h for h in st.session_state.analysis_history
            if h.get("symbol") != symbol_input
        ]
        st.session_state.analysis_history.insert(0, {
            "symbol": symbol_input, "name": name,
            "signal": analysis.get("signal", ""),
            "time": datetime.now().strftime("%H:%M"),
        })
        st.session_state.analysis_history = st.session_state.analysis_history[:10]

    # 결과 표시 (세션 상태 유지 → rerun해도 안 사라짐)
    if st.session_state.last_analysis:
        analysis = st.session_state.last_analysis
        st.caption(f"💾 캐시된 분석" if from_cache else "🆕 실시간 분석")
        components.render_entry_panel(analysis)

    # 분석 히스토리
    if st.session_state.analysis_history:
        st.divider()
        st.markdown("**📋 최근 분석 기록**")
        hist_cols = st.columns(min(len(st.session_state.analysis_history), 5))
        for i, h in enumerate(st.session_state.analysis_history[:5]):
            with hist_cols[i]:
                if st.button(f"{h['name'][:8]}\n{h['signal'][:6]} · {h['time']}", key=f"hist_{i}"):
                    st.session_state.symbol_input = h["symbol"]
                    st.session_state.name_input = h["name"]
                    st.rerun()


# ── 탭 3: 종목 추천 ───────────────────────────────────
def render_recommendation_tab():
    st.markdown('<div class="section-header">🏆 섹터별 종목 추천</div>', unsafe_allow_html=True)

    market_tab = st.tabs(["🇰🇷 국내", "🌍 해외"])

    for idx, market in enumerate(["domestic", "overseas"]):
        with market_tab[idx]:
            col_btn, col_sort, col_info = st.columns([1, 1, 3])
            with col_btn:
                refresh = st.button("🔄 새로고침", key=f"refresh_{market}", use_container_width=True)
            with col_sort:
                sort_by = st.selectbox("정렬", ["순위", "등락률", "PER 낮은순", "ROE 높은순"], key=f"sort_{market}")
            with col_info:
                st.caption("섹터 전망과 연계된 추천")

            with st.spinner("실시간 재무데이터 수집 중..."):
                rec, from_cache = data_service.fetch_recommendations(market, force_refresh=refresh)

            # 섹터 전망과 연계
            try:
                sector_analysis, _ = data_service.fetch_sector_analysis()
                hot_sector = sector_analysis.get("hot_sector", "")
            except Exception:
                sector_analysis = None
                hot_sector = ""

            # 정렬 적용
            if "sectors" in rec:
                for sec in rec["sectors"]:
                    stocks = sec.get("stocks", [])
                    if sort_by == "등락률":
                        stocks.sort(key=lambda s: (s.get("change_pct") or -999), reverse=True)
                    elif sort_by == "PER 낮은순":
                        def _per_key(s):
                            p = s.get("per")
                            try:
                                return float(p)
                            except (ValueError, TypeError):
                                return 9999
                        stocks.sort(key=_per_key)
                    elif sort_by == "ROE 높은순":
                        def _roe_key(s):
                            r = s.get("roe")
                            if isinstance(r, str) and r.endswith("%"):
                                try:
                                    return float(r.rstrip("%"))
                                except ValueError:
                                    return -999
                            return -999
                        stocks.sort(key=_roe_key, reverse=True)

            if hot_sector:
                st.info(f"🔥 섹터 전망 유망: **{hot_sector}** — 해당 섹터가 상단에 강조됩니다")

            st.caption(f"데이터: {'💾 캐시' if from_cache else '🆕 실시간'}")
            components.render_recommendation_list(rec, sector_outlook=sector_analysis)


# ── 푸터 ─────────────────────────────────────────────
def render_footer():
    st.divider()
    st.caption(
        "📡 데이터 출처: Yahoo Finance (yfinance) · Google News RSS · Yahoo Finance RSS · Mistral AI | "
        "⚠️ 본 앱은 투자 참고용이며, 투자 권유가 아닙니다. 모든 투자 결정과 책임은 본인에게 있습니다."
    )


# ── 메인 ─────────────────────────────────────────────
def main():
    components.inject_custom_css()
    watchlist = render_sidebar()

    tab1, tab2, tab3 = st.tabs(["📰 시황 브리핑", "🎯 종목 진입 판단", "🏆 종목 추천"])

    with tab1:
        render_briefing_tab()
    with tab2:
        render_analysis_tab(watchlist)
    with tab3:
        render_recommendation_tab()

    render_footer()


if __name__ == "__main__":
    main()
