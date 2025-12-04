# 프로젝트 개요

## 프로젝트 이름
serving_exam

## 목적
RAG(Retrieval-Augmented Generation) 기반의 지능형 챗봇 프록시 서버

## 실행 요약
이 프로젝트는 다중 LLM 모델과 검색 엔진을 통합하여 고도화된 질문-응답 시스템을 구축합니다. Jina AI 리랭킹과 SearXNG 검색을 통해 정확하고 관련성 높은 정보를 제공합니다.

## 기술 스택 요약
- **언어**: Python >=3.12
- **웹 프레임워크**: FastAPI
- **머신러닝**: PyTorch, Transformers
- **LLM**: Qwen3-8B-AWQ (메인), Qwen3-0.6B-GGUF (라우터)
- **리랭킹**: Jina AI V2 Multilingual
- **검색**: SearXNG
- **스크래핑**: Trafilatura

## 아키텍처 유형 분류
- **유형**: Backend (서버리스 RAG 시스템)
- **패턴**: 서비스/API 중심 아키텍처
- **저장소 구조**: Monolith (단일 프로젝트)

## 상세 문서 링크
- [아키텍처](./architecture.md)
- [소스 트리 분석](./source-tree-analysis.md)
- [기술 스택](./technology-stack.md)
- [API 계약](./api-contracts-main.md)
- [데이터 모델](./data-models-main.md)
- [개발 가이드](./development-guide.md)
- [배포 가이드](./deployment-guide.md)
- [기여 가이드](./contribution-guidelines.md)
- [설정 관리](./configuration-management.md)
- [종합 분석](./comprehensive-analysis-main.md)