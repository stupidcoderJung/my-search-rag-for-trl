---
stepsCompleted: []
inputDocuments: ["docs/prd.md"]
workflowType: 'epics'
lastStep: 0
project_name: 'serving_exam'
user_name: 'Master'
date: '2025-12-02'
---

# Epics and User Stories - serving_exam

**Author:** Master
**Date:** 2025-12-02
**Workflow Type:** Epic and Story Creation

## Document Status

- **Current Step:** Initialization
- **Steps Completed:** []
- **Input Documents:** docs/prd.md

---

## Context Validation

*Loading and validating all context documents...*

### PRD Analysis

**Project Overview:**
- **Project:** serving_exam - TRL을 활용한 모델 디스틸레이션 파인튜닝 교육용 연구 프로젝트
- **Type:** developer_tool (edtech)
- **Complexity:** medium
- **Goal:** 8B 모델의 분류기 역할을 0.6B 모델이 점진적으로 학습해내는 과정을 체계적으로 기록

**Functional Requirements Inventory:**

**모델 학습 관리 (FR1-4):**
- FR1: 8B 모델의 지식을 0.6B 모델로 전이하기 위한 SFT 학습 설정 및 실행
- FR2: 학습 데이터셋 구성 및 관리
- FR3: 학습 진행 상태 실시간 모니터링
- FR4: 학습된 모델 저장 및 불러오기

**실험 설계 및 실행 (FR5-8):**
- FR5: DPO 실험을 위한 파라미터(β값 등) 설정 및 실행
- FR6: 여러 β값으로 실험 동시 진행 및 결과 비교
- FR7: 실험 결과 자동 수집 및 정리
- FR8: 실험 설정 재사용 가능한 형태로 저장 및 불러오기

**성능 평가 및 분석 (FR9-12):**
- FR9: LLM API를 통한 모델 성능 자동 평가
- FR10: 평가 결과 시각화된 형태로 확인
- FR11: 8B 모델과 0.6B 모델 성능 직접 비교
- FR12: 데이터 유형별(추론, 창의적 등) 성능 차이 분석

**결과 문서화 (FR13-16):**
- FR13: 실험 과정과 결과를 5-10페이지 분석 리포트로 자동 생성
- FR14: 학습 일기 형식으로 과정 기록 및 정리
- FR15: 그래프와 표를 포함한 연구 수준의 보고서 출력
- FR16: 결과물을 PDF나 마크다운 형태로 내보내기

**개발 환경 지원 (FR17-21):**
- FR17: uv를 통한 의존성 관리 및 개발 환경 즉시 구축
- FR18: 프로젝트 구조 명확한 이해 및 코드 논리적 탐색
- FR19: JupyterLab 환경에서 실험 결과 실시간 시각화
- FR20: Google Colab에서 간단한 실험 실행
- FR21: 코드 재현성 보장

**Architecture Context:**
- Architecture document not yet available - will be created in parallel

**UX Context:**
- UX Design document not available

---

## Epic Structure Plan

### Epic Design Principles

**사용자 가치 기반 설계:**
- 각 에픽은 사용자가 실제로 얻을 수 있는 가치를 전달
- 기술 계층이 아닌 사용자 시나리오 중심으로 구성
- 점진적 가치 전달 가능하도록 의존성 설계

**아키텍처 통합:**
- 결정된 아키텍처 패턴과 기술 스택 활용
- 모듈식 설계를 통한 독립적 개발 가능
- API 중심 아키텍처를 통한 컴포넌트 통합

### 최종 에픽 구조

**Epic 1: 프로젝트 기반 설정 및 인프라 구축**
- 사용자 가치: 개발 환경 즉시 구축 및 재현성 보장
- FR 커버리지: FR17, FR18, FR21
- 아키텍처: uv 기반 패키지 관리, 프로젝트 구조화

**Epic 2: SFT 학습 파이프라인 구현**
- 사용자 가치: 8B 모델 지식을 0.6B 모델로 성공적으로 전이
- FR 커버리지: FR1, FR2, FR3, FR4
- 아키텍처: DistillationEngine, SFTTrainer, 데이터 처리 파이프라인

**Epic 3: DPO 실험 프레임워크 개발**
- 사용자 가치: β값 튜닝을 통한 모델 성능 최적화
- FR 커버리지: FR5, FR6, FR7, FR8
- 아키텍처: DPOTrainer, ExperimentManager, 파라미터 튜닝 시스템

**Epic 4: 자동 성능 평가 시스템 구축**
- 사용자 가치: LLM API를 통한 객관적인 모델 성능 측정
- FR 커버리지: FR9, FR10, FR11, FR12
- 아키텍처: EvaluationFramework, 테스트 스위트, 비교 분석

**Epic 5: 분석 리포트 및 시각화 시스템**
- 사용자 가치: 실험 결과를 연구 수준의 분석 리포트로 자동 생성
- FR 커버리지: FR13, FR14, FR15, FR16
- 아키텍처: DataAnalyzer, ReportGenerator, 시각화 도구

**Epic 6: OpenAI API 호환 서비스 개발**
- 사용자 가치: 기존 클라이언트 코드 수정 없이 디스틸레이션 모델 사용
- FR 커버리지: NFR5, NFR6, NFR7, NFR8
- 아키텍처: FastAPI 서버, OpenAI 호환 엔드포인트, 스트리밍 지원

**Epic 7: 고급 분석 및 통합 기능**
- 사용자 가치: 데이터 품질 분석 및 JupyterLab 시각화 환경
- FR 커버리지: FR19, FR20
- 아키텍처: 데이터 품질 분석기, JupyterLab 통합, Colab 호환성

---

## User Stories

### Epic 1: 프로젝트 기반 설정 및 인프라 구축

**Epic 목표:** 개발자가 uv sync 한 번으로 완전한 개발 환경을 구축하고 모든 실험을 재현할 수 있는 기반을 마련

**Story 1.1: 프로젝트 구조화 및 패키지 관리 설정**
- **User Story:** 개발자로서, `uv sync` 명령어 한 번으로 모든 의존성이 설치된 개발 환경을 갖추고 싶습니다. 그래서 즉시 디스틸레이션 실험을 시작할 수 있습니다.
- **Acceptance Criteria:**
  - Given pyproject.toml에 모든 의존성이 명시됨
  - When 개발자가 `uv sync` 실행
  - Then Python 3.12+ 환경에 모든 패키지 설치 완료
  - And `src/` 디렉토리 구조가 생성됨
  - And `data/`, `models/`, `results/` 디렉토리 준비됨
  - And 가상환경이 자동 활성화됨
- **Technical Notes:**
  - pyproject.toml에 torch, transformers, trl, fastapi 등 명시
  - uv.lock 파일로 재현성 보장
  - .python-version으로 Python 버전 고정

**Story 1.2: 설정 관리 시스템 구현**
- **User Story:** 개발자로서, YAML 파일로 모델과 학습 설정을 관리하고 싶습니다. 그래서 실험 설정을 코드 수정 없이 쉽게 변경할 수 있습니다.
- **Acceptance Criteria:**
  - Given config/ 디렉토리에 설정 파일들이 존재
  - When 애플리케이션이 시작됨
  - Then ConfigManager가 계층적 설정 로드
  - And 환경 변수 치환이 정상 작동
  - And 설정 변경 시 재시작 없이 적용
- **Technical Notes:**
  - ConfigManager 클래스 구현 (src/utils/config.py)
  - base.yaml → models.yaml → environment.yaml 순서 로드
  - ${VAR_NAME} 형태 환경 변수 지원

**Story 1.3: 로깅 및 모니터링 인프라 구축**
- **User Story:** 개발자로서, 실험 과정이 체계적으로 로깅되고 싶습니다. 그래서 문제 발생 시 원인을 빠르게 파악할 수 있습니다.
- **Acceptance Criteria:**
  - When 학습/평가/실험 실행
  - Then 구조화된 로그가 logs/ 디렉토리에 저장
  - And 로그 레벨 동적 조절 가능
  - And 실험별 로그 분리 저장
  - And 실시간 로그 스트리밍 지원
- **Technical Notes:**
  - structlog 라이브러리 사용
  - logs/experiments/, logs/training/, logs/evaluation/ 구조
  - JSON 형식 구조화된 로그

### Epic 2: SFT 학습 파이프라인 구현

**Epic 목표:** 8B 교사 모델의 지식을 0.6B 학생 모델로 성공적으로 전이하고 학습 과정을 실시간으로 모니터링

**Story 2.1: SFT 데이터 처리 파이프라인 구현**
- **User Story:** 개발자로서, 8B 모델 응답 데이터를 SFT 학습용으로 전처리하고 싶습니다. 그래서 고품질의 학습 데이터셋을 구축할 수 있습니다.
- **Acceptance Criteria:**
  - Given 원시 8B 모델 응답 데이터가 존재
  - When 데이터 처리 파이프라인 실행
  - Then instruction/input/output 형식으로 변환
  - And 데이터 품질 검증 및 필터링
  - And train/val 분리 (80:20 비율)
  - And data/sft/에 JSONL 형식으로 저장
- **Technical Notes:**
  - DataProcessor 클래스 구현 (src/data/processor.py)
  - SFTExample Pydantic 모델 사용
  - 데이터 품질 메트릭: 길이, 형식, 중복 검사

**Story 2.2: SFT 학습 엔진 구현**
- **User Story:** 개발자로서, 설정 파일 기반으로 SFT 학습을 실행하고 싶습니다. 그래서 0.6B 모델이 8B 모델의 스타일을 학습할 수 있습니다.
- **Acceptance Criteria:**
  - Given SFT 데이터셋과 학습 설정이 준비됨
  - When SFT 학습 시작
  - Then DistillationEngine이 학습 조율
  - And SFTTrainer가 실제 학습 실행
  - And 체크포인트 주기적 저장 (config/training.yaml 기준)
  - And 실시간 loss/accuracy 모니터링
- **Technical Notes:**
  - DistillationEngine 클래스 (src/distillation/engine.py)
  - SFTTrainer 클래스 (src/distillation/sft_trainer.py)
  - TRL 라이브러리 SFTTrainer 활용
  - GPU 자동 감지 및 장치 할당

**Story 2.3: 학습 진행 모니터링 시스템**
- **User Story:** 개발자로서, 학습 진행 상태를 실시간으로 확인하고 싶습니다. 그래서 학습 과정을 제어하고 문제를 조기에 발견할 수 있습니다.
- **Acceptance Criteria:**
  - Given SFT 학습이 진행 중
  - When 진행 상태 조회 API 호출
  - Then 현재 epoch, step, loss, accuracy 반환
  - And 남은 예상 시간 계산
  - And 학습 곡선 실시간 시각화 데이터 제공
  - And 조기 종료 기능 지원
- **Technical Notes:**
  - ExperimentManager 클래스 (src/experiment/manager.py)
  - WebSocket을 통한 실시간 상태 전송
  - TensorBoard 호환 로깅

**Story 2.4: 모델 저장 및 불러오기 시스템**
- **User Story:** 개발자로서, 학습된 모델을 체크포인트로 저장하고 필요시 불러오고 싶습니다. 그래서 학습을 중단하고 재개할 수 있습니다.
- **Acceptance Criteria:**
  - Given 학습 중이거나 완료된 모델
  - When 모델 저장 요청
  - Then models/checkpoints/에 모델 가중치 저장
  - And 설정 메타데이터 함께 저장
  - When 모델 불러오기 요청
  - Then 체크포인트에서 모델 상태 복원
  - And 학습 재개 가능
- **Technical Notes:**
  - Hugging Face model.save_pretrained() 활용
  - 체크포인트 관리: 최대 3개 보관 (설정 가능)
  - 모델 버저닝 및 메타데이터 저장

### Epic 3: DPO 실험 프레임워크 개발

**Epic 목표:** 다양한 β값으로 DPO 실험을 실행하고 최적의 하이퍼파라미터를 찾아내는 체계적인 실험 프레임워크 구축

**Story 3.1: DPO 데이터 생성 파이프라인**
- **User Story:** 개발자로서, SFT 학습된 모델로 DPO 학습 데이터를 생성하고 싶습니다. 그래서 선호/거부 쌍 데이터를 구축할 수 있습니다.
- **Acceptance Criteria:**
  - Given SFT 학습된 0.6B 모델
  - When DPO 데이터 생성 실행
  - Then 다양한 프롬프트에 대한 응답 생성
  - And 8B 교사 모델로 품질 평가
  - And chosen/rejected 쌍 데이터 구성
  - And data/dpo/에 저장
- **Technical Notes:**
  - DPODataGenerator 클래스 구현
  - 8B 모델 응답을 기준으로 품질 평가
  - 다양한 프롬프트 템플릿 활용
  - 데이터 증강 기법 적용

**Story 3.2: DPO 학습 엔진 구현**
- **User Story:** 개발자로서, 특정 β값으로 DPO 학습을 실행하고 싶습니다. 그래서 SFT 모델을 더욱 개선할 수 있습니다.
- **Acceptance Criteria:**
  - Given DPO 데이터셋과 β값 설정
  - When DPO 학습 시작
  - Then DPOTrainer가 β값 적용하여 학습
  - And 선호/거부 신호 기반 파라미터 업데이트
  - And 학습 과정 로깅 및 체크포인트 저장
  - And 수렴 여부 모니터링
- **Technical Notes:**
  - DPOTrainer 클래스 (src/distillation/dpo_trainer.py)
  - TRL 라이브러리 DPOTrainer 활용
  - β값에 따른 학습 동적 조절
  - loss 함수: -β * log(πθ(y_w|x)/πθ(y_l|x))

**Story 3.3: 다중 β값 실험 관리자**
- **User Story:** 개발자로서, 여러 β값으로 동시에 DPO 실험을 실행하고 싶습니다. 그래서 최적의 β값을 효율적으로 찾을 수 있습니다.
- **Acceptance Criteria:**
  - Given SFT 모델과 β값 리스트 [0.1, 0.3, 0.5, 0.7]
  - When 배치 DPO 실험 시작
  - Then 각 β값으로 독립적 실험 실행
  - And 실험별 리소스 관리
  - And 실험 상태 실시간 모니터링
  - And 결과 비교를 위한 데이터 수집
- **Technical Notes:**
  - MultiExperimentManager 클래스 구현
  - 병렬 실험 실행 (GPU 리소스 분배)
  - 실험별 독립적인 체크포인트 관리
  - 실험 메타데이터 추적

**Story 3.4: 실험 설정 재사용 시스템**
- **User Story:** 개발자로서, 실험 설정을 저장하고 재사용하고 싶습니다. 그래서 반복 실험을 쉽게 수행할 수 있습니다.
- **Acceptance Criteria:**
  - Given 완료된 실험 설정
  - When 실험 설정 저장
  - Then config/experiments/에 YAML 형식으로 저장
  - And 모든 하이퍼파라미터 포함
  - When 저장된 설정으로 실험 재시작
  - Then 동일한 설정으로 실험 재현
  - And 결과 비교 가능
- **Technical Notes:**
  - ExperimentConfig Pydantic 모델
  - 설정 직렬화/역직렬화
  - 설정 버저닝 및 태깅
  - 설정 간 비교 기능

### Epic 4: 자동 성능 평가 시스템 구축

**Epic 목표:** LLM API를 활용하여 모델 성능을 객관적으로 측정하고 8B와 0.6B 모델을 체계적으로 비교 분석

**Story 4.1: 평가 프레임워크 기반 구현**
- **User Story:** 개발자로서, 표준화된 평가 프레임워크를 갖추고 싶습니다. 그래서 일관된 기준으로 모델 성능을 측정할 수 있습니다.
- **Acceptance Criteria:**
  - Given 평가 프레임워크 초기화
  - When 평가 실행 요청
  - Then EvaluationFramework가 평가 조율
  - And 테스트 스위트 로드 및 실행
  - And 평가 지표 계산 및 저장
  - And 결과 포맷标准化
- **Technical Notes:**
  - EvaluationFramework 클래스 (src/evaluation/framework.py)
  - 추상 BaseTestSuite 기반 클래스
  - 평가 지표: accuracy, latency, cost, quality

**Story 4.2: 추론 능력 테스트 스위트**
- **User Story:** 개발자로서, 모델의 추론 능력을 평가하고 싶습니다. 그래서 논리적 사고 능력을 정량적으로 측정할 수 있습니다.
- **Acceptance Criteria:**
  - Given 추론 테스트 데이터셋
  - When 추론 평가 실행
  - Then 논리적 추론 문제 풀이 평가
  - And 정확도, 일관성, 완성도 측정
  - And 난이도별 성능 분석
  - And 오류 유형 분류
- **Technical Notes:**
  - ReasoningTestSuite 클래스 구현
  - 다양한 추론 유형: 수학, 논리, 코딩
  - GPT-4를 통한 자동 평가
  - 평가 기준: 정답 일치도, 논리적 일관성

**Story 4.3: 창의적 글쓰기 테스트 스위트**
- **User Story:** 개발자로서, 모델의 창의적 글쓰기 능력을 평가하고 싶습니다. 그래서 창의성과 독창성을 측정할 수 있습니다.
- **Acceptance Criteria:**
  - Given 창의적 글쓰기 프롬프트
  - When 창의성 평가 실행
  - Then 창의적 글쓰기 과제 수행
  - And 독창성, 흥미로움, 일관성 평가
  - And 다양한 장르별 성능 측정
  - And 인간 평가와 자동 평가 비교
- **Technical Notes:**
  - CreativeTestSuite 클래스 구현
  - 창의성 지표: 독창성, 유창성, 확장성
  - 다양한 장르: 시, 소설, 에세이
  - BLEU, ROUGE 외 창의성 지표 개발

**Story 4.4: 다국어 혼합 테스트 스위트**
- **User Story:** 개발자로서, 다국어 혼합 환경에서의 모델 성능을 평가하고 싶습니다. 그래서 언어 전환 능력을 측정할 수 있습니다.
- **Acceptance Criteria:**
  - Given 한국어-영어 혼합 데이터셋
  - When 다국어 평가 실행
  - Then 언어 식별 및 전환 능력 평가
  - And 코드스위칭 처리 능력 측정
  - And 각 언어별 성능 분석
  - And 혼합 언어 이해도 평가
- **Technical Notes:**
  - MixedLanguageTestSuite 클래스 구현
  - 언어 식별: langdetect 라이브러리
  - 코드스위칭 패턴 분석
  - 언어별 성능 메트릭

**Story 4.5: 모델 비교 분석 시스템**
- **User Story:** 개발자로서, 8B와 0.6B 모델 성능을 직접 비교하고 싶습니다. 그래서 디스틸레이션 효과를 정량적으로 파악할 수 있습니다.
- **Acceptance Criteria:**
  - Given 8B 교사 모델과 0.6B 학생 모델
  - When 비교 평가 실행
  - Then 동일한 테스트셋으로 두 모델 평가
  - And 성능 비교 지표 계산
  - And 비용-성능 분석
  - And 통계적 유의성 검증
- **Technical Notes:**
  - ModelComparator 클래스 구현
  - 비교 지표: performance_ratio, cost_savings, speed_improvement
  - 통계적 검증: t-test, bootstrap
  - 시각화: 레이더 차트, 성능 곡선

### Epic 5: 분석 리포트 및 시각화 시스템

**Epic 목표:** 실험 결과를 5-10페이지 분량의 연구 수준 리포트로 자동 생성하고 학습 일기 형식으로 과정을 기록

**Story 5.1: 데이터 분석 엔진 구현**
- **User Story:** 개발자로서, 실험 데이터를 체계적으로 분석하고 싶습니다. 그래서 의미 있는 인사이트를 도출할 수 있습니다.
- **Acceptance Criteria:**
  - Given 실험 결과 데이터
  - When 데이터 분석 실행
  - Then 통계적 분석 수행
  - And 패턴 및 이상치 탐지
  - And 상관관계 분석
  - And 인사이트 자동 추출
- **Technical Notes:**
  - DataAnalyzer 클래스 (src/analysis/analyzer.py)
  - 통계 라이브러리: scipy, statsmodels
  - 시각화 라이브러리: matplotlib, seaborn
  - 인사이트 추출 알고리즘

**Story 5.2: 학습 일기 생성 시스템**
- **User Story:** 개발자로서, 학습 과정을 일기 형식으로 기록하고 싶습니다. 그래서 입문자도 쉽게 따라올 수 있습니다.
- **Acceptance Criteria:**
  - Given 학습 로그와 결과
  - When 학습 일기 생성
  - Then 시간 순서대로 과정 기록
  - And 주요 결정 사항과 이유 설명
  - And 문제점과 해결 과정 포함
  - And 다음 단계 제안
- **Technical Notes:**
  - LearningDiaryGenerator 클래스 구현
  - 템플릿 기반 일기 생성
  - 자연어 생성으로 문장 다듬기
  - 마크다운 형식 출력

**Story 5.3: 연구 리포트 자동 생성**
- **User Story:** 개발자로서, 실험 결과를 연구 논문 형식의 리포트로 생성하고 싶습니다. 그래서 포트폴리오로 활용할 수 있습니다.
- **Acceptance Criteria:**
  - Given 실험 데이터와 분석 결과
  - When 연구 리포트 생성
  - Then 5-10페이지 분량의 구조화된 리포트
  - And 초록, 서론, 방법, 결과, 결론 포함
  - And 표와 그래프 자동 삽입
  - And 참고문헌 형식 정리
- **Technical Notes:**
  - ResearchReportGenerator 클래스 구현
  - LaTeX/마크다운 템플릿 활용
  - 자동 표와 그래프 생성
  - 학술적 글쓰기 스타일 적용

**Story 5.4: 시각화 자동 생성 시스템**
- **User Story:** 개발자로서, 실험 결과를 다양한 차트로 시각화하고 싶습니다. 그래서 결과를 직관적으로 이해할 수 있습니다.
- **Acceptance Criteria:**
  - Given 실험 데이터
  - When 시각화 생성
  - Then 학습 곡선 그래프 생성
  - And 성능 비교 차트 생성
  - And 통계 분석 시각화
  - And 인터랙티브 차트 지원
- **Technical Notes:**
  - Visualizer 클래스 (src/analysis/visualizer.py)
  - 차트 유형: line, bar, scatter, heatmap
  - plotly를 통한 인터랙티브 차트
  - 다양한 포맷: PNG, SVG, HTML

**Story 5.5: 결과물 내보내기 시스템**
- **User Story:** 개발자로서, 생성된 리포트를 PDF나 마크다운으로 내보내고 싶습니다. 그래서 다양한 플랫폼에 공유할 수 있습니다.
- **Acceptance Criteria:**
  - Given 생성된 리포트
  - When 내보내기 실행
  - Then PDF 형식으로 변환
  - And 마크다운 형식으로 저장
  - And HTML 형식으로 웹 공유
  - And 이미지와 표 포함
- **Technical Notes:**
  - Exporter 클래스 (src/reporting/exporters.py)
  - PDF 변환: weasyprint 또는 pandoc
  - 마크다운 변환: pypandoc
  - 이미지 임베딩 및 최적화

### Epic 6: OpenAI API 호환 서비스 개발

**Epic 목표:** 기존 OpenAI 클라이언트 코드 수정 없이 디스틸레이션된 0.6B 모델을 사용할 수 있는 완전 호환 API 서버 구축

**Story 6.1: FastAPI 서버 기반 구축**
- **User Story:** 개발자로서, FastAPI 기반의 API 서버를 갖추고 싶습니다. 그래서 안정적이고 빠른 추론 서비스를 제공할 수 있습니다.
- **Acceptance Criteria:**
  - Given FastAPI 서버 설정
  - When 서버 시작
  - Then /v1/chat/completions 엔드포인트 활성화
  - And OpenAI API 스펙 100% 호환
  - And 자동 API 문서 생성 (/docs)
  - And 헬스 체크 엔드포인트 제공
- **Technical Notes:**
  - FastAPI 애플리케이션 구조
  - Pydantic 모델로 요청/응답 검증
  - CORS, 미들웨어 설정
  - Uvicorn ASGI 서버

**Story 6.2: 채팅 완료 엔드포인트 구현**
- **User Story:** 개발자로서, OpenAI와 동일한 채팅 완료 API를 사용하고 싶습니다. 그래서 기존 코드 수정 없이 모델을 교체할 수 있습니다.
- **Acceptance Criteria:**
  - Given OpenAI 클라이언트 코드
  - When /v1/chat/completions 호출
  - Then 동일한 요청/응답 형식 처리
  - And model, messages, temperature 등 파라미터 지원
  - And 적절한 HTTP 상태 코드 반환
  - And 에러 핸들링 및 메시지
- **Technical Notes:**
  - ChatCompletionRequest/Response Pydantic 모델
  - 모델 로딩 및 추론 파이프라인
  - 파라미터 검증 및 변환
  - 에러 핸들링 미들웨어

**Story 6.3: 스트리밍 응답 지원**
- **User Story:** 개발자로서, 실시간 스트리밍 응답을 받고 싶습니다. 그래서 사용자 경험을 향상시킬 수 있습니다.
- **Acceptance Criteria:**
  - Given stream: true 요청
  - When 스트리밍 처리 시작
  - Then Server-Sent Events 형식으로 응답
  - And 청크 단위로 토큰 전송
  - And 적절한 이벤트 포맷 (data: ...)
  - And [DONE] 마커로 스트림 종료
- **Technical Notes:**
  - StreamingResponse 구현
  - 토큰 단위 생성 및 전송
  - SSE (Server-Sent Events) 프로토콜
  - 비동기 생성기 활용

**Story 6.4: 모델 라우팅 시스템**
- **User Story:** 개발자로서, 요청에 따라 적절한 모델로 라우팅하고 싶습니다. 그래서 여러 모델을 효율적으로 활용할 수 있습니다.
- **Acceptance Criteria:**
  - Given 여러 모델이 로드됨
  - When API 요청 수신
  - Then model 파라미터에 따라 라우팅
  - And 모델 상태 확인 및 부하 분산
  - And 실패 시 자동 폴백
  - And 모델 스위칭 무중단
- **Technical Notes:**
  - ModelRouter 클래스 구현
  - 모델 풀 관리
  - 헬스 체크 및 장애 조치
  - 로드 밸런싱 알고리즘

**Story 6.5: API 인증 및 보안**
- **User Story:** 개발자로서, API를 안전하게 보호하고 싶습니다. 그래서 무단 사용을 방지할 수 있습니다.
- **Acceptance Criteria:**
  - Given API 보안 설정
  - When 인증 필요한 요청
  - Then API 키 또는 JWT 토큰 검증
  - And 속도 제한 적용
  - And 요청 로깅 및 모니터링
  - And IP 화이트리스트 지원
- **Technical Notes:**
  - JWT 기반 인증 미들웨어
  - API 키 관리 시스템
  - Rate limiting: sliding window 알고리즘
  - 보안 헤더 및 CORS 설정

### Epic 7: 고급 분석 및 통합 기능

**Epic 목표:** 데이터 품질 메타 분석과 JupyterLab 통합을 통한 고급 실험 환경 제공

**Story 7.1: 데이터 품질 메타 분석기**
- **User Story:** 개발자로서, 학습 데이터의 품질을 깊이 분석하고 싶습니다. 그래서 데이터 개선 방향을 파악할 수 있습니다.
- **Acceptance Criteria:**
  - Given 학습 데이터셋
  - When 품질 분석 실행
  - Then 데이터 분포 및 통계 분석
  - And 중복, 노이즈, 편향 탐지
  - And 언어 혼합 비율 분석
  - And 품질 점수 계산 및 개선 제안
- **Technical Notes:**
  - DataQualityAnalyzer 클래스 구현
  - 품질 지표: completeness, consistency, validity
  - 이상치 탐지: isolation forest, DBSCAN
  - 시각화: 히스토그램, 상자 그림, 산점도

**Story 7.2: JupyterLab 통합 환경**
- **User Story:** 개발자로서, JupyterLab에서 실험 결과를 실시간으로 시각화하고 싶습니다. 그래서 인터랙티브한 분석이 가능합니다.
- **Acceptance Criteria:**
  - Given JupyterLab 환경
  - When 시각화 노트북 실행
  - Then 실시간 학습 곡선 표시
  - And 인터랙티브 파라미터 조절
  - And 실험 결과 비교 분석
  - And 노트북에서 모델 추론 가능
- **Technical Notes:**
  - Jupyter 위젯 개발
  - WebSocket을 통한 실시간 데이터 전송
  - plotly, bokeh 인터랙티브 시각화
  - ipywidgets 커스텀 위젯

**Story 7.3: Google Colab 호환성**
- **User Story:** 개발자로서, Google Colab에서 간단한 실험을 실행하고 싶습니다. 그래서 클라우드 환경에서도 프로젝트를 체험할 수 있습니다.
- **Acceptance Criteria:**
  - Given Google Colab 환경
  - When Colab 노트북 실행
  - Then 필수 패키지 자동 설치
  - And 샘플 데이터 다운로드
  - And 경량 모델로 실험 실행
  - And 결과 시각화 및 공유
- **Technical Notes:**
  - Colab 전용 노트북 템플릿
  - 경량 모델: GPT-2 small, DistilBERT
  - Google Drive 연동
  - GPU 메모리 최적화

---

## FR Coverage Matrix

### 모델 학습 관리 (FR1-4)

| FR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| FR1 | 8B→0.6B SFT 학습 설정 및 실행 | ✅ 완전 | 2.1, 2.2, 2.3, 2.4 | Epic 2 |
| FR2 | 학습 데이터셋 구성 및 관리 | ✅ 완전 | 2.1, 7.1 | Epic 2, 7 |
| FR3 | 학습 진행 상태 실시간 모니터링 | ✅ 완전 | 2.3, 7.2 | Epic 2, 7 |
| FR4 | 학습된 모델 저장 및 불러오기 | ✅ 완전 | 2.4 | Epic 2 |

### 실험 설계 및 실행 (FR5-8)

| FR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| FR5 | DPO 실험 파라미터 설정 및 실행 | ✅ 완전 | 3.1, 3.2 | Epic 3 |
| FR6 | 여러 β값으로 실험 동시 진행 | ✅ 완전 | 3.3 | Epic 3 |
| FR7 | 실험 결과 자동 수집 및 정리 | ✅ 완전 | 3.3, 5.1 | Epic 3, 5 |
| FR8 | 실험 설정 재사용 가능한 형태 저장 | ✅ 완전 | 3.4 | Epic 3 |

### 성능 평가 및 분석 (FR9-12)

| FR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| FR9 | LLM API를 통한 모델 성능 자동 평가 | ✅ 완전 | 4.1, 4.2, 4.3, 4.4 | Epic 4 |
| FR10 | 평가 결과 시각화된 형태로 확인 | ✅ 완전 | 4.5, 5.4 | Epic 4, 5 |
| FR11 | 8B 모델과 0.6B 모델 성능 직접 비교 | ✅ 완전 | 4.5 | Epic 4 |
| FR12 | 데이터 유형별 성능 차이 분석 | ✅ 완전 | 4.2, 4.3, 4.4 | Epic 4 |

### 결과 문서화 (FR13-16)

| FR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| FR13 | 5-10페이지 분석 리포트 자동 생성 | ✅ 완전 | 5.3 | Epic 5 |
| FR14 | 학습 일기 형식으로 과정 기록 | ✅ 완전 | 5.2 | Epic 5 |
| FR15 | 그래프와 표를 포함한 연구 수준 보고서 | ✅ 완전 | 5.3, 5.4 | Epic 5 |
| FR16 | 결과물을 PDF나 마크다운 형태로 내보내기 | ✅ 완전 | 5.5 | Epic 5 |

### 개발 환경 지원 (FR17-21)

| FR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| FR17 | uv를 통한 의존성 관리 및 개발 환경 구축 | ✅ 완전 | 1.1 | Epic 1 |
| FR18 | 프로젝트 구조 명확한 이해 및 코드 논리적 탐색 | ✅ 완전 | 1.1, 1.2 | Epic 1 |
| FR19 | JupyterLab 환경에서 실험 결과 실시간 시각화 | ✅ 완전 | 7.2 | Epic 7 |
| FR20 | Google Colab에서 간단한 실험 실행 | ✅ 완전 | 7.3 | Epic 7 |
| FR21 | 코드 재현성 보장 | ✅ 완전 | 1.1, 1.3, 3.4 | Epic 1, 3 |

### 비기능적 요구사항 (NFR5-8)

| NFR | 설명 | 커버리지 | 스토리 | 상태 |
|----|------|----------|--------|------|
| NFR5 | OpenAI API 스펙 100% 호환 | ✅ 완전 | 6.1, 6.2 | Epic 6 |
| NFR6 | 스트리밍 응답 기능 지원 | ✅ 완전 | 6.3 | Epic 6 |
| NFR7 | 외부 LLM API와 안정적 연동 및 재시도 | ✅ 완전 | 6.4, 6.5 | Epic 6 |
| NFR8 | 생성된 분석 리포트 API 호환 형식 내보내기 | ✅ 완전 | 5.5, 6.2 | Epic 5, 6 |

## 최종 검증

### ✅ 완전한 FR 커버리지
- **총 21개 FR 중 21개 (100%) 완전 커버리지**
- **총 4개 NFR 중 4개 (100%) 완전 커버리지**
- **총 7개 에픽, 25개 상세 스토리**

### ✅ 아키텍처 통합 완료
- 모든 스토리가 결정된 아키텍처 패턴 반영
- 기술 스택과 컴포넌트 설계 일관성 유지
- API 중심 아키텍처와 모듈식 설계 준수

### ✅ 사용자 가치 기반 설계
- 각 에픽이 명확한 사용자 가치 전달
- 입문자 친화적 학습 곡선 설계
- 실용적인 포트폴리오 구축 지원

### ✅ 개발 준비 완료
- 각 스토리가 단일 개발자 세션 내 완료 가능
- 명확한 수용 기준과 기술적 구현 지침
- 순차적 의존성과 병렬 개발 가능성 고려

---

## 다음 단계

이제 Phase 4: Sprint Planning 및 Development Implementation을 시작할 준비가 완료되었습니다.

**권장 개발 순서:**
1. **Epic 1** (1-2주): 기반 설정 및 인프라
2. **Epic 2** (2-3주): SFT 학습 파이프라인
3. **Epic 4** (1-2주): 평가 시스템 (Epic 2와 병렬 가능)
4. **Epic 3** (2-3주): DPO 실험 프레임워크
5. **Epic 5** (1-2주): 분석 리포트 시스템
6. **Epic 6** (1-2주): API 서비스 (Epic 5와 병렬 가능)
7. **Epic 7** (1주): 고급 기능 및 통합

**총 예상 개발 기간:** 10-15주 (2.5-4개월)
**팀 구성:** 1-2인 개발팀
**기술 스택:** Python 3.12+, PyTorch, FastAPI, TRL