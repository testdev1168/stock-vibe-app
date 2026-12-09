"""
config.py - 프로젝트 전역 설정 관리 모듈

역할:
  - 환경변수(.env)에서 Mistral API 키 등을 로드
  - 프로젝트 경로(data/, services/ 등) 정의
  - 앱 전역에서 사용하는 기본 설정값 관리

초보자용 흐름 설명:
  1. 앱이 시작되면 이 파일이 가장 먼저 실행됩니다.
  2. .env 파일에서 환경변수를 읽어옵니다.
  3. BASE_DIR(프로젝트 루트 경로)을 기준으로 모든 하위 경로를 만듭니다.
  4. 다른 모듈에서 `from config import ...`로 설정을 가져다 씁니다.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# .env 파일 로드 (있으면 환경변수로 등록)
load_dotenv()

# 프로젝트 루트 경로 (이 파일이 있는 폴더)
BASE_DIR = Path(__file__).resolve().parent

# 데이터 저장 경로
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"
WATCHLIST_DIR = DATA_DIR / "watchlist"

# 경로가 없으면 자동 생성
CACHE_DIR.mkdir(parents=True, exist_ok=True)
WATCHLIST_DIR.mkdir(parents=True, exist_ok=True)

# 환경변수에서 값 읽기
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest")

# 앱 기본 설정
APP_TITLE = "주식 분석 대시보드"
APP_ICON = "📈"

# 캐시 유효 시간 (초) - 같은 날 데이터를 재사용하기 위한 기준
CACHE_TTL_SECONDS = 60 * 60 * 24  # 24시간

# 당일 브리핑 기준 시간 (오전 11시)
BRIEFING_CUTOFF_HOUR = 11


def is_api_key_configured() -> bool:
    """Mistral API 키가 설정되어 있는지 확인"""
    return bool(MISTRAL_API_KEY and MISTRAL_API_KEY.strip())

# yfinance 404 오류 로그 숨기기 (존재하지 않는 티커 등)
import logging
logging.getLogger('yfinance').setLevel(logging.CRITICAL)
