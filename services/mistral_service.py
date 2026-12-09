"""
mistral_service.py - Mistral AI 실제 API 연동 서비스 모듈 (2단계)

역할:
  - Mistral API를 호출하여 종목 분석, 뉴스 요약, 추천 근거 생성
  - 구조화 JSON 응답 유도
  - API 키가 없거나 호출 실패 시 목업 데이터로 폴백

사용법:
  1. .env 파일에 MISTRAL_API_KEY="your-key" 설정
  2. 이 모듈의 함수들이 자동으로 실제 API 호출
"""

import json
import re
from typing import Optional

import requests

from config import MISTRAL_API_KEY, MISTRAL_MODEL, is_api_key_configured
from services import mock_data
from services.buffett_principles import (
    BUFFETT_AI_SYSTEM_CONTEXT,
    get_buffett_prompt_section,
    evaluate_buffett_principles,
    get_overall_buffett_score,
)

API_URL = "https://api.mistral.ai/v1/chat/completions"


def _call_mistral(prompt: str, system: str = "", max_retries: int = 2) -> str:
    """
    Mistral Chat Completions API를 직접 호출합니다. (재시도 포함)
    반환: AI 응답 텍스트
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    last_err = None
    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(
                API_URL,
                headers={
                    "Authorization": f"Bearer {MISTRAL_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": MISTRAL_MODEL,
                    "messages": messages,
                },
                timeout=60,  # 30초 -> 60초로 연장
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            last_err = e
            if attempt < max_retries:
                import time
                time.sleep(2 * (attempt + 1))  # 재시도 전 대기
    raise last_err


def _parse_json_response(text: str) -> dict:
    """AI 응답에서 JSON 부분 추출 및 파싱"""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        text = text[start:end + 1]
    return json.loads(text)


def translate_to_korean(texts: list) -> list:
    """
    영어 텍스트 리스트를 Mistral AI로 한국어로 번역합니다.
    API 키 없거나 실패 시 원문 그대로 반환.
    """
    if not texts:
        return texts
    if not is_api_key_configured():
        return texts

    try:
        joined = "\n".join([f"{i+1}. {t}" for i, t in enumerate(texts)])
        prompt = f"""다음 영어 뉴스 제목/요약을 자연스러운 한국어로 번역하세요.
각 항목 번호를 유지한 채 번역문만 반환하세요. (설명 없이, 오직 한국어 번역문만)

{joined}
"""
        result_text = _call_mistral(prompt, system="당신은 전문 번역가입니다. 영어를 오직 한국어로만 번역합니다. 다른 언어 절대 금지.")
        lines = [l.strip() for l in result_text.split("\n") if l.strip()]
        translated = []
        for line in lines:
            line = re.sub(r'^\d+\.\s*', '', line)
            translated.append(line)
        if len(translated) >= len(texts):
            return translated[:len(texts)]
        return texts
    except Exception:
        return texts


def analyze_stock(symbol: str, name: str, market_data: Optional[dict] = None,
                  news_items: Optional[list] = None) -> dict:
    """
    종목 진입 판단 분석을 Mistral AI로 수행합니다.
    
    실제 구현:
      - 시세/재무 데이터 + 최근 뉴스를 컨텍스트로 전달
      - JSON 형식 응답 요청
    
    API 키 없으면 목업 반환.
    """
    if not is_api_key_configured():
        return mock_data.get_stock_analysis(symbol, name)

    try:
        # 컨텍스트 구성 (시세 + 재무제표 핵심 + 뉴스)
        context_parts = [f"종목: {name} ({symbol})"]
        if market_data:
            info = market_data.get("info", {})
            context_parts.append(
                f"기본지표: 현재가={info.get('current_price')}, 등락={info.get('change_pct')}%, "
                f"PER={info.get('pe_ratio')}, ROE={info.get('roe')}, 부채비율={info.get('debt_to_equity')}, "
                f"시총={info.get('market_cap')}, 섹터={info.get('sector')}"
            )
            ph = market_data.get("price_history")
            if ph:
                context_parts.append(
                    f"시세: 최근종가={ph.get('latest_close')}, MA20={ph.get('latest_ma20')}, "
                    f"MA200={ph.get('latest_ma200')}, 데이터={ph.get('data_points')}일"
                )
            # 재무제표 핵심 추출 (분기 손익계산서에서 매출/영업이익/순이익)
            fin = market_data.get("financials")
            if fin:
                fin_summary = _summarize_financials(fin)
                if fin_summary:
                    context_parts.append(f"재무제표 분석: {fin_summary}")
        if news_items:
            news_text = "\n".join([f"- {n.get('title', '')}" for n in news_items[:10]])
            context_parts.append(f"최근 뉴스 ({len(news_items)}건):\n{news_text}")

        prompt = f"""당신은 워렌 버핏의 투자 철학을 따르는 한국 증시 투자 전문가입니다. 다음 종목의 시세, 재무제표(매출/영업이익/순이익/부채), 최근 뉴스를 종합 분석하여 진입 판단을 반드시 한국어 JSON 형식으로만 반환하세요.
중요: 모든 텍스트 값은 오직 한국어, 숫자, 기본기호만 사용. 다른 언어 절대 금지.

{chr(10).join(context_parts)}

{get_buffett_prompt_section()}

재무제표 분석 시 중점 판단:
- 장기 성장성: 최근 4분기/연간 매출·영업이익·순이익 추이 (10년 관점의収익성)
- 경제적 해자: ROE 지속성,営業마진 안정성, 브랜드/진입장벽 관련 뉴스
- 재무 건전성: 부채비율 50% 이하 여부, 이자보상배율, 잉여현금흐름
- 역발상 관점: 현재 시장 심리와 주가 위치 (52주 고저 대비)

반환 형식 (반드시 이 JSON 구조, 모든 값 한국어로만):
{{
  "signal": "분할 매수 유리 / 관망 / 신중 접근 중 하나",
  "confidence": 0-100 사이 숫자,
  "reasons": ["근거1", "근거2", "근거3"],
  "risks": ["리스크1", "리스크2"],
  "strategy": "분할 접근 전략을 한국어 1-2문장으로 설명 (장기 보유 관점 포함)",
  "buffett_view": "워렌 버핏의 입장에서 이 종목에 대해 어떻게 생각하는지 3-4문장으로 서술. 해자, 장기収益성, 재무건전성, 적정가격 관점에서 버핏이라면 매수/관망/피할 것인지 구체적으로 minste",
  "buffett_score": {{
    "long_term_value": 0-100,
    "economic_moat": 0-100,
    "financial_soundness": 0-100,
    "contrarian": 0-100,
    "comment": "버핏 원칙 종합 코멘트 1-2문장"
  }}
}}
"""

        result_text = _call_mistral(prompt, system=BUFFETT_AI_SYSTEM_CONTEXT + " JSON 형식 외 어떤 말도 하지 마세요. 태국어, 일본어 등 다른 언어 절대 금지.")
        result = _parse_json_response(result_text)
        result = _sanitize_korean_text(result)
        result["symbol"] = symbol
        result["name"] = name
        result["signal_color"] = {"분할 매수 유리": "green", "관망": "yellow", "신중 접근": "red"}.get(result.get("signal", ""), "gray")
        # 데이터 기반 버핏 원칙 평가 추가 (AI 응답과 병합)
        if market_data:
            info = market_data.get("info", {})
            fin = market_data.get("financials")
            buffett_eval = evaluate_buffett_principles(info, fin)
            result["buffett_evaluation"] = get_overall_buffett_score(buffett_eval)
        from datetime import datetime
        result["fetched_at"] = datetime.now().isoformat()
        return result

    except Exception:
        # 실패 시 목업 폴백
        return mock_data.get_stock_analysis(symbol, name)


def _sanitize_korean_text(data):
    """AI 응답에서 한국어/영문/숫자/기본기호 외 문자 제거 (태국어 등 비정상 문자 필터)"""
    import re
    def clean(s):
        if not isinstance(s, str):
            return s
        return re.sub(r'[^가-힣a-zA-Z0-9\s.,()%:;/+\-~₩원]', '', s)
    if isinstance(data, dict):
        return {k: _sanitize_korean_text(v) for k, v in data.items()}
    if isinstance(data, list):
        return [_sanitize_korean_text(v) for v in data]
    return clean(data)


def _summarize_financials(financials: dict) -> str:
    """
    재무제표 데이터에서 핵심 지표를 텍스트로 요약.
    구조: {지표명: {날짜: 값}} (orient='index')
    """
    parts = []

    def _fmt(v):
        """큰 숫자를 조/억 단위로 포맷"""
        if v is None:
            return "N/A"
        av = abs(v)
        if av >= 1e12:
            return f"{v/1e12:.2f}조"
        elif av >= 1e8:
            return f"{v/1e8:.1f}억"
        return f"{v:,.0f}"

    def _get_series(data: dict, keywords: list, max_items: int = 4) -> list:
        """키워드에 맞는 지표의 최근 값들 추출"""
        for key in data:
            if any(kw.lower() in str(key).lower() for kw in keywords):
                series = data[key]
                if isinstance(series, dict):
                    vals = list(series.values())[:max_items]
                    return [v for v in vals if v is not None]
        return []

    q = financials.get("quarterly", {})
    if q:
        revs = _get_series(q, ["Total Revenue", "Operating Revenue"])
        if revs:
            parts.append(f"분기 매출 추이: {', '.join(_fmt(v) for v in revs)}")
        ops = _get_series(q, ["Total Operating Income", "Operating Income", "EBIT"])
        if ops:
            parts.append(f"분기 영업이익 추이: {', '.join(_fmt(v) for v in ops)}")
        nets = _get_series(q, ["Net Income From Continuing", "Net Income Common", "Diluted NI"])
        if nets:
            parts.append(f"분기 순이익 추이: {', '.join(_fmt(v) for v in nets)}")

    qb = financials.get("quarterly_balance", {})
    if qb:
        debts = _get_series(qb, ["Total Debt", "Long Term Debt"], max_items=2)
        eqs = _get_series(qb, ["Stockholders Equity", "Total Equity"], max_items=2)
        if debts and eqs:
            ratio = debts[0] / eqs[0] * 100 if eqs[0] else 0
            parts.append(f"최근 부채 {_fmt(debts[0])}, 자본 {_fmt(eqs[0])}, 부채비율 {ratio:.1f}%")

    qc = financials.get("quarterly_cashflow", {})
    if qc:
        ocf = _get_series(qc, ["Operating Cash Flow", "Cash Flow From Continuing Operating"], max_items=2)
        if ocf:
            parts.append(f"영업현금흐름: {', '.join(_fmt(v) for v in ocf)}")

    return " | ".join(parts) if parts else ""


def summarize_news(news_items: list) -> dict:
    """
    뉴스 리스트를 Mistral AI로 요약합니다.
    """
    if not is_api_key_configured() or not news_items:
        from services import news_service
        return news_service.get_briefing()

    try:
        news_text = "\n".join([f"- {n.get('title', '')}: {n.get('summary', '')[:100]}" for n in news_items[:10]])
        prompt = f"""다음 뉴스들을 3줄 이내로 핵심만 요약하세요:

{news_text}

JSON 형식으로 반환:
{{"summary": "요약 내용", "sentiment": "긍정적/부정적/중립적", "key_topics": ["토픽1", "토픽2"]}}
"""
        result_text = _call_mistral(prompt)
        return _parse_json_response(result_text)
    except Exception:
        from services import news_service
        return news_service.get_briefing()


def get_recommendation_rationale(stocks: list, market: str) -> str:
    """
    추천 종목 리스트에 대한 선정 근거를 AI가 생성합니다.
    버핏의 4대 원칙(장기 가치, 경제적 해자, 재무 건전성, 역발상)을 반영합니다.
    """
    if not is_api_key_configured():
        if market == "domestic":
            return "국내: 재무 건전성(낮은 부채비율, 높은 ROE)과 경제적 해자가 확인된 반도체·2차전지 중심 선정. 장기 보유 관점의 우량주 위주."
        return "해외: AI 반도체·빅테크 중심, 경제적 해자(브랜드·네트워크 효과)가 확실한 기업 위주로 선정."

    try:
        stock_text = "\n".join([f"- {s.get('name', '')} ({s.get('symbol', '')}): ROE {s.get('roe', 'N/A')}, PER {s.get('per', 'N/A')}" for s in stocks[:5]])
        prompt = f"""다음 {market} 종목들을 워렌 버핏의 투자 원칙에 따라 왜 추천하는지 2문장으로 한국어로 설명하세요.
장기 가치 투자, 경제적 해자(경쟁우위), 재무 건전성(부채/현금흐름), 역발상 관점 중 해당하는 Принципы을 언급하세요.

{stock_text}"""
        return _sanitize_korean_text(_call_mistral(prompt, system="당신은 워렌 버핏의 투자 철학을 따르는 한국어 investering 전문가입니다. 한국어로만 답하세요.")).strip()
    except Exception:
        return "AI 분석 실패 - 버핏 원칙 기반 기본 근거 사용"


# ── 섹터 전망 분석 ────────────────────────────────────

SECTOR_KEYWORDS = {
    "반도체": ["반도체", "삼성전자", "SK하이닉스", "HBM", "파운드리"],
    "2차전지": ["2차전지", "배터리", "LG에너지솔루션", "에코프로", "양극재"],
    "바이오/제약": ["바이오", "제약", "임상", "신약", "셀트리온"],
    "AI/테크": ["AI", "인공지능", "챗GPT", "네이버", "카카오", "클라우드"],
    "금융": ["은행", "금융", "금리", "한국은행", "대출"],
    "조선/방산": ["조선", "방산", "한화", "HD현대중공업", "방위산업"],
    "자동차/로봇": ["자동차", "현대차", "기아", "로봇", "자율주행"],
    "해외증시": ["나스닥", "S&P500", "연준", "FOMC", "미국증시", "엔비디아"],
}


def analyze_sector_outlook(sector_news: dict) -> dict:
    """
    섹터별 뉴스 모음을 Mistral AI가 분석하여 전망을 정리합니다.
    
    입력: {"반도체": [{"title": ..., "summary": ...}, ...], "2차전지": [...], ...}
    출력: {
        "sectors": [
            {"name": "반도체", "outlook": "긍정적/부정적/중립적", "score": 0-100,
             "summary": "2-3문장 요약", "key_points": ["포인트1", "포인트2"], "news_count": 5}
        ],
        "overall": "전체 시장 전망 요약",
        "hot_sector": "가장 전망 좋은 섹터",
        "cold_sector": "가장 전망 나쁜 섹터",
    }
    """
    if not is_api_key_configured():
        return _fallback_sector_outlook(sector_news)

    try:
        # 섹터별 뉴스 텍스트 구성 (전체 건수 사용 - AI가 많이 볼수록 정확)
        parts = []
        for sector, news_list in sector_news.items():
            if not news_list:
                continue
            # 섹터당 최대 25건까지 모두 포함
            news_text = "\n".join([f"  - {n.get('title', '')}" for n in news_list[:25]])
            parts.append(f"[{sector}] ({len(news_list)}건)\n{news_text}")

        all_news = "\n\n".join(parts)

        prompt = f"""당신은 증권사 리서치 애널리스트입니다. 아래는 오늘 수집된 섹터별 뉴스입니다.
각 섹터의 단기 전망을 분석하여 JSON으로 반환하세요.

{all_news}

반환 형식 (반드시 이 JSON 구조):
{{
  "sectors": [
    {{
      "name": "섹터명",
      "outlook": "긍정적/중립적/부정적 중 하나",
      "score": 0-100 (긍정적일수록 높음),
      "summary": "이 섹터 전망을 2-3문장으로 요약",
      "key_points": ["핵심 포인트1", "핵심 포인트2"]
    }}
  ],
  "overall": "오늘 전체 증시 전망 2문장 요약",
  "hot_sector": "가장 전망 좋은 섹터명",
  "cold_sector": "가장 주의할 섹터명"
}}
"""
        result_text = _call_mistral(prompt, system="당신은 한국 증시 전문 애널리스트입니다. JSON 형식, 한국어로만 응답하세요.")
        result = _parse_json_response(result_text)
        result = _sanitize_korean_text(result)

        # news_count 추가
        for s in result.get("sectors", []):
            s["news_count"] = len(sector_news.get(s["name"], []))

        from datetime import datetime
        result["fetched_at"] = datetime.now().isoformat()
        return result

    except Exception:
        return _fallback_sector_outlook(sector_news)


def _fallback_sector_outlook(sector_news: dict) -> dict:
    """AI 실패 시 뉴스 개수 기반 단순 폴백"""
    from datetime import datetime
    sectors = []
    for name, news_list in sector_news.items():
        count = len(news_list)
        score = min(50 + count * 5, 90) if count > 0 else 30
        outlook = "긍정적" if score >= 65 else "중립적" if score >= 40 else "부정적"
        sectors.append({
            "name": name,
            "outlook": outlook,
            "score": score,
            "summary": f"관련 뉴스 {count}건 수집됨",
            "key_points": [n.get("title", "")[:50] for n in news_list[:2]],
            "news_count": count,
        })
    sectors.sort(key=lambda x: x["score"], reverse=True)
    return {
        "sectors": sectors,
        "overall": "AI 분석 비활성화 - 뉴스 건수 기반 단순 추정",
        "hot_sector": sectors[0]["name"] if sectors else "",
        "cold_sector": sectors[-1]["name"] if sectors else "",
        "fetched_at": datetime.now().isoformat(),
    }


# ── AI 주간 리포트 (6번 기능) ─────────────────────────

def generate_weekly_buffett_report(market_briefing: dict, sector_analysis: dict, top10_summary: dict = None) -> str:
    """이번 주 시장을 버핏 관점에서 AI가 자동 리포트 생성"""
    if not is_api_key_configured():
        return ("📝 AI 리포트 비활성화 (API 키 없음). "
                "이번 주 시장은 해자優良 종목 중심의 장기 투자 관점을 유지하세요. "
                "공포 구간에서 분할 매수 준비를 권장합니다.")

    try:
        # 시황 요약 텍스트 구성
        indices = market_briefing.get("indices", [])
        index_text = ", ".join([f"{i.get('name', '')} {i.get('change_pct', 0):+.2f}%" for i in indices[:6]])

        overseas = market_briefing.get("overseas", [])[:3]
        news_text = "\n".join([f"- {n.get('headline', '')[:80]}" for n in overseas])

        sectors = sector_analysis.get("sectors", [])[:5]
        sector_text = "\n".join([f"- {s.get('name', '')}: {s.get('outlook', '')} ({s.get('score', 0)}점)" for s in sectors])

        hot = sector_analysis.get("hot_sector", "")
        overall = sector_analysis.get("overall", "")

        prompt = f"""당신은 워렌 버핏의 투자 철학을 따르는 수석 애널리스트입니다. 이번 주 시장을 버핏 관점에서 5-7문장으로総평해주세요.

[이번 주 지수 동향]
{index_text}

[주요 해외 뉴스]
{news_text}

[섹터 전망]
{sector_text}

유망 섹터: {hot}
종합 전망: {overall}

버핏 6대원칙(장기가치/해자/재무건전성/역발상/이해범위/가격가치)을 기준으로 이번 주 시장을 평가하고,
투자자가 이번 주에 취해야 할 태도를 조언해주세요. '공포에 매수' 등 버핏 특유의 표현을 사용해도 좋습니다.
한국어로만 작성하세요.
"""
        return _sanitize_korean_text(_call_mistral(prompt, system=BUFFETT_AI_SYSTEM_CONTEXT)).strip()
    except Exception as e:
        return f"리포트 생성 실패: {str(e)[:100]}"
