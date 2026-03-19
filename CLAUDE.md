# SafeGuard

5~50인 중소사업장 AI 산재 예방 플랫폼.
제5회 고용노동 공공데이터·AI 활용 공모전 출품작 (제품·서비스 개발).

## 구조

- `backend/` — FastAPI (Python 3.12), ML 서빙, RAG 파이프라인
- `web/` — SvelteKit 2 + TailwindCSS 4
- `mobile/` — Flutter

## 스택

- DB: PostgreSQL 17 + pgvector
- Analytics: DuckDB (in-process)
- ML: XGBoost (사고유형 분류)
- LLM: OpenAI gpt-5.4-mini (RAG)
- Embedding: text-embedding-3-large

## 명령어

```bash
# 백엔드
cd backend && pip install -e ".[dev]" && uvicorn app.main:app --reload

# 웹
cd web && pnpm dev

# 전체 (Docker)
docker compose up
```

## 공공데이터 출처

- 안전보건공단: 산재 마이크로데이터, 재해사례 API, 안전보건법령 API
- 고용노동부: 산업재해현황 통계
- 근로복지공단: 산재보험 가입 사업장 API (국가중점데이터)
- 고용정보원: 워크넷 직업정보 API (주관기관 데이터 → 가점 +2)

## 규칙

- 에러 메시지: 소문자 시작, 마침표 없음
- `as` 타입 단언 금지
- 불필요한 주석/코드 금지 (KISS)
- Python: ruff로 린트
- TypeScript: 공식 문서 기반 올바른 타입 사용
