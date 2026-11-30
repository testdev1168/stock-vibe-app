"""
news_service.py - 실제 뉴스 데이터 수집 모듈 (2단계)

역할:
  - Google News RSS, Yahoo Finance RSS를 통해 실제 뉴스 수집
  - 종목별 뉴스 검색 지원
  - 수집 실패 시 빈 리스트 반환 (호출자가 목업으로 폴백)

사용 소스:
  - Google News RSS (한국어): 키워드 검색 기반
  - Yahoo Finance RSS: 해외/국내 증시 뉴스
"""

import requests
import feedparser
from datetime import datetime
from urllib.parse import quote
from typing import Optional

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _fetch_rss(url: str, timeout: int = 10) -> list:
    """RSS 피드를 가져와서 기사 리스트로 변환"""
    try:
        resp = requests.get(url, timeout=timeout, headers=HEADERS)
        if resp.status_code != 200:
            return []
        feed = feedparser.parse(resp.content)
        items = []
        for entry in feed.entries:
            items.append({
                "title": entry.get("title", ""),
                "summary": entry.get("summary", entry.get("description", "")),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "source": entry.get("source", {}).get("title", "") if hasattr(entry.get("source", {}), "get") else str(entry.get("source", "")),
            })
        return items
    except Exception:
        return []


def get_market_news(keyword: str = "한국 증시 코스피", max_items: int = 10) -> list:
    """
    Google News RSS에서 키워드 관련 뉴스를 가져옵니다.
    """
    query = quote(keyword)
    url = f"https://news.google.com/rss/search?q={query}&hl=ko&gl=KR&ceid=KR:ko"
    items = _fetch_rss(url)
    return items[:max_items]


def get_stock_news(stock_name: str, max_items: int = 10) -> list:
    """
    특정 종목 관련 뉴스를 Google News에서 검색합니다.
    """
    return get_market_news(keyword=stock_name, max_items=max_items)


def get_overseas_news(max_items: int = 10) -> list:
    """
    Yahoo Finance RSS에서 해외 증시 뉴스를 가져옵니다.
    """
    url = "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^KS11,^IXIC&region=US&lang=en-US"
    items = _fetch_rss(url)
    return items[:max_items]


def get_briefing() -> dict:
    """
    시황 브리핑용 뉴스 종합: 해외 뉴스(한국어 번역) + 국내 뉴스
    반환 형식은 목업과 동일하게 맞춤
    """
    from services import mistral_service

    overseas_raw = get_overseas_news(max_items=5)
    domestic_raw = get_market_news(keyword="코스피 증시 시황", max_items=8)

    # 해외 뉴스 한국어 번역 (Mistral API 키 있을 때만, 실패 시 원문)
    if overseas_raw:
        titles = [item["title"] for item in overseas_raw]
        summaries = [item["summary"][:150] if item["summary"] else "" for item in overseas_raw]
        translated_titles = mistral_service.translate_to_korean(titles)
        translated_summaries = mistral_service.translate_to_korean(summaries)
    else:
        translated_titles = []
        translated_summaries = []

    return {
        "fetched_at": datetime.now().isoformat(),
        "session": "실시간 뉴스 브리핑 (해외 뉴스 한국어 번역)",
        "overseas": [
            {
                "market": "해외 증시",
                "change": "",
                "headline": translated_titles[i] if i < len(translated_titles) else item["title"],
                "summary": translated_summaries[i] if i < len(translated_summaries) and translated_summaries[i] else (item["summary"][:200] if item["summary"] else ""),
                "original_title": item["title"],
                "source": item.get("source", ""),
            }
            for i, item in enumerate(overseas_raw)
        ],
        "domestic": [
            {
                "headline": item["title"],
                "summary": item["summary"][:200] if item["summary"] else "",
                "impact": "중립적",
                "source": item.get("source", ""),
            }
            for item in domestic_raw
        ],
    }


# ── 섹터별 뉴스 수집 ──────────────────────────────────

SECTOR_KEYWORDS = {
    "반도체": "반도체 삼성전자 SK하이닉스 HBM",
    "2차전지": "2차전지 배터리 LG에너지솔루션 에코프로",
    "바이오/제약": "바이오 제약 임상 신약 셀트리온",
    "AI/플랫폼": "AI 인공지능 네이버 카카오 클라우드",
    "금융": "은행 금융 금리 한국은행 기준금리",
    "조선/방산": "조선 방산 한화 현대중공업 방위산업",
    "자동차": "자동차 현대차 기아 전기차 자율주행",
    "해외/AI": "나스닥 엔비디아 AI 반도체 미국증시 연준",
}


def get_sector_news(max_per_sector: int = 4) -> dict:
    """
    섹터별로 관련 뉴스를 Google News에서 수집합니다.
    반환: {"반도체": [{title, summary, ...}], ...}
    """
    result = {}
    for sector, keyword in SECTOR_KEYWORDS.items():
        items = get_market_news(keyword=keyword, max_items=max_per_sector)
        result[sector] = items
    return result
