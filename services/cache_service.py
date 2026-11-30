"""
cache_service.py - 날짜별/항목별 캐시 관리 모듈

역할:
  - 같은 날 이미 내려받은 데이터를 중복 호출하지 않고 로컬 파일에서 재사용
  - 저장 시 fetched_at 타임스탬프 기록
  - API 호출 제한(429)이나 일시 오류 발생 시 직전 캐시 데이터로 폴백(Fallback)

동작 흐름:
  1. get_cached(key): 오늘 날짜의 캐시 파일이 있으면 반환
  2. 없으면 None 반환 → 호출자는 새로 데이터를 가져와서 set_cached(key, data)로 저장
  3. 오류 발생 시 get_fallback(key): 어제 이전의 가장 최근 캐시 반환
"""

import json
from datetime import datetime, date
from pathlib import Path
from typing import Any, Optional

from config import CACHE_DIR


def _cache_file(key: str, day: Optional[date] = None) -> Path:
    """캐시 파일 경로 생성 (예: data/cache/2026-11-30_market_briefing.json)"""
    day = day or date.today()
    safe_key = key.replace("/", "_").replace("\\", "_")
    return CACHE_DIR / f"{day.isoformat()}_{safe_key}.json"


def get_cached(key: str) -> Optional[dict]:
    """
    오늘 날짜의 캐시 데이터를 반환합니다.
    없거나 파싱 실패 시 None 반환.
    """
    file = _cache_file(key)
    if not file.exists():
        return None
    try:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except (json.JSONDecodeError, OSError):
        return None


def set_cached(key: str, data: Any) -> Path:
    """
    데이터를 오늘 날짜 캐시 파일로 저장합니다.
    데이터에 fetched_at이 없으면 현재 시각을 자동 추가합니다.
    """
    if isinstance(data, dict) and "fetched_at" not in data:
        data["fetched_at"] = datetime.now().isoformat()
    file = _cache_file(key)
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    return file


def get_fallback(key: str) -> Optional[dict]:
    """
    오늘 캐시가 없을 때, 과거 가장 최근 캐시를 찾아 반환합니다 (폴백용).
    """
    safe_key = key.replace("/", "_").replace("\\", "_")
    pattern = f"*_{safe_key}.json"
    files = sorted(CACHE_DIR.glob(pattern), reverse=True)
    for file in files:
        try:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            continue
    return None


def get_or_fetch(key: str, fetch_func, *args, **kwargs) -> tuple[Any, bool]:
    """
    캐시 우선 조회 후, 없으면 fetch_func로 새로 가져와 저장합니다.
    반환: (데이터, 캐시에서 가져왔는지 여부)
    오류 발생 시 폴백 캐시를 반환합니다.
    """
    cached = get_cached(key)
    if cached is not None:
        return cached, True

    try:
        data = fetch_func(*args, **kwargs)
        set_cached(key, data)
        return data, False
    except Exception:
        fallback = get_fallback(key)
        if fallback is not None:
            return fallback, True
        raise
