"""
components.py - MTS 스타일 UI 컴포넌트 모듈 (퀄리티 개선 버전)

역할:
  - Streamlit + 커스텀 CSS로 정보 밀도 높고 깔끔한 카드 기반 UI 렌더링
  - 각 함수는 재사용 가능한 UI 블록 단위

개선점:
  - 전역 CSS 주입 (카드, 배지, 진행바 색상 커스텀)
  - 섹터 전망: expander 대신 border 카드 + 색상 배지
  - expander label HTML 미지원 문제 해결
"""

import streamlit as st
from datetime import datetime


# ── 전역 CSS 주입 ────────────────────────────────────

_CUSTOM_CSS = """
<style>
/* 카드 컨테이너 */
.metric-card {
    background: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
}
.metric-card:hover {
    border-color: #45475a;
}
/* 섹터 카드 */
.sector-card {
    background: #1e1e2e;
    border: 1px solid #313244;
    border-left: 4px solid #6b7280;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 12px;
}
.sector-card.positive { border-left-color: #16a34a; }
.sector-card.negative { border-left-color: #dc2626; }
.sector-card.neutral  { border-left-color: #ca8a04; }
/* 배지 */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    color: #fff;
}
.badge-green  { background: #16a34a; }
.badge-red    { background: #dc2626; }
.badge-yellow { background: #ca8a04; }
.badge-gray   { background: #6b7280; }
.badge-blue   { background: #2563eb; }
/* 점수바 커스텀 */
.stProgress > div > div > div {
    height: 8px !important;
    border-radius: 4px;
}
/* 뉴스 카드 */
.news-card {
    background: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
}
.news-card:hover { border-color: #45475a; }
/* 섹션 헤더 */
.section-header {
    font-size: 18px;
    font-weight: 700;
    color: #cdd6f4;
    margin: 16px 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 2px solid #313244;
}
/* 요약 박스 */
.summary-box {
    background: #181825;
    border: 1px solid #45475a;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 14px;
}
/* 종목 메트릭 */
.stock-metric {
    text-align: center;
    padding: 8px;
}
.stock-metric .label {
    font-size: 12px;
    color: #6c7086;
    margin-bottom: 2px;
}
.stock-metric .value {
    font-size: 18px;
    font-weight: 700;
    color: #cdd6f4;
}
</style>
"""


def inject_custom_css():
    """전역 커스텀 CSS 주입 (앱 시작 시 한 번만 호출)"""
    st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)


# ── 배지 ─────────────────────────────────────────────

_BADGE_COLORS = {
    "green": ("#16a34a", "badge-green"),
    "red": ("#dc2626", "badge-red"),
    "yellow": ("#ca8a04", "badge-yellow"),
    "gray": ("#6b7280", "badge-gray"),
    "blue": ("#2563eb", "badge-blue"),
}


def badge_html(text: str, color: str = "gray") -> str:
    """배지 HTML 반환"""
    _, css_class = _BADGE_COLORS.get(color, _BADGE_COLORS["gray"])
    return f'<span class="badge {css_class}">{text}</span>'


def render_badge(text: str, color: str = "gray") -> str:
    """기존 호환용"""
    return badge_html(text, color)


# ── 상단 요약바 ──────────────────────────────────────

def render_top_summary_bar(briefing: dict) -> None:
    """상단 요약바: 지수 메트릭 카드 형태"""
    fetched_at = briefing.get("fetched_at", "")
    try:
        dt = datetime.fromisoformat(fetched_at)
        fetched_str = dt.strftime("%m-%d %H:%M")
    except (ValueError, TypeError):
        fetched_str = fetched_at[:16]

    st.markdown(
        f'<div class="section-header">📊 시황 요약 '
        f'<span style="font-size:12px;color:#6c7086;font-weight:400;">기준 {fetched_str}</span></div>',
        unsafe_allow_html=True,
    )

    indices = briefing.get("indices", [])
    if indices:
        cols = st.columns(min(len(indices), 6))
        for i, idx in enumerate(indices[:6]):
            change_pct = idx.get("change_pct", 0)
            delta_str = f"{'▲' if change_pct >= 0 else '▼'} {abs(change_pct):.2f}%"
            with cols[i]:
                st.metric(
                    label=idx.get("name", ""),
                    value=f"{idx.get('close', 0):,.2f}",
                    delta=delta_str,
                )
    else:
        items = briefing.get("overseas", [])[:3]
        cols = st.columns(4)
        for i, item in enumerate(items):
            with cols[i]:
                st.metric(label=item.get("market", ""), value=item.get("change", ""))
        with cols[3]:
            st.metric(label="국내 수급", value="외인 순매수")


# ── 진입 판단 패널 ───────────────────────────────────

def render_entry_panel(analysis: dict) -> None:
    """종목 진입 판단 패널 - 카드 스타일"""
    name = analysis.get("name", "")
    symbol = analysis.get("symbol", "")
    signal = analysis.get("signal", "관망")
    signal_color = analysis.get("signal_color", "gray")
    confidence = analysis.get("confidence", 0)

    st.markdown(
        f'<div class="section-header">🎯 진입 판단: {name} ({symbol}) &nbsp; '
        f'{badge_html(signal, signal_color)} &nbsp; '
        f'<span style="font-size:13px;color:#6c7086;">확신도 {confidence}%</span></div>',
        unsafe_allow_html=True,
    )

    # 실제 시세 메트릭
    real = analysis.get("real_data")
    if real:
        cols = st.columns(6)
        metrics = [
            ("현재가", f"{real.get('current_price', 'N/A'):,}" if real.get('current_price') else "N/A"),
            ("등락률", f"{real['change_pct']:+.2f}%" if real.get('change_pct') is not None else "N/A"),
            ("PER", str(real.get("pe_ratio", "N/A"))),
            ("ROE", str(real.get("roe", "N/A"))),
            ("부채비율", str(real.get("debt_to_equity", "N/A"))),
            ("섹터", str(real.get("sector", "N/A"))),
        ]
        for col, (label, value) in zip(cols, metrics):
            with col:
                st.metric(label, value)
        fin_status = "재무제표 포함" if real.get("has_financials") else "재무제표 없음"
        if real.get("ma20") and real.get("ma200"):
            st.caption(f"MA20: {real['ma20']:,.0f} | MA200: {real['ma200']:,.0f} | 뉴스 {real.get('news_count', 0)}건 | {fin_status}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="metric-card"><b style="color:#16a34a;">✔ 핵심 근거</b>', unsafe_allow_html=True)
        for reason in analysis.get("reasons", []):
            st.markdown(f"• {reason}")
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card"><b style="color:#dc2626;">⚠ 리스크</b>', unsafe_allow_html=True)
        for risk in analysis.get("risks", []):
            st.markdown(f"• {risk}")
        st.markdown("</div>", unsafe_allow_html=True)

    strategy = analysis.get("strategy", "")
    if strategy:
        st.success(f"💡 분할 접근: {strategy}")


# ── 뉴스 브리핑 ──────────────────────────────────────

def render_news_briefing(briefing: dict) -> None:
    """뉴스 브리핑 - 카드 리스트"""
    st.markdown('<div class="section-header">📰 뉴스 브리핑</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🌍 해외 증시 (번역)", "🇰🇷 국내 뉴스"])

    with tab1:
        show_original = st.checkbox("원문(영어) 함께 보기", value=False, key="show_orig_news")
        for item in briefing.get("overseas", []):
            headline = item.get("headline", "")
            summary = item.get("summary", "")
            source = item.get("source", "")
            orig = item.get("original_title", "")

            card = f'<div class="news-card"><b>{headline}</b>'
            if summary:
                card += f'<div style="color:#a6adc8;font-size:13px;margin-top:4px;">{summary}</div>'
            if show_original and orig:
                card += f'<div style="color:#6c7086;font-size:11px;margin-top:2px;">원문: {orig}</div>'
            if source:
                card += f'<div style="color:#6c7086;font-size:11px;">출처: {source}</div>'
            card += '</div>'
            st.markdown(card, unsafe_allow_html=True)

    with tab2:
        for item in briefing.get("domestic", []):
            impact = item.get("impact", "중립적")
            impact_color = {"긍정적": "green", "부정적": "red", "중립적": "gray"}.get(impact, "gray")
            headline = item.get("headline", "")
            summary = item.get("summary", "")
            source = item.get("source", "")

            card = (
                f'<div class="news-card">'
                f'<b>{headline}</b> &nbsp; {badge_html(impact, impact_color)}'
            )
            if summary:
                card += f'<div style="color:#a6adc8;font-size:13px;margin-top:4px;">{summary}</div>'
            if source:
                card += f'<div style="color:#6c7086;font-size:11px;">출처: {source}</div>'
            card += '</div>'
            st.markdown(card, unsafe_allow_html=True)


# ── 추천 배너 + 리스트 ───────────────────────────────

def render_recommendation_banner(banner: dict) -> None:
    title = banner.get("title", "")
    desc = banner.get("description", "")
    st.markdown(
        f'<div class="section-header">🏆 {title}</div>'
        f'<div style="color:#6c7086;font-size:13px;margin-bottom:12px;">{desc}</div>',
        unsafe_allow_html=True,
    )


SECTOR_ICONS_REC = {
    "반도체": "🔌", "2차전지": "🔋", "바이오/제약": "🧬",
    "플랫폼/IT": "🤖", "금융": "🏦", "조선/방산": "🚢",
    "자동차/부품": "🚗", "AI 반도체": "🧠", "빅테크": "💻", "클라우드/인프라": "☁️",
}


def render_recommendation_list(recommendations: dict, sector_outlook: dict = None) -> None:
    """섹터별 카드 그룹 추천 리스트 (섹터 전망 연계 시 유망 섹터 강조)"""
    render_recommendation_banner(recommendations.get("banner", {}))

    # 섹터 전망 맵構築
    outlook_map = {}
    if sector_outlook:
        for s in sector_outlook.get("sectors", []):
            outlook_map[s.get("name", "")] = s

    sectors = recommendations.get("sectors", [])
    if not sectors:
        stocks = recommendations.get("stocks", [])
        if not stocks:
            st.info("추천 종목이 없습니다.")
            return
        rows = [{
            "순위": s.get("rank", ""), "종목명": s.get("name", ""), "티커": s.get("symbol", ""),
            "섹터": s.get("sector", ""), "ROE": s.get("roe", ""), "PER": s.get("per", ""),
            "현재가": f"{s['price']:,}" if s.get("price") else "N/A",
            "등락률": f"{s['change_pct']:+.2f}%" if s.get("change_pct") is not None else "N/A",
        } for s in stocks]
        st.dataframe(rows, use_container_width=True, hide_index=True)
        return

    # 섹터 카드 (유망 섹터는 상단에 + 강조)
    def _sector_priority(sec_name):
        s = outlook_map.get(sec_name, {})
        score = s.get("score", 50)
        return score

    sorted_sectors = sorted(sectors, key=lambda s: _sector_priority(s.get("sector", "")), reverse=True)

    for sec in sorted_sectors:
        sector_name = sec.get("sector", "")
        reason = sec.get("reason", "")
        stocks = sec.get("stocks", [])
        icon = SECTOR_ICONS_REC.get(sector_name, "📊")

        # 섹터 전망 연계
        outlook_info = outlook_map.get(sector_name)
        if outlook_info:
            outlook = outlook_info.get("outlook", "중립적")
            score = outlook_info.get("score", 50)
            css_border = {"긍정적": "#16a34a", "중립적": "#ca8a04", "부정적": "#dc2626"}.get(outlook, "#6b7280")
            badge = badge_html(f"{OUTLOOK_MAP.get(outlook, ('','gray',''))[2]} {outlook} {score}점",
                               OUTLOOK_MAP.get(outlook, ("", "gray"))[1])
        else:
            css_border = "#6b7280"
            badge = ""

        is_hot = outlook_info and outlook_info.get("score", 0) >= 65

        st.markdown(
            f'<div class="sector-card {"positive" if is_hot else "neutral"}" style="margin-bottom:0;border-radius:10px 10px 0 0;border-left:4px solid {css_border};">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<span style="font-size:16px;font-weight:700;color:#cdd6f4;">{icon} {sector_name} {"🔥" if is_hot else ""}</span>'
            f'<span style="display:flex;gap:8px;align-items:center;">{badge}'
            f'<span style="color:#6c7086;font-size:12px;">{len(stocks)}개 종목</span></span>'
            f'</div>'
            + (f'<div style="color:#a6adc8;font-size:13px;margin-top:6px;">💡 {reason}</div>' if reason else '')
            + '</div>',
            unsafe_allow_html=True,
        )

        # 종목 4열 그리드
        for i in range(0, len(stocks), 4):
            cols = st.columns(4)
            for j, s in enumerate(stocks[i:i+4]):
                with cols[j]:
                    price = f"{s['price']:,.0f}" if s.get("price") else "N/A"
                    change = s.get("change_pct")
                    change_str = f"{change:+.2f}%" if change is not None else "N/A"
                    change_color = "#16a34a" if (change is not None and change >= 0) else "#dc2626"

                    st.markdown(
                        f'<div style="background:#1e1e2e;border:1px solid #313244;border-radius:8px;padding:10px 12px;margin-bottom:8px;">'
                        f'<div style="font-size:11px;color:#6c7086;">#{s.get("rank", "")}</div>'
                        f'<div style="font-size:14px;font-weight:700;color:#cdd6f4;margin:2px 0;">{s.get("name", "")}</div>'
                        f'<div style="font-size:11px;color:#6c7086;">{s.get("symbol", "")}</div>'
                        f'<div style="font-size:15px;font-weight:700;color:#cdd6f4;margin-top:6px;">{price}</div>'
                        f'<div style="font-size:12px;color:{change_color};font-weight:600;">{change_str}</div>'
                        f'<div style="font-size:10px;color:#6c7086;margin-top:4px;">ROE {s.get("roe", "N/A")} · PER {s.get("per", "N/A")}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
        st.markdown('<div style="margin-bottom:8px;"></div>', unsafe_allow_html=True)


# ── 섹터 전망 패널 ───────────────────────────────────

SECTOR_ICONS = {
    "반도체": "🔌", "2차전지": "🔋", "바이오/제약": "🧬",
    "AI/플랫폼": "🤖", "금융": "🏦", "조선/방산": "🚢",
    "자동차": "🚗", "해외/AI": "🌍",
}

OUTLOOK_MAP = {"긍정적": ("positive", "green", "▲"), "중립적": ("neutral", "yellow", "■"), "부정적": ("negative", "red", "▼")}


def render_sector_outlook(analysis: dict) -> None:
    """섹터별 전망 - 카드 그리드 스타일"""
    st.markdown('<div class="section-header">🧭 섹터별 전망 (AI 분석)</div>', unsafe_allow_html=True)

    overall = analysis.get("overall", "")
    hot = analysis.get("hot_sector", "")
    cold = analysis.get("cold_sector", "")
    fetched = analysis.get("fetched_at", "")

    # 상단 요약 박스
    cols = st.columns(3)
    with cols[0]:
        st.markdown(
            f'<div class="summary-box" style="border-left:4px solid #16a34a;">'
            f'<div style="font-size:12px;color:#6c7086;">🔥 유망 섹터</div>'
            f'<div style="font-size:16px;font-weight:700;color:#16a34a;">{hot}</div></div>',
            unsafe_allow_html=True,
        )
    with cols[1]:
        st.markdown(
            f'<div class="summary-box" style="border-left:4px solid #dc2626;">'
            f'<div style="font-size:12px;color:#6c7086;">⚠️ 주의 섹터</div>'
            f'<div style="font-size:16px;font-weight:700;color:#dc2626;">{cold}</div></div>',
            unsafe_allow_html=True,
        )
    with cols[2]:
        st.markdown(
            f'<div class="summary-box">'
            f'<div style="font-size:12px;color:#6c7086;">📋 종합 전망</div>'
            f'<div style="font-size:13px;color:#cdd6f4;">{overall[:80]}{"..." if len(overall) > 80 else ""}</div></div>',
            unsafe_allow_html=True,
        )

    if overall:
        st.caption(f"종합: {overall}")

    sectors = analysis.get("sectors", [])
    display_news = analysis.get("display_news", {})
    if not sectors:
        st.warning("섹터 분석 데이터가 없습니다.")
        return

    # 섹터 카드 (2열 그리드)
    for i in range(0, len(sectors), 2):
        cols = st.columns(2)
        for j, s in enumerate(sectors[i:i+2]):
            name = s.get("name", "")
            outlook = s.get("outlook", "중립적")
            score = s.get("score", 50)
            summary = s.get("summary", "")
            key_points = s.get("key_points", [])
            news_count = s.get("news_count", 0)
            display_count = s.get("display_count", min(news_count, 4))

            icon = SECTOR_ICONS.get(name, "📊")
            css_class, badge_color, arrow = OUTLOOK_MAP.get(outlook, OUTLOOK_MAP["중립적"])

            with cols[j]:
                # 카드 시작
                st.markdown(
                    f'<div class="sector-card {css_class}">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<span style="font-size:16px;font-weight:700;color:#cdd6f4;">{icon} {name}</span>'
                    f'<span>{badge_html(f"{arrow} {outlook}", badge_color)} '
                    f'<span style="color:#6c7086;font-size:12px;margin-left:6px;">{score}점 · 뉴스 {news_count}건 분석</span></span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if summary:
                    st.markdown(f'<div style="color:#a6adc8;font-size:13px;margin:8px 0;">{summary}</div>', unsafe_allow_html=True)
                if key_points:
                    for kp in key_points[:3]:
                        st.markdown(f'<div style="color:#cdd6f4;font-size:12px;">• {kp}</div>', unsafe_allow_html=True)
                # 점수바 (색상 커스텀)
                bar_color = {"positive": "#16a34a", "neutral": "#ca8a04", "negative": "#dc2626"}.get(css_class, "#6b7280")
                st.markdown(
                    f'<div style="background:#313244;border-radius:4px;height:8px;margin-top:8px;overflow:hidden;">'
                    f'<div style="background:{bar_color};height:100%;width:{min(score,100)}%;border-radius:4px;"></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                # 표시용 뉴스 4건 (expander)
                sector_display = display_news.get(name, [])
                if sector_display:
                    with st.expander(f"📋 관련 뉴스 {display_count}건 보기 (총 {news_count}건 분석)"):
                        for n in sector_display:
                            st.markdown(f"• {n.get('title', '')[:80]}")
                st.markdown('</div>', unsafe_allow_html=True)


# ── 관심 종목 사이드바 ───────────────────────────────

def render_watchlist_sidebar(watchlist: list) -> str:
    st.sidebar.markdown("### ⭐ 관심 종목")
    if not watchlist:
        st.sidebar.caption("관심 종목이 없습니다.")
        return ""
    options = [f"{w.get('name', '')} ({w.get('symbol', '')})" for w in watchlist]
    return st.sidebar.selectbox("종목 선택", options)
