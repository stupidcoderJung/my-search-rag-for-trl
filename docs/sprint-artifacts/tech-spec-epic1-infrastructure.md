# Tech-Spec: Epic 1 - 프로젝트 기반 설정 및 인프라 구축

**Created:** 2025-12-02
**Status:** Ready for Development

## Overview

### Problem Statement

현재 serving_exam 프로젝트는 강력한 RAG 프록시 서버(rag_proxy_server.py)와 완벽한 문서화를 보유하고 있지만, 체계적인 프로젝트 구조와 개발 환경 설정이 부족합니다. Epic 1은 개발자가 `uv sync` 한 번으로 완전한 개발 환경을 구축하고 모든 실험을 재현할 수 있는 기반을 마련하는 것을 목표로 합니다.

### Solution

기존의 rag_proxy_server.py를 표준화된 src/ 구조로 재구성하고, 아키텍처 문서에 정의된 설정 관리, 로깅, 모니터링 시스템을 구현합니다. 이를 통해 입문자 친화적인 개발 환경과 재현 가능한 실험 기반을 제공합니다.

### Scope (In/Out)

**In Scope:**
- 프로젝트 구조 표준화 (src/, config/, data/, models/, results/, logs/)
- 설정 관리 시스템 구현 (ConfigManager)
- 구조화된 로깅 시스템 (structlog)
- 개발 환경 자동화 스크립트
- 기존 rag_proxy_server.py 기능 보존

**Out of Scope:**
- 새로운 ML 모델 학습 기능
- DPO 실험 프레임워크 (Epic 2)
- 성능 평가 시스템 (Epic 4)
- OpenAI API 호환 서비스 (Epic 6)

## Context for Development

### Codebase Patterns

**현재 상태:**
- rag_proxy_server.py: 637줄의 단일 파일에 모든 기능 집중
- main.py: 기본 Hello World만 구현
- pyproject.toml: 최소한의 의존성만 명시
- uv.lock: 완전한 ML 스택 포함 (torch, transformers, fastapi 등)

**개선할 패턴:**
- 단일 책임 원칙: 기능별 모듈 분리
- 의존성 주입: 설정 관리자 통한 의존성 해결
- 구조화된 로깅: 컴포넌트별 로그 분리
- 표준화된 에러 핸들링

### Files to Reference

**기존 파일:**
- rag_proxy_server.py: RAG 프록시 핵심 로직
- pyproject.toml: 프로젝트 메타데이터
- uv.lock: 의존성 정보
- docs/architecture.md: 아키텍처 가이드

**새로 생성할 파일:**
- src/main.py: 새로운 진입점
- src/api/server.py: FastAPI 서버
- src/utils/config.py: 설정 관리자
- src/utils/logging.py: 로깅 유틸리티
- config/base.yaml: 기본 설정
- scripts/setup.sh: 환경 설정 스크립트

### Technical Decisions

1. **uv 기반 패키지 관리**: 재현성 보장을 위해 uv.lock 유지
2. **structlog 기반 로깅**: 구조화된 로그와 JSON 출력 지원
3. **YAML 계층적 설정**: 환경별 오버라이드 지원
4. **FastAPI lifespan 이벤트**: startup/shutdown 이벤트 현대화
5. **Pydantic 설정 검증**: 타입 안전한 설정 관리

## Implementation Plan

### Tasks

- [ ] Task 1: 프로젝트 구조 표준화
- [ ] Task 2: 설정 관리 시스템 구현
- [ ] Task 3: 로깅 인프라 구축
- [ ] Task 4: RAG 서버 모듈화
- [ ] Task 5: 개발 환경 자동화
- [ ] Task 6: 테스트 및 검증

### Acceptance Criteria

- [ ] AC 1: Given 개발자가 `uv sync` 실행, When 프로젝트 루트에서, Then 모든 의존성 설치 완료
- [ ] AC 2: Given `src/` 디렉토리 구조, When 개발자가 코드 탐색, Then 모듈별 명확한 분리 확인
- [ ] AC 3: Given config/base.yaml 설정, When 애플리케이션 시작, Then ConfigManager가 계층적 설정 로드
- [ ] AC 4: Given 애플리케이션 실행, When 로그 생성, Then 구조화된 JSON 형식으로 logs/ 디렉토리에 저장
- [ ] AC 5: Given scripts/setup.sh 실행, When 개발 환경 설정, Then data/, models/, results/ 디렉토리 생성
- [ ] AC 6: Given 기존 rag_proxy_server.py 기능, When 새로운 구조로 실행, Then 동일한 RAG 기능 보존

## Additional Context

### Dependencies

**필수 의존성 (이미 uv.lock에 포함):**
- fastapi: API 서버
- httpx: 비동기 HTTP 클라이언트
- transformers: Hugging Face 모델
- torch: 딥러닝 프레임워크
- pydantic: 데이터 검증
- structlog: 구조화된 로깅
- pyyaml: YAML 설정 파일

**새로 추가할 의존성:**
- rich: 예쁜 터미널 출력
- click: CLI 인터페이스

### Testing Strategy

**단위 테스트:**
- ConfigManager 설정 로드 테스트
- 로깅 시스템 출력 검증
- 모듈별 기능 테스트

**통합 테스트:**
- 전체 애플리케이션 시작 테스트
- RAG 파이프라인 기능 검증
- 설정 오버라이드 동작 확인

### Notes

**기존 코드 호환성:**
- rag_proxy_server.py의 모든 기능 보존
- 기존 API 엔드포인트 유지
- dpo_dataset.jsonl 계속 사용

**성능 고려사항:**
- startup 시간 최적화 (모델 로딩 병렬화)
- 메모리 사용량 모니터링
- 로그 파일 크기 관리 (로테이션)

**보안 고려사항:**
- 환경 변수를 통한 민감 정보 관리
- API 키 마스킹 로깅
- 설정 파일 접근 권한 제어

---

**다음 단계:** 이 기술 사양을 바탕으로 Task 1: 프로젝트 구조 표준화부터 시작합니다.