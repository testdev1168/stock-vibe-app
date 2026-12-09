"""
buffett_principles.py - 워렌 버핏(버크셔 해서웨이) 투자 원칙 적용 모듈

역할:
  - 버크셔 주주서한(1977-2024)의 핵심 투자 철학을 정의하고 관리
  - AI 분석 프롬프트에 버핏 관점과 실제 주주서한 인용구를 주입
  - 수집된 재무 데이터로 버핏 원칙 충족 여부를簡易 평가

원본 출처: ../Berkshire-Hathaway-Letters-to-Shareholders-to2024.md
상세 정리: docs/berkshire_key_principles.md
"""

from typing import Optional


# ── 버핏 6대 핵심 원칙 (주주서한 원문 인용 포함) ──────────

BUFFETT_PRINCIPLES = {
    "long_term_value": {
        "name": "장기 가치 투자",
        "icon": "⏳",
        "summary": "단기 시세 변동을 무시하고, 기업의 장기 내재가치에 투자한다. '영원히 보유할 종목만 사라.'",
        "key_quotes": [
            "We want the business to be (1) one that we can understand, (2) with favorable long-term prospects, (3) operated by honest and competent people, and (4) available at a very attractive price. (1977년 서한)",
            "In the longer run, we feel that many of our major equity holdings are going to be worth considerably more money than we paid. (1978년 서한)",
            "We welcome lower market prices of stocks we own as an opportunity to acquire even more of a good thing at a better price. (1977년 서한)",
        ],
        "key_questions": [
            "이 비즈니스는 10년 후에도 유효한가?",
            "장기적으로 수익성이 유지/증가하는가?",
            "단기 실적보다 건전한 수익 구조를 가졌는가?",
        ],
        "evaluation_criteria": "매출/영업이익의 장기 성장 추세, 사업 모델의 지속가능성",
    },
    "economic_moat": {
        "name": "경제적 해자",
        "icon": "🏰",
        "summary": "경쟁사가 쉽게 침범할 수 없는 구조적 우위(브랜드, 네트워크 효과, 전환비용, 규모의 경제)를 지닌 기업에 투자.",
        "key_quotes": [
            "A kind of moat that protects a valuable and much-sought-after business castle... continually widens the moat by driving down costs. (1986년 서한)",
            "An economic franchise arises from a product that: (1) is needed or desired; (2) has no close substitute; (3) is not subject to price regulation. (1991년 서한)",
            "Economic terrain that is forever shifting violently is ground on which it is difficult to build a fortress-like business franchise. (1987년 서한)",
        ],
        "key_questions": [
            "강력한 브랜드 파워가 있는가?",
            "고객 전환 비용이 높은가?",
            "규모의 경제 또는 네트워크 효과가 있는가?",
            "특허/규제로 보호되는 진입장벽이 있는가?",
        ],
        "evaluation_criteria": "영업마진의 안정성, ROE의 지속성, 시장 점유율 추이",
    },
    "financial_soundness": {
        "name": "재무 건전성",
        "icon": "🛡️",
        "summary": "부채가 낮고 현금흐름이 풍부한 기업에 투자. '빚은 수익을 갉아먹는다.' 부채비율 50% 이하 권장.",
        "key_quotes": [
            "The primary test of managerial economic performance is a high earnings rate on equity capital employed without undue leverage. (1979년 서한)",
            "We plan to operate with debt that is moderate in size and properly structured, and with an abundance of capital strength. (1984년 서한)",
            "Really good businesses usually don't need to borrow. (1987년 서한)",
        ],
        "key_questions": [
            "부채비율이 낮은가 (50% 이하 권장)?",
            "영업현금흐름이 순이익보다 많은가?",
            "이자보상배율이 충분한가 (5배 이상)?",
            "현금 및 현금성자산이 충분한가?",
        ],
        "evaluation_criteria": "부채비율, 이자보상배율, 잉여현금흐름, 유동비율",
    },
    "contrarian": {
        "name": "역발상 투자",
        "icon": "🦁",
        "summary": "시장이 공포에 빠졌을 때 탐욕을, 시장이 탐욕적일 때 공포를 행사한다. '남들이 탐욕적일 때 공포하라.'",
        "key_quotes": [
            "We simply attempt to be fearful when others are greedy and to be greedy only when others are fearful. (1986년 서한)",
            "Excitement and expenses are their enemies. Be fearful when others are greedy, and greedy only when others are fearful. (2004년 서한)",
            "Be fearful when others are greedy, and be greedy when others are fearful. (2008년 서한)",
        ],
        "key_questions": [
            "현재 시장 심리가 과열되어 있나?",
            "남들이 공포에 팔고 있을 때 매수 기회가 있나?",
            "단기 하락이 일시적인 것인가, 구조적인 것인가?",
        ],
        "evaluation_criteria": "시장 심리지표(VIX), 거래량 변화, 극단적 밸류에이션 구간",
    },
    "circle_of_competence": {
        "name": "이해 가능한 범위",
        "icon": "🧠",
        "summary": "자신이 이해할 수 있는 비즈니스에만 투자한다. 'one that we can understand'",
        "key_quotes": [
            "We want the business to be one that we can understand. (1977년 서한)",
            "We get excited only when we find businesses we can understand, with favorable long-term prospects. (1980년 서한)",
        ],
        "key_questions": [
            "이 비즈니스 모델을 완전히 이해하는가?",
            "수익 구조가 명확한가?",
            "복잡한 파생상품이나 알 수 없는 수익원에 의존하지 않는가?",
        ],
        "evaluation_criteria": "사업 모델의 단순성, 섹터 이해도, 회계 투명성",
    },
    "price_vs_value": {
        "name": "가격과 가치",
        "icon": "💰",
        "summary": "가격은 지불하는 것, 가치는 얻는 것. 적정 가격에서만 매수.",
        "key_quotes": [
            "In candy, as in stocks, price and value can differ; price is what you give, value is what you get. (1983년 서한)",
            "When prices are appropriate, we are willing to take very large positions. (1977년 서한)",
        ],
        "key_questions": [
            "현재 주가가 내재가치 대비 저평가인가?",
            "안전마진(margin of safety)이 있는가?",
            "PER/PBR이 합리적인가?",
        ],
        "evaluation_criteria": "PER, PBR, 52주 고저 대비 위치, 배당수익률",
    },
}


# ── AI 프롬프트용 버핏 철학 텍스트 ─────────────────────

BUFFETT_AI_SYSTEM_CONTEXT = """
당신은 워렌 버핏의 투자 철학을 따르는 한국 증시 투자 전문가입니다.
버크셔 해서웨이 주주서한(1977-2024)의 핵심 원칙을 반영하여 분석하세요:

1. 장기 가치 투자: "favorable long-term prospects" - 단기 주가 변동보다 10년 이상 유효한 비즈니스 모델과 내재가치를 중시합니다.
2. 경제적 해자: "moat-around-the-castle" - 브랜드, 네트워크 효과, 전환비용 등 경쟁사가 침범하기 어려운 구조적 우위를 평가합니다. 프랜차이즈 3요건: (1) 必需/원함 (2) 대체불가 (3) 가격규제 없음.
3. 재무 건전성: "without undue leverage" - 낮은 부채비율(50% 이하), 충분한 이자보상배율(5배 이상), 풍부한 잉여현금흐름을 확인합니다.優良 기업은 빚질 필요가 없습니다.
4. 역발상 투자: "Be fearful when others are greedy, and be greedy when others are fearful" - 시장이 공포에 빠졌을 때가 매수 기회입니다.
5. 이해 가능한 범위: "one that we can understand" - 복잡한 비즈니스 모델은 피합니다.
6. 가격과 가치: "price is what you give, value is what you get" - 적정 가격에서만 매수합니다.

모든 분석은 위 6가지 원칙을 기준으로 하되, 실적 데이터와 뉴스를 근거로 제시하세요.
"""


def get_buffett_prompt_section() -> str:
    """AI 분석 프롬프트에 삽입할 버핏 철학 섹션 반환 (주주서한 인용 포함)"""
    lines = [
        "=== 워렌 버핏(버크셔 해서웨이 주주서한) 투자 원칙 반영 분석 ===",
        "",
        "다음 6가지 버핏 핵심 원칙을 반드시 고려하여 분석하세요:",
        "",
    ]
    for key, p in BUFFETT_PRINCIPLES.items():
        lines.append(f"[{p['icon']} {p['name']}] {p['summary']}")
        for q in p.get("key_questions", []):
            lines.append(f"  - {q}")
        # 핵심 인용구 1개만 포함 (프롬프트 길이 제한)
        quotes = p.get("key_quotes", [])
        if quotes:
            lines.append(f"  📖 주주서한: {quotes[0][:120]}")
        lines.append("")
    lines.append("위 원칙들을 근거로 signal, reasons, risks, strategy를 도출하세요.")
    return "\n".join(lines)


# ── 데이터 기반 버핏 원칙簡易 평가 ─────────────────────

def evaluate_buffett_principles(stock_info: dict, financials: Optional[dict] = None) -> dict:
    """
    수집된 재무 데이터로 버핏 6대 원칙 충족 여부를簡易 평가합니다.
    반환: {원칙키: {score: 0-100, status: '우수'/'양호'/'주의'/'위험', comment: '설명'}}
    """
    result = {}

    # 1. 재무 건전성 평가 (가장 정량적)
    debt_to_equity = stock_info.get("debt_to_equity")
    roe = stock_info.get("roe")

    fin_score = 50
    fin_comment = []
    if debt_to_equity is not None:
        try:
            dte = float(debt_to_equity)
            if dte < 50:
                fin_score += 25
                fin_comment.append(f"부채비율 {dte:.1f}% - 낮음 (우수)")
            elif dte < 100:
                fin_score += 10
                fin_comment.append(f"부채비율 {dte:.1f}% - 보통")
            else:
                fin_score -= 20
                fin_comment.append(f"부채비율 {dte:.1f}% - 높음 (주의)")
        except (ValueError, TypeError):
            fin_comment.append("부채비율 데이터 없음")
    else:
        fin_comment.append("부채비율 데이터 없음")

    if roe is not None:
        try:
            roe_val = float(roe) * 100 if roe < 1 else float(roe)
            if roe_val >= 15:
                fin_score += 25
                fin_comment.append(f"ROE {roe_val:.1f}% - 우량")
            elif roe_val >= 10:
                fin_score += 10
                fin_comment.append(f"ROE {roe_val:.1f}% - 양호")
            else:
                fin_score -= 10
                fin_comment.append(f"ROE {roe_val:.1f}% - 보통 이하")
        except (ValueError, TypeError):
            pass

    # 재무제표 추가 데이터 (현금흐름 등)
    if financials:
        qc = financials.get("quarterly_cashflow", {})
        if qc:
            for key in qc:
                if "Operating Cash Flow" in str(key):
                    fin_score += 10
                    fin_comment.append("영업현금흐름 데이터 확보 - 현금창출력 확인 가능")
                    break

    fin_score = max(0, min(100, fin_score))
    result["financial_soundness"] = {
        "score": fin_score,
        "status": "우수" if fin_score >= 75 else "양호" if fin_score >= 55 else "주의" if fin_score >= 35 else "위험",
        "comment": " | ".join(fin_comment) if fin_comment else "데이터 부족",
    }

    # 2. 경제적 해자 평가 (ROE 지속성, 마진 등 간접 평가)
    moat_score = 50
    moat_comment = []
    sector = stock_info.get("sector", "")
    industry = stock_info.get("industry", "")
    if sector:
        moat_comment.append(f"섹터: {sector}")
    if industry:
        moat_comment.append(f"산업: {industry}")

    # ROE가 높고 안정적이면 해자가 있을 가능성 높음
    if roe is not None:
        try:
            roe_val = float(roe) * 100 if roe < 1 else float(roe)
            if roe_val >= 20:
                moat_score += 30
                moat_comment.append("ROE 20% 이상 - 강력한 경쟁우위 가능성 높음")
            elif roe_val >= 15:
                moat_score += 20
                moat_comment.append("ROE 15% 이상 - 경쟁우위 존재 가능성")
            elif roe_val >= 10:
                moat_score += 10
        except (ValueError, TypeError):
            pass

    # PER이 낮으면 안전마진 있음
    pe = stock_info.get("pe_ratio")
    if pe is not None:
        try:
            pe_val = float(pe)
            if 0 < pe_val < 15:
                moat_score += 10
                moat_comment.append(f"PER {pe_val:.1f} - 저평가 구간, 안전마진 존재")
            elif pe_val > 40:
                moat_score -= 10
                moat_comment.append(f"PER {pe_val:.1f} - 고평가 구간")
        except (ValueError, TypeError):
            pass

    moat_score = max(0, min(100, moat_score))
    result["economic_moat"] = {
        "score": moat_score,
        "status": "우수" if moat_score >= 75 else "양호" if moat_score >= 55 else "주의" if moat_score >= 35 else "위험",
        "comment": " | ".join(moat_comment) if moat_comment else "데이터 부족",
    }

    # 3. 장기 가치 투자 평가
    lt_score = 50
    lt_comment = []
    market_cap = stock_info.get("market_cap")
    if market_cap is not None:
        try:
            mc = float(market_cap)
            if mc >= 1e12:  # 1조 이상
                lt_score += 20
                lt_comment.append(f"시가총액 {mc/1e12:.1f}조원 - 대형주, 안정성 높음")
            elif mc >= 1e11:
                lt_score += 10
                lt_comment.append(f"시가총액 {mc/1e11:.0f}천억 - 중대형주")
            else:
                lt_comment.append(f"시가총액 {mc/1e8:.0f}억 - 소형주, 변동성 주의")
        except (ValueError, TypeError):
            pass

    # 52주 고점 대비 현재가 위치 (저점 근처면 장기 매수 기회)
    high_52 = stock_info.get("fifty_two_week_high")
    low_52 = stock_info.get("fifty_two_week_low")
    price = stock_info.get("current_price")
    if high_52 and low_52 and price:
        try:
            h, l, p = float(high_52), float(low_52), float(price)
            if h > l > 0:
                pos = (p - l) / (h - l) * 100
                if pos < 30:
                    lt_score += 20
                    lt_comment.append(f"52주 저점 대비 위치 {pos:.0f}% - 장기 매수 유리 구간")
                elif pos > 80:
                    lt_score -= 10
                    lt_comment.append(f"52주 고점 대비 위치 {pos:.0f}% - 단기 과열 가능성")
                else:
                    lt_comment.append(f"52주 중간 위치 {pos:.0f}%")
        except (ValueError, TypeError):
            pass

    lt_score = max(0, min(100, lt_score))
    result["long_term_value"] = {
        "score": lt_score,
        "status": "우수" if lt_score >= 75 else "양호" if lt_score >= 55 else "주의" if lt_score >= 35 else "위험",
        "comment": " | ".join(lt_comment) if lt_comment else "데이터 부족",
    }

    # 4. 역발상 투자 평가 (시장 심리 간접 평가)
    contra_score = 50
    contra_comment = ["시장 심리 데이터는 AI 분석 또는 VIX 등 외부 지표 필요"]

    # 단기 등락률이 급락이면 역발상 매수机会
    change_pct = stock_info.get("change_pct")
    if change_pct is not None:
        try:
            cp = float(change_pct)
            if cp <= -5:
                contra_score += 25
                contra_comment.append(f"단기 급락 {cp:+.1f}% - 공포 구간, 역발상 매수 고려")
            elif cp >= 5:
                contra_score -= 15
                contra_comment.append(f"단기 급등 {cp:+.1f}% - 탐욕 구간, 신중 접근")
            else:
                contra_comment.append(f"단기 등락률 {cp:+.1f}% - 중립적")
        except (ValueError, TypeError):
            pass

    contra_score = max(0, min(100, contra_score))
    result["contrarian"] = {
        "score": contra_score,
        "status": "우수" if contra_score >= 75 else "양호" if contra_score >= 55 else "주의" if contra_score >= 35 else "위험",
        "comment": " | ".join(contra_comment),
    }

    # 5. 이해 가능한 범위 (섹터/산업 단순성)
    comp_score = 50
    comp_comment = []
    if sector:
        comp_score += 15
        comp_comment.append(f"명확한 섹터: {sector}")
    if industry:
        comp_score += 15
        comp_comment.append(f"세부 산업: {industry}")
    comp_score = max(0, min(100, comp_score))
    result["circle_of_competence"] = {
        "score": comp_score,
        "status": "우수" if comp_score >= 75 else "양호" if comp_score >= 55 else "주의" if comp_score >= 35 else "위험",
        "comment": " | ".join(comp_comment) if comp_comment else "섹터 정보 없음 - 이해 범위 확인 필요",
    }

    # 6. 가격과 가치 (PER/PBR 기반)
    pv_score = 50
    pv_comment = []
    if pe is not None:
        try:
            pe_val = float(pe)
            if 0 < pe_val < 10:
                pv_score += 30
                pv_comment.append(f"PER {pe_val:.1f} - 저평가, 높은 안전마진")
            elif 0 < pe_val < 20:
                pv_score += 15
                pv_comment.append(f"PER {pe_val:.1f} - 적정 수준")
            elif pe_val > 50:
                pv_score -= 20
                pv_comment.append(f"PER {pe_val:.1f} - 고평가, 신중")
        except (ValueError, TypeError):
            pass
    pb = stock_info.get("pb_ratio")
    if pb is not None:
        try:
            pb_val = float(pb)
            if 0 < pb_val < 1:
                pv_score += 20
                pv_comment.append(f"PBR {pb_val:.1f} - 저평가")
        except (ValueError, TypeError):
            pass
    pv_score = max(0, min(100, pv_score))
    result["price_vs_value"] = {
        "score": pv_score,
        "status": "우수" if pv_score >= 75 else "양호" if pv_score >= 55 else "주의" if pv_score >= 35 else "위험",
        "comment": " | ".join(pv_comment) if pv_comment else "밸류에이션 데이터 부족",
    }

    return result


def get_overall_buffett_score(evaluation: dict) -> dict:
    """원칙 평가를 종합하여 전체 점수 반환"""
    scores = [v["score"] for v in evaluation.values()]
    overall = sum(scores) / len(scores) if scores else 0
    return {
        "overall_score": round(overall, 1),
        "grade": "A" if overall >= 80 else "B" if overall >= 65 else "C" if overall >= 50 else "D" if overall >= 35 else "F",
        "principles": evaluation,
    }


# ── 버핏 TOP 10 추천 ──────────────────────────────────

# 버핏 기준 필터링 임계값 (이 기준 미달 시 TOP 10에서 제외)
BUFFETT_FILTER_THRESHOLDS = {
    "min_roe_pct": 10.0,          # ROE 10% 미만 제외
    "max_debt_to_equity": 150.0,  # 부채비율 150% 초과 제외
    "min_overall_score": 50.0,    # 종합 점수 50점 미만 제외
}


def rank_stocks_by_buffett(stocks_with_eval: list) -> list:
    """
    버핏 6대원칙 평가가 완료된 종목 리스트를 종합 점수 기준으로 정렬.
    입력: [{"symbol", "name", "market", "stock_info", "buffett_eval", "overall"}, ...]
    반환: 필터링+정렬된 리스트 (상위 10개)
    """
    filtered = []
    for item in stocks_with_eval:
        info = item.get("stock_info", {})
        overall = item.get("overall", {})
        score = overall.get("overall_score", 0)

        # 필터링: ROE, 부채비율, 종합점수 기준 미달 시 제외
        roe = info.get("roe")
        if roe is not None:
            try:
                roe_val = float(roe) * 100 if roe < 1 else float(roe)
                if roe_val < BUFFETT_FILTER_THRESHOLDS["min_roe_pct"]:
                    continue
            except (ValueError, TypeError):
                pass

        dte = info.get("debt_to_equity")
        if dte is not None:
            try:
                if float(dte) > BUFFETT_FILTER_THRESHOLDS["max_debt_to_equity"]:
                    continue
            except (ValueError, TypeError):
                pass

        if score < BUFFETT_FILTER_THRESHOLDS["min_overall_score"]:
            continue

        filtered.append(item)

    # 종합 점수 내림차순 정렬
    filtered.sort(key=lambda x: x.get("overall", {}).get("overall_score", 0), reverse=True)
    return filtered[:10]


def generate_buffett_recommendation_reason(stock_info: dict, buffett_eval: dict, overall: dict, rank: int) -> str:
    """
    버핏 6대원칙 평가 결과를 바탕으로 해당 종목 추천 이유를 생성.
    템플릿 기반으로 2-3문장 생성 (AI 호출 없이 빠르게).
    """
    principles = buffett_eval.get("principles", {})
    reasons = []

    # 가장 높은 점수의 원칙 2개를 근거로 사용
    sorted_principles = sorted(
        principles.items(),
        key=lambda x: x[1].get("score", 0),
        reverse=True
    )[:2]

    principle_names = {
        "long_term_value": "장기 가치",
        "economic_moat": "경제적 해자",
        "financial_soundness": "재무 건전성",
        "contrarian": "역발상 투자",
        "circle_of_competence": "이해 가능한 범위",
        "price_vs_value": "가격과 가치",
    }

    for key, p in sorted_principles:
        name = principle_names.get(key, key)
        score = p.get("score", 0)
        comment = p.get("comment", "")
        if score >= 70:
            reasons.append(f"{name}({score}점)에서 특히優秀 - {comment[:60]}")

    grade = overall.get("grade", "-")
    score = overall.get("overall_score", 0)

    if reasons:
        return f"종합 {grade}등급({score}점). " + " / ".join(reasons[:2])
    return f"종합 {grade}등급({score}점). 버핏 6대원칙 충족 종목."


def get_buffett_top10_summary(top10: list) -> dict:
    """TOP 10 종목의 버핏 원칙 평균 점수 요약"""
    if not top10:
        return {"avg_score": 0, "avg_grade": "-", "strongest_principle": "-", "count": 0}

    total = sum(item.get("overall", {}).get("overall_score", 0) for item in top10)
    avg = total / len(top10)

    # 가장 강한 원칙 (평균 기준)
    principle_sums = {}
    for item in top10:
        for k, v in item.get("buffett_eval", {}).get("principles", {}).items():
            principle_sums[k] = principle_sums.get(k, 0) + v.get("score", 0)
    strongest = max(principle_sums.items(), key=lambda x: x[1])[0] if principle_sums else "-"

    return {
        "avg_score": round(avg, 1),
        "avg_grade": "A" if avg >= 80 else "B" if avg >= 65 else "C" if avg >= 50 else "D",
        "strongest_principle": strongest,
        "count": len(top10),
    }

# ── 버핏식 분할 진입 가격대 계산 ─────────────────────

def calculate_buffett_entry_prices(stock_info: dict, current_price: float = None) -> dict:
    """버핏 스타일 3단계 분할 진입 가격대 계산"""
    price = current_price or stock_info.get("current_price") or 0
    if price <= 0:
        return {"error": "현재가 데이터 없음"}

    ma20 = stock_info.get("ma20") or stock_info.get("latest_ma20")
    ma200 = stock_info.get("ma200") or stock_info.get("latest_ma200")
    low_52 = stock_info.get("fifty_two_week_low")
    high_52 = stock_info.get("fifty_two_week_high")

    entry1 = round(price * 0.95, -2)
    entry2_pct = round(price * 0.88, -2)
    entry2_ma = round(ma20, -2) if ma20 and ma20 < price else None
    entry2 = min([e for e in [entry2_pct, entry2_ma] if e and e < price] or [entry2_pct])

    entry3_pct = round(price * 0.80, -2)
    candidates_3 = [entry3_pct]
    if low_52 and low_52 < price:
        candidates_3.append(round(low_52 * 1.02, -2))
    if ma200 and ma200 < price:
        candidates_3.append(round(ma200, -2))
    entry3 = min(candidates_3)

    stop_loss = round(entry3 * 0.90, -2)
    target = round(price * 1.25, -2)

    position_52 = "중간"
    if high_52 and low_52 and high_52 > low_52:
        pos = (price - low_52) / (high_52 - low_52) * 100
        if pos < 30:
            position_52 = "저점권 (공포 구간)"
        elif pos > 70:
            position_52 = "고점권 (탐욕 구간)"

    return {
        "current_price": price,
        "position_52": position_52,
        "entries": [
            {"stage": "1차 진입", "price": entry1, "weight": "30%",
             "desc": f"현재가 -5% ({price - entry1:,.0f}원 하락) - 단기 조정 시 소량 진입"},
            {"stage": "2차 진입", "price": entry2, "weight": "30%",
             "desc": f"현재가 -12% 또는 지지선 - 조정 본격화 시 추가 진입"},
            {"stage": "3차 진입", "price": entry3, "weight": "40%",
             "desc": f"현재가 -20% 또는 52주 저점 - 공포 구간 역발상 진입 (최대 비중)"},
        ],
        "stop_loss": stop_loss,
        "target": target,
        "reference_lines": {
            "ma20": round(ma20, -2) if ma20 else None,
            "ma200": round(ma200, -2) if ma200 else None,
            "low_52": round(low_52, -2) if low_52 else None,
            "high_52": round(high_52, -2) if high_52 else None,
        },
    }
