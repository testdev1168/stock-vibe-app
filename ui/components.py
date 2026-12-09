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

    # ── 버핏이라면? (서술적 의견) ─────────────────────
    buffett_view = analysis.get("buffett_view", "")
    if buffett_view:
        st.markdown(
            '<div class="metric-card" style="border-left:4px solid #2563eb;background:#181825;">'
            '<div style="font-weight:700;color:#89b4fa;margin-bottom:6px;">💭 버핏이라면 어떻게 할까?</div>'
            f'<div style="color:#cdd6f4;font-size:14px;line-height:1.6;">{buffett_view}</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    # ── 버핏식 분할 진입 가격대 ─────────────────────
    entry_prices = analysis.get("buffett_entry_prices")
    if entry_prices and "error" not in entry_prices:
        render_buffett_entry_prices(entry_prices)

    # ── 재무 추이 차트 ─────────────────────────────
    trends = analysis.get("financial_trends")
    if trends and trends.get("years"):
        with st.expander("📈 재무 추이 차트 (연간)", expanded=False):
            render_financial_trends(trends)

    # ── 버핏 6대원칙 평가 패널 ─────────────────────
    buffett = analysis.get("buffett_evaluation")
    if buffett:
        render_buffett_principles_panel(buffett)


def render_buffett_principles_panel(buffett_eval: dict) -> None:
    """워렌 버핏 4대 투자원칙 평가 결과를 카드 형태로 렌더링"""
    overall_score = buffett_eval.get("overall_score", 0)
    grade = buffett_eval.get("grade", "-")
    principles = buffett_eval.get("principles", {})

    grade_color = {"A": "#16a34a", "B": "#2563eb", "C": "#ca8a04", "D": "#ea580c", "F": "#dc2626"}.get(grade, "#6b7280")

    st.markdown(
        f'<div class="section-header">🏛️ 버핏 4대 투자원칙 평가 &nbsp; '
        f'<span style="background:{grade_color};color:#fff;padding:2px 10px;border-radius:12px;font-size:14px;">종합 {grade}등급 ({overall_score}점)</span></div>',
        unsafe_allow_html=True,
    )

    # 6대 원칙 카드 (2x3 그리드)
    principle_meta = [
        ("long_term_value", "⏳ 장기 가치 투자", "10년 이상 유효한 비즈니스 모델과 내재가치 중심"),
        ("economic_moat", "🏰 경제적 해자", "경쟁사가 침범하기 어려운 구조적 우위"),
        ("financial_soundness", "🛡️ 재무 건전성", "낮은 부채, 풍부한 현금흐름, 안정적 수익"),
        ("contrarian", "🦁 역발상 투자", "공포에 매수, 탐욕에 매도"),
        ("circle_of_competence", "🧠 이해 가능한 범위", "자신이 이해하는 비즈니스에만 투자"),
        ("price_vs_value", "💰 가격과 가치", "적정 가격에서만 매수, 안전마진 중시"),
    ]

    for i in range(0, 6, 2):
        cols = st.columns(2)
        for j in range(2):
            key, title, desc = principle_meta[i + j]
            p = principles.get(key, {})
            score = p.get("score", 0)
            status = p.get("status", "-")
            comment = p.get("comment", "")
            status_color = {"우수": "#16a34a", "양호": "#2563eb", "주의": "#ca8a04", "위험": "#dc2626"}.get(status, "#6b7280")
            bar_color = "#16a34a" if score >= 75 else "#2563eb" if score >= 55 else "#ca8a04" if score >= 35 else "#dc2626"

            with cols[j]:
                st.markdown(
                    f'<div class="metric-card" style="border-left:4px solid {bar_color};">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<span style="font-weight:700;color:#cdd6f4;">{title}</span>'
                    f'<span style="background:{status_color};color:#fff;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:700;">{status} {score}점</span>'
                    f'</div>'
                    f'<div style="color:#6c7086;font-size:11px;margin:4px 0;">{desc}</div>'
                    f'<div style="background:#313244;border-radius:4px;height:6px;margin:6px 0;overflow:hidden;">'
                    f'<div style="background:{bar_color};height:100%;width:{min(score,100)}%;"></div>'
                    f'</div>'
                    f'<div style="color:#a6adc8;font-size:12px;">{comment}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )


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
        st.dataframe(rows, width="stretch", hide_index=True)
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


# ── 버핏 TOP 10 추천 패널 ─────────────────────────────

BUFFETT_GRADE_COLORS = {"A": "#16a34a", "B": "#2563eb", "C": "#ca8a04", "D": "#ea580c", "F": "#dc2626"}
PRINCIPLE_ICONS = {
    "long_term_value": "⏳", "economic_moat": "🏰", "financial_soundness": "🛡️",
    "contrarian": "🦁", "circle_of_competence": "🧠", "price_vs_value": "💰",
}


def render_buffett_top10(data: dict) -> None:
    """버핏 6대원칙 기반 TOP 10 추천 패널 렌더링"""
    top10 = data.get("top10", [])
    failed = data.get("failed", [])
    summary = data.get("summary", {})
    criteria = data.get("criteria", {})
    total = data.get("total_evaluated", 0)
    total_failed = data.get("total_failed", 0)

    # 헤더 + 요약
    avg_grade = summary.get("avg_grade", "-")
    avg_score = summary.get("avg_score", 0)
    grade_color = BUFFETT_GRADE_COLORS.get(avg_grade, "#6b7280")

    st.markdown(
        f'<div class="section-header">🏆 버핏 추천 TOP 10 &nbsp; '
        f'<span style="background:{grade_color};color:#fff;padding:2px 10px;border-radius:12px;font-size:14px;">'
        f'평균 {avg_grade}등급 ({avg_score}점)</span></div>',
        unsafe_allow_html=True,
    )

    # 선정 기준 안내
    with st.expander("📋 선정 기준 (버핏 6대원칙 기반)", expanded=False):
        st.caption(f"• 평가 대상: 총 {total}개 종목 (국내+해외 전체)")
        st.caption(f"• 필터: ROE {criteria.get('min_roe_pct', 10)}% 이상, 부채비율 {criteria.get('max_debt_to_equity', 150)}% 이하, 종합 {criteria.get('min_overall_score', 50)}점 이상")
        st.caption(f"•評価: 버핏 6대원칙 (장기가치/해자/재무건전성/역발상/이해범위/가격가치) 각 0-100점")
        st.caption(f"• 정렬: 종합 점수 내림차순 상위 10개")

    if not top10:
        st.warning("버핏 기준에 부합하는 종목이 없습니다. 기준을 완화해보세요.")
        return

    # ── 섹터별 경쟁 비교 (5번 기능) ──────────────────
    if top10:
        sector_groups = {}
        for item in top10:
            sec = item.get("sector", "기타")
            sector_groups.setdefault(sec, []).append(item)
        if len(sector_groups) > 1:
            with st.expander("⚔️ 섹터별 버핏 점수 비교", expanded=False):
                for sec_name, stocks in sector_groups.items():
                    if len(stocks) >= 2:
                        render_sector_comparison(sec_name, stocks)

    # 실패 종목 X 표시
    if failed:
        with st.expander(f"❌ 데이터 수집 실패 {len(failed)}개 종목 (X 표시)", expanded=False):
            for f in failed:
                st.caption(f"❌ {f.get('name', '')} ({f.get('symbol', '')}) - {f.get('error', '데이터 없음')[:60]}")

    # TOP 10 카드 리스트
    for item in top10:
        rank = item.get("rank", 0)
        name = item.get("name", "")
        symbol = item.get("symbol", "")
        market = "🇰🇷" if item.get("market") == "domestic" else "🌍"
        sector = item.get("sector", "")
        reason = item.get("reason", "")
        overall = item.get("overall", {})
        grade = overall.get("grade", "-")
        score = overall.get("overall_score", 0)
        gc = BUFFETT_GRADE_COLORS.get(grade, "#6b7280")

        disp = item.get("display", {})
        price = disp.get("price")
        price_str = f"{price:,.0f}" if price else "N/A"
        change = disp.get("change_pct")
        change_str = f"{change:+.2f}%" if change is not None else "N/A"
        change_color = "#16a34a" if (change is not None and change >= 0) else "#dc2626"
        pe = disp.get("pe_ratio")
        pe_str = f"{pe:.1f}" if pe else "N/A"
        roe = disp.get("roe")
        roe_str = f"{roe*100:.1f}%" if roe and roe < 1 else (f"{roe:.1f}%" if roe else "N/A")

        # 6대원則 미니 점수
        principles = item.get("buffett_eval", {}).get("principles", {})
        principle_bars = ""
        for pkey, picon in PRINCIPLE_ICONS.items():
            p = principles.get(pkey, {})
            pscore = p.get("score", 0)
            pcolor = "#16a34a" if pscore >= 75 else "#2563eb" if pscore >= 55 else "#ca8a04" if pscore >= 35 else "#dc2626"
            principle_bars += (
                f'<div style="display:inline-block;margin-right:6px;text-align:center;">'
                f'<div style="font-size:10px;color:#6c7086;">{picon}</div>'
                f'<div style="background:#313244;border-radius:3px;width:40px;height:5px;overflow:hidden;">'
                f'<div style="background:{pcolor};height:100%;width:{min(pscore,100)}%;"></div></div>'
                f'<div style="font-size:9px;color:#6c7086;">{pscore}</div></div>'
            )

        # 메ダル 표시 (1-3위)
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")

        st.markdown(
            f'<div class="metric-card" style="border-left:4px solid {gc};">'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-start;">'
            f'<div>'
            f'<span style="font-size:18px;font-weight:700;color:#cdd6f4;">{medal} {name}</span> '
            f'<span style="color:#6c7086;font-size:12px;">{market} {symbol} · {sector}</span><br>'
            f'<span style="color:#a6adc8;font-size:12px;">현재가 {price_str} '
            f'<span style="color:{change_color};font-weight:600;">{change_str}</span> · '
            f'PER {pe_str} · ROE {roe_str}</span>'
            f'</div>'
            f'<div style="text-align:right;">'
            f'<span style="background:{gc};color:#fff;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:700;">{grade} {score}점</span>'
            f'</div>'
            f'</div>'
            f'<div style="margin:8px 0;">{principle_bars}</div>'
            f'<div style="color:#cdd6f4;font-size:13px;background:#181825;padding:8px 12px;border-radius:6px;">💡 {reason}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


# ── 버핏식 분할 진입 가격대 패널 ─────────────────────

def render_buffett_entry_prices(entry_data: dict) -> None:
    """버핏 스타일 3단계 분할 진입 가격대 표시"""
    entries = entry_data.get("entries", [])
    stop_loss = entry_data.get("stop_loss")
    target = entry_data.get("target")
    current = entry_data.get("current_price", 0)
    position = entry_data.get("position_52", "")
    refs = entry_data.get("reference_lines", {})

    st.markdown(
        f'<div class="section-header">💰 버핏식 분할 진입 가격대 &nbsp; '
        f'<span style="font-size:12px;color:#6c7086;font-weight:400;">현재가 {current:,.0f}원 · 52주 위치: {position}</span></div>',
        unsafe_allow_html=True,
    )

    cols = st.columns(3)
    stage_colors = ["#2563eb", "#ca8a04", "#16a34a"]
    stage_icons = ["1️⃣", "2️⃣", "3️⃣"]
    for i, entry in enumerate(entries[:3]):
        with cols[i]:
            color = stage_colors[i]
            diff = current - entry["price"]
            diff_pct = (diff / current * 100) if current else 0
            st.markdown(
                f'<div class="metric-card" style="border-left:4px solid {color};text-align:center;">'
                f'<div style="font-size:20px;">{stage_icons[i]}</div>'
                f'<div style="font-size:13px;color:#6c7086;">{entry["stage"]} · 비중 {entry["weight"]}</div>'
                f'<div style="font-size:22px;font-weight:700;color:#cdd6f4;margin:6px 0;">{entry["price"]:,.0f}원</div>'
                f'<div style="font-size:12px;color:#dc2626;">▼ {diff:,.0f}원 ({diff_pct:.1f}%)</div>'
                f'<div style="font-size:11px;color:#a6adc8;margin-top:4px;">{entry["desc"]}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    col_sl, col_tg = st.columns(2)
    with col_sl:
        if stop_loss:
            st.markdown(
                f'<div class="metric-card" style="border-left:4px solid #dc2626;text-align:center;">'
                f'<div style="font-size:13px;color:#6c7086;">🛑 손절가</div>'
                f'<div style="font-size:20px;font-weight:700;color:#dc2626;">{stop_loss:,.0f}원</div>'
                f'<div style="font-size:11px;color:#a6adc8;">3차 진입가 -10%</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
    with col_tg:
        if target:
            upside = ((target - current) / current * 100) if current else 0
            st.markdown(
                f'<div class="metric-card" style="border-left:4px solid #16a34a;text-align:center;">'
                f'<div style="font-size:13px;color:#6c7086;">🎯 목표가 (장기)</div>'
                f'<div style="font-size:20px;font-weight:700;color:#16a34a;">{target:,.0f}원</div>'
                f'<div style="font-size:11px;color:#16a34a;">▲ +{upside:.0f}%</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    ref_parts = []
    if refs.get("ma20"): ref_parts.append(f"MA20 {refs['ma20']:,.0f}")
    if refs.get("ma200"): ref_parts.append(f"MA200 {refs['ma200']:,.0f}")
    if refs.get("low_52"): ref_parts.append(f"52주저점 {refs['low_52']:,.0f}")
    if refs.get("high_52"): ref_parts.append(f"52주고점 {refs['high_52']:,.0f}")
    if ref_parts:
        st.caption("📏 참조선: " + " | ".join(ref_parts))


# ── 내 포트폴리오 패널 ─────────────────────────────

GRADE_COLORS = {"A": "#16a34a", "B": "#2563eb", "C": "#ca8a04", "D": "#ea580c", "F": "#dc2626"}


def render_portfolio_panel(portfolio_data: dict, on_add=None, on_remove=None) -> None:
    """내 포트폴리오 패널: 보유종목 + 버핏 평가 + 알림 + 리밸런싱 제안"""
    holdings = portfolio_data.get("holdings", [])
    total_value = portfolio_data.get("total_value", 0)
    score = portfolio_data.get("portfolio_buffett_score", 0)
    grade = portfolio_data.get("portfolio_grade", "-")
    alerts_count = portfolio_data.get("alerts_count", 0)
    gc = GRADE_COLORS.get(grade, "#6b7280")

    st.markdown(
        f'<div class="section-header">📊 내 포트폴리오 &nbsp; '
        f'<span style="background:{gc};color:#fff;padding:2px 10px;border-radius:12px;font-size:14px;">'
        f'버핏 {grade}등급 ({score}점)</span> &nbsp; '
        f'<span style="font-size:13px;color:#6c7086;">총 평가액 {total_value:,.0f}원</span>'
        + (f' &nbsp; 🔔 알림 {alerts_count}건' if alerts_count > 0 else '')
        + '</div>',
        unsafe_allow_html=True,
    )

    # 알림 섹션 (우선 표시)
    all_alerts = []
    for h in holdings:
        for a in h.get("alerts", []):
            all_alerts.append((h["name"], a))
    if all_alerts:
        with st.expander(f"🔔 가격 알림 {len(all_alerts)}건 (진입가/손절가 도달)", expanded=True):
            for name, a in all_alerts:
                color = "#dc2626" if a["type"] == "stop_loss" else "#16a34a"
                st.markdown(f'<span style="color:{color};font-weight:600;">●</span> **{name}**: {a["message"]}', unsafe_allow_html=True)

    # 리밸런싱 제안
    rebalance = portfolio_data.get("rebalance", [])
    if rebalance:
        with st.expander("⚖️ 버핏식 리밸런싱 제안", expanded=False):
            for r in rebalance:
                st.caption(f"• {r}")

    if not holdings:
        st.info("보유 종목이 없습니다. 아래에서 종목을 추가하세요.")
        return

    # 보유 종목 테이블
    for h in holdings:
        if "error" in h:
            st.warning(f"❌ {h['name']} ({h['symbol']}): 데이터 수집 실패 - {h['error']}")
            continue

        overall = h.get("buffett_overall", {})
        h_grade = overall.get("grade", "-")
        h_score = overall.get("overall_score", 0)
        h_gc = GRADE_COLORS.get(h_grade, "#6b7280")
        pnl = h.get("pnl_pct", 0)
        pnl_color = "#16a34a" if pnl >= 0 else "#dc2626"
        weight = h.get("weight", 0)

        # 진입가 대비 현재가 상태
        ep = h.get("entry_prices", {})
        entry_status = ""
        if ep and "entries" in ep:
            current = h.get("current_price", 0)
            entries = ep["entries"]
            reached = [e["stage"] for e in entries if current <= e["price"]]
            if reached:
                entry_status = f'🎯 {", ".join(reached)} 도달'
            else:
                next_entry = entries[0]
                diff_pct = (next_entry["price"] - current) / current * 100 if current else 0
                entry_status = f'다음 {next_entry["stage"]}: {next_entry["price"]:,.0f}원 ({diff_pct:+.1f}%)'

        st.markdown(
            f'<div class="metric-card" style="border-left:4px solid {h_gc};">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<div>'
            f'<span style="font-size:15px;font-weight:700;color:#cdd6f4;">{h["name"]}</span> '
            f'<span style="color:#6c7086;font-size:12px;">{h["symbol"]} · {h["quantity"]:,.0f}주</span><br>'
            f'<span style="color:#a6adc8;font-size:12px;">'
            f'평단 {h["avg_price"]:,.0f}원 → 현재 {h["current_price"]:,.0f}원 '
            f'(<span style="color:{pnl_color};font-weight:600;">{pnl:+.1f}%</span>) · '
            f'비중 {weight}% · 평가액 {h["value"]:,.0f}원</span><br>'
            f'<span style="color:#89b4fa;font-size:11px;">{entry_status}</span>'
            f'</div>'
            f'<div style="text-align:right;">'
            f'<span style="background:{h_gc};color:#fff;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:700;">{h_grade} {h_score}점</span>'
            f'</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


# ── 재무 추이 차트 ───────────────────────────────────

def render_financial_trends(trends: dict) -> None:
    """연간 재무 추이 차트 (매출/영업이익/순이익 + ROE/부채비율)"""
    years = trends.get("years", [])
    if not years:
        return

    st.markdown('<div class="section-header">📈 재무 추이 (연간)</div>', unsafe_allow_html=True)

    import pandas as pd
    df = pd.DataFrame({
        "연도": years,
        "매출(억원)": trends.get("revenue", []),
        "영업이익(억원)": trends.get("operating_income", []),
        "순이익(억원)": trends.get("net_income", []),
    })
    df = df.set_index("연도")

    tab1, tab2 = st.tabs(["📊 손익 추이", "📉 수익성/안정성"])
    with tab1:
        st.line_chart(df[["매출(억원)", "영업이익(억원)", "순이익(억원)"]])
    with tab2:
        df2 = pd.DataFrame({
            "연도": years,
            "ROE(%)": trends.get("roe", []),
            "부채비율(%)": trends.get("debt_ratio", []),
        }).set_index("연도")
        st.line_chart(df2)
        #簡易 해석
        roe_vals = [v for v in trends.get("roe", []) if v is not None]
        if roe_vals:
            avg_roe = sum(roe_vals) / len(roe_vals)
            st.caption(f"평균 ROE: {avg_roe:.1f}% {'(우량)' if avg_roe >= 15 else '(양호)' if avg_roe >= 10 else '(보통)'}")


# ── 섹터 내 경쟁 비교 ─────────────────────────────────

def render_sector_comparison(sector_name: str, stocks_eval: list) -> None:
    """동일 섹터 내 종목들의 버핏 점수 비교 막대그래프"""
    if not stocks_eval:
        return
    import pandas as pd
    df = pd.DataFrame([
        {"종목": s["name"], "버핏점수": s["overall"]["overall_score"], "등급": s["overall"]["grade"],
         "ROE": s.get("display", {}).get("roe"), "PER": s.get("display", {}).get("pe_ratio")}
        for s in stocks_eval
    ])
    df = df.sort_values("버핏점수", ascending=False)
    st.markdown(f'<div class="section-header">⚔️ {sector_name} 섹터 내 버핏 점수 비교</div>', unsafe_allow_html=True)
    st.bar_chart(df.set_index("종목")[["버핏점수"]])
    st.dataframe(df, width="stretch", hide_index=True)
