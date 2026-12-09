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
# 모바일 최적화: viewport 메타 태그
st.markdown("<meta name='viewport' content='width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no'>", unsafe_allow_html=True)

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

    # 버핏 투자원칙 요약 (주주서한 기반 6대 원칙)
    with st.sidebar.expander("🏛️ 버핏 6대 투자원칙 (주주서한)", expanded=True):
        from services.buffett_principles import BUFFETT_PRINCIPLES
        for key, p in BUFFETT_PRINCIPLES.items():
            st.caption(f"{p['icon']} **{p['name']}**")
            st.caption(p["summary"][:70] + ("..." if len(p["summary"]) > 70 else ""))
        st.caption("📖 원문: docs/berkshire_key_principles.md")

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
        refresh = st.button("🔄 전체 새로고침", key="refresh_all", width="stretch")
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

    # AI 주간 리포트 (버핏 관점)
    with st.expander("📝 AI 주간 리포트 (버핏 관점)", expanded=False):
        from services import mistral_service
        with st.spinner("버핏 관점 주간 리포트 생성 중..."):
            report = mistral_service.generate_weekly_buffett_report(briefing, sector_analysis)
        st.markdown(report)


# ── 탭 2: 종목 진입 판단 ─────────────────────────────
def render_analysis_tab(watchlist: list):
    st.markdown('<div class="section-header">🎯 종목 진입 판단</div>', unsafe_allow_html=True)

    # 캐시 여부 기본값 초기화 (세션 상태 유지 시 미정의 오류 방지)
    if "last_analysis_from_cache" not in st.session_state:
        st.session_state.last_analysis_from_cache = False

    # 입력 영역
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        symbol_input = st.text_input("티커/심볼", placeholder="005930 또는 AAPL", key="symbol_input")
    with col2:
        name_input = st.text_input("종목명 (선택)", placeholder="자동 또는 직접 입력", key="name_input")
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_clicked = st.button("🔍 분석", type="primary", width="stretch")

    # 관심 종목 퀵 선택 (버튼 나열)
    if watchlist:
        st.caption("관심 종목에서 선택:")
        quick_cols = st.columns(min(len(watchlist), 6))
        for i, w in enumerate(watchlist[:6]):
            with quick_cols[i]:
                if st.button(f"{w['name'][:6]}", key=f"quick_{w['symbol']}", width="stretch"):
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
            # 분석 버튼 클릭 시에만 새로 분석, 캐시 우선 사용
            analysis, from_cache = data_service.fetch_stock_analysis(symbol_input, name, force_refresh=False)
        st.session_state.last_analysis = analysis
        st.session_state.last_analysis_from_cache = from_cache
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
        from_cache = st.session_state.last_analysis_from_cache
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
                refresh = st.button("🔄 새로고침", key=f"refresh_{market}", width="stretch")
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


# ── 탭 4: 버핏 추천 TOP 10 ───────────────────────────

def render_buffett_tab():
    st.markdown('<div class="section-header">🏆 버핏 추천 TOP 10</div>', unsafe_allow_html=True)

    col_btn, col_btn2, col_info = st.columns([1, 1, 3])
    with col_btn:
        refresh = st.button("🔄 새로고침", key="refresh_buffett", width="stretch")
    with col_btn2:
        force_real = st.button("⚡ 실제데이터 강제수집", key="force_real_buffett", width="stretch",
                               help="캐시 무시하고 yfinance에서 실제 데이터만 다시 가져옵니다")
    with col_info:
        st.caption("버핏 6대원칙(주주서한 기반)으로 평가한 TOP 10 종목 — 선정 이유 포함")

    with st.spinner("전체 종목 버핏 원칙 평가 중... (약 30-60초)"):
        # 강제 실제 데이터 수집: 캐시 무시 + 목업 폴백 비활성화
        if force_real:
            from services.data_service import _fetch_buffett_top10_real
            from services.cache_service import set_cached
            try:
                data = _fetch_buffett_top10_real()
                data["is_mock"] = False
                set_cached("buffett_top10", data)
                from_cache = False
            except Exception as e:
                st.error(f"실제 데이터 수집 실패: {e}")
                data, from_cache = data_service.fetch_buffett_top10(force_refresh=False)
        else:
            data, from_cache = data_service.fetch_buffett_top10(force_refresh=refresh)

    is_mock = data.get("is_mock", False)
    source_badge = "🧪 목업 데이터" if is_mock else "📡 실제 데이터"
    failed_count = data.get("total_failed", 0)
    st.caption(f"데이터: {source_badge} · {'💾 캐시' if from_cache else '🆕 실시간'} · 평가 {data.get('total_evaluated', 0)}개 · 실패 {failed_count}개")
    if is_mock:
        st.warning("⚠️ 실제 데이터 수집 실패 - 목업 데이터로 표시됩니다. '⚡ 실제데이터 강제수집' 버튼을 눌러보세요.")
    components.render_buffett_top10(data)


# ── 탭 5: 내 포트폴리오 ─────────────────────────────

def render_portfolio_tab():
    from services import portfolio_service
    st.markdown('<div class="section-header">📊 내 포트폴리오 (버핏 관점)</div>', unsafe_allow_html=True)

    # 종목 추가 폼
    with st.expander("➕ 보유 종목 추가", expanded=False):
        c1, c2, c3, c4, c5 = st.columns([2, 2, 1, 1, 1])
        with c1:
            sym = st.text_input("티커", placeholder="005930", key="pf_sym")
        with c2:
            nm = st.text_input("종목명", placeholder="삼성전자", key="pf_nm")
        with c3:
            qty = st.number_input("수량", min_value=1, value=10, key="pf_qty")
        with c4:
            avg = st.number_input("평단가", min_value=0, value=70000, key="pf_avg")
        with c5:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("추가", key="pf_add", type="primary"):
                if sym and nm:
                    portfolio_service.add_holding(sym, nm, qty, avg)
                    st.success(f"{nm} 추가됨")
                    st.rerun()
                else:
                    st.error("티커와 종목명을 입력하세요")

    col_btn, col_info = st.columns([1, 4])
    with col_btn:
        refresh = st.button("🔄 새로고침", key="refresh_pf", width="stretch")
    with col_info:
        st.caption("보유 종목을 버핏 6대원칙으로 평가 + 분할 진입가/손절가 알림")

    portfolio = portfolio_service.load_portfolio()
    if not portfolio:
        st.info("보유 종목이 없습니다. 위에서 종목을 추가해보세요.")
        return

    # 삭제 버튼들
    for h in portfolio:
        c1, c2 = st.columns([6, 1])
        with c1:
            st.caption(f"{h['name']} ({h['symbol']}) - {h['quantity']:,.0f}주 @ {h['avg_price']:,.0f}원")
        with c2:
            if st.button("🗑", key=f"pf_del_{h['symbol']}"):
                portfolio_service.remove_holding(h["symbol"])
                st.rerun()

    with st.spinner("포트폴리오 버핏 평가 중..."):
        pf_data = portfolio_service.evaluate_portfolio(portfolio)
    components.render_portfolio_panel(pf_data)


# ── 탭 6: 백테스팅 ──────────────────────────────────

def render_backtest_tab():
    from services import backtest_service
    st.markdown('<div class="section-header">⏪ 버핏 전략 백테스팅</div>', unsafe_allow_html=True)
    st.caption("과거 데이터를 기반으로 버핏 6대원칙 필터 + 분할매수 전략의 수익률을 검증합니다")

    col1, col2 = st.columns(2)
    with col1:
        years = st.slider("백테스트 기간 (년)", 1, 5, 3)
    with col2:
        run = st.button("▶ 백테스트 실행", type="primary")

    if run:
        with st.spinner(f"과거 {years}년치 데이터 백테스팅 중... (약 30-60초)"):
            result = backtest_service.run_buffett_backtest(years=years)
        s = result["summary"]
        st.markdown(f"### 📊 결과 요약 ({result['start_date']} ~ {result['end_date']})")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("분석 종목", f"{s['total_stocks']}개")
        with c2:
            st.metric("버핏 필터 통과", f"{s['buffett_filter_passed']}개")
        with c3:
            st.metric("전략 평균 수익률", f"{s['avg_strategy_return']:+.1f}%")
        with c4:
            st.metric("단순보유 수익률", f"{s['avg_hold_return']:+.1f}%")
        st.info(f"💡 버핏 분할매수 전략이 단순보유 대비 **{s['strategy_vs_hold']:+.1f}%p** {'우수' if s['strategy_vs_hold'] > 0 else '열위'}합니다")
        # 종목별 상세
        import pandas as pd
        df = pd.DataFrame([{
            "종목": r["name"], "필터통과": "✅" if r["passes_buffett_filter"] else "❌",
            "ROE(%)": r["roe_pct"], "부채비율": r["debt_to_equity"],
            "기간수익률(%)": r["period_return_pct"], "전략수익률(%)": r["strategy_return_pct"],
            "MDD(%)": r["mdd_pct"],
        } for r in result["stocks"]])
        st.dataframe(df, width="stretch", hide_index=True)


# ── 탭 7: 버핏에게 물어보기 (챗봇) ─────────────────

def render_chat_tab():
    from services import mistral_service
    st.markdown('<div class="section-header">💬 버핏에게 물어보기</div>', unsafe_allow_html=True)
    st.caption("워렌 버핏의 투자 철학을 바탕으로 자연어로 질문하세요. 예: '삼성전자 지금 사도 돼?'")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("버핏에게 질문하세요..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("버핏이 생각 중..."):
                try:
                    from services.buffett_principles import get_buffett_prompt_section, BUFFETT_AI_SYSTEM_CONTEXT
                    from services.rag_service import get_rag_context
                    rag_context = get_rag_context(prompt)
                    rag_section = ("\n\n" + rag_context) if rag_context else ""
                    full_prompt = get_buffett_prompt_section() + rag_section + chr(10) + chr(10) + "사용자 질문: " + prompt + chr(10) + chr(10) + "위 버핏 6대원칙과 주주서한 원문抜粋을 바탕으로 답변하세요. 한국어로만 답하세요."
                    answer = mistral_service._sanitize_korean_text(mistral_service._call_mistral(full_prompt, system=BUFFETT_AI_SYSTEM_CONTEXT)).strip()
                except Exception as e:
                    from services.buffett_principles import BUFFETT_PRINCIPLES
                    nl = chr(10)
                    principles_text = nl.join([p['icon'] + ' ' + p['name'] + ': ' + p['summary'][:60] for p in BUFFETT_PRINCIPLES.values()])
                    answer = ('⚠️現在 AI 연결 일시적 오류 (' + str(e)[:60] + ')' + nl + nl +
                              '대신 버핏 6대 투자원칙을 안내드립니다:' + nl + nl + principles_text + nl + nl +
                              '위 원칙에 따라 ' + repr(prompt) + '에 대해 스스로 판단해보세요. (장기가치/해자/재무건전성/역발상/이해범위/가격가치)' + nl + nl +
                              '잠시 후 다시 질문해주시면 AI 상세 답변을 드리겠습니다.')
            st.markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})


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

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["📰 시황 브리핑", "🎯 종목 진입 판단", "🏆 종목 추천", "👑 버핏 TOP 10", "📊 내 포트폴리오", "⏪ 백테스팅", "💬 버핏에게 물어보기"])

    with tab1:
        render_briefing_tab()
    with tab2:
        render_analysis_tab(watchlist)
    with tab3:
        render_recommendation_tab()
    with tab4:
        render_buffett_tab()
    with tab5:
        render_portfolio_tab()
    with tab6:
        render_backtest_tab()
    with tab7:
        render_chat_tab()

    render_footer()


if __name__ == "__main__":
    main()
