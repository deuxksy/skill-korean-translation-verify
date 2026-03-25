# 한국어 번역 검증 스크립트

GL.iNet 라우터 펌웨어 한국어 번역의 품질을 Gemma-3-27b-it API로 자동 검증합니다.

## 설치

```bash
# 의존성 설치 (uv 사용)
uv sync
```

## 빠른 시작

```bash
# API 키 설정
export GEMMA_API_KEY="your_api_key_here"

# 단일 파일 검증
uv run python scripts/verify_translation.py --file docs/ko/docs/user_guide/gl-x300b/index.md

# 배치 검증
uv run python scripts/verify_translation.py --dir . --output results.json
```

## 상세

검증 기준, 사용 예시, API 설정 등 모든 상세 내용은 **[SKILL.md](SKILL.md)** 를 참조하세요.
