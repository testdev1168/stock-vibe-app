"""
services 패키지 - 데이터 수집, AI 분석, 캐시 관리 등 비즈니스 로직을 담당하는 모듈 모음

구성:
  - mock_data.py: 1단계 목업 데이터 (실제 API 연결 전 테스트용)
  - cache_service.py: 날짜별/항목별 캐시 저장 및 재사용
  - mistral_service.py: Mistral AI 분석/요약 (현재는 목업, 추후 실제 API 연동)
  - data_service.py: 시세/재무/뉴스 데이터 수집 (현재는 목업)
"""
