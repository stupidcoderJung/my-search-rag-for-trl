---
stepsCompleted: [1, 2, 3, 4, 5, 6, 7, 8]
inputDocuments: ["docs/prd.md"]
workflowType: 'architecture'
lastStep: 8
project_name: 'serving_exam'
user_name: 'Master'
date: '2025-12-02'
---

# Architecture Document - serving_exam

**Author:** Master
**Date:** 2025-12-02
**Workflow Type:** Architecture

## Document Status

- **Current Step:** Complete
- **Steps Completed:** [1, 2, 3, 4, 5, 6, 7, 8]
- **Input Documents:** docs/prd.md

---

## Executive Summary

이 아키텍처 문서는 TRL(Transformer Reinforcement Learning)을 활용한 모델 디스틸레이션 파인튜닝 교육용 연구 프로젝트인 serving_exam의 기술적 설계를 정의합니다. 8B 모델의 지식을 0.6B 모델로 전이하는 디스틸레이션 파이프라인을 구축하고, SFT와 DPO 실험을 통한 성능 최적화를 지원하는 교육용 개발 도구의 아키텍처를 상세히 설명합니다.

## 기술 스택

| 카테고리 | 기술 | 버전 | 근거 |
|---------|------|------|------|
| 언어 | Python | >=3.12 | pyproject.toml에 명시됨 |
| 패키지 관리 | uv | 최신 | 빠른 의존성 관리 및 재현성 |
| 머신러닝 | PyTorch | 최신 | GPU/CPU 지원 딥러닝 프레임워크 |
| 트랜스포머 | Transformers | 최신 | Hugging Face 생태계 |
| 디스틸레이션 | TRL | 최신 | Transformer Reinforcement Learning |
| 데이터 처리 | pandas, numpy | 최신 | 데이터 분석 및 조작 |
| 시각화 | matplotlib, seaborn | 최신 | 학습 곡선 및 성능 시각화 |
| API | FastAPI | 최신 | OpenAI 호환 엔드포인트 |
| 비동기 | asyncio, httpx | 최신 | 비동기 처리 및 HTTP 클라이언트 |
| 설정 관리 | pydantic | 최신 | 데이터 검증 및 설정 관리 |
| 노트북 | JupyterLab | 선택사항 | 실험 결과 시각화 |

## 아키텍처 패턴

### 모듈식 디스틸레이션 아키텍처

**핵심 설계 원칙:**
- **교육 우선**: 입문자가 이해하기 쉬운 모듈식 구조
- **실험 중심**: SFT와 DPO 실험을 체계적으로 지원
- **재현성**: 모든 실험 설정과 결과가 재현 가능하도록 설계
- **확장성**: 다양한 디스틸레이션 기법으로 확장 가능한 구조

**아키텍처 구성:**
1. **데이터 처리 계층** - 학습 데이터 준비 및 전처리
2. **모델 학습 계층** - SFT 및 DPO 파인튜닝 실행
3. **평가 계층** - LLM API 기반 자동 성능 평가
4. **분석 계층** - 실험 결과 분석 및 시각화
5. **API 계층** - OpenAI 호환 엔드포인트 제공
6. **문서화 계층** - 학습 일기 및 리포트 자동 생성

**설계 패턴:**
- **파이프라인 패턴**: 데이터 → 학습 → 평가 → 분석 순차적 처리
- **전략 패턴**: SFT, DPO 등 다양한 학습 전략 지원
- **옵저버 패턴**: 학습 진행 상태 실시간 모니터링
- **템플릿 메소드 패턴**: 실험 절차 표준화

## 데이터 아키텍처

### 데이터 모델 설계

**학습 데이터 모델:**
```python
# SFT 학습 데이터
class SFTExample(BaseModel):
    instruction: str
    input: str = ""
    output: str
    source: str  # 8B 모델 생성 데이터 출처

# DPO 학습 데이터  
class DPOExample(BaseModel):
    chosen: List[Dict[str, str]]  # 선호된 응답
    rejected: List[Dict[str, str]]  # 거부된 응답
    prompt: str
    beta: float  # DPO 하이퍼파라미터

# 실험 설정
class ExperimentConfig(BaseModel):
    model_name: str  # "0.6B-distilled"
    base_model: str  # "8B-teacher"
    learning_rate: float
    batch_size: int
    num_epochs: int
    beta_values: List[float]  # DPO 실험용
```

**평가 데이터 모델:**
```python
class EvaluationResult(BaseModel):
    model_name: str
    test_type: str  # "reasoning", "creative", "mixed_language"
    accuracy: float
    latency_ms: float
    token_count: int
    timestamp: datetime
    
class ComparisonResult(BaseModel):
    base_model_results: EvaluationResult
    distilled_model_results: EvaluationResult
    performance_ratio: float
    cost_savings_percent: float
```

### 데이터 흐름 아키텍처

**1. 데이터 준비 파이프라인:**
```
8B 모델 응답 생성 → 데이터 정제 → SFT 데이터셋 구축
                ↘ DPO 쌍 생성 → DPO 데이터셋 구축
```

**2. 학습 파이프라인:**
```
SFT 데이터 → 0.6B SFT 학습 → 기본 모델 → DPO 실험 → 최적 모델
```

**3. 평가 파이프라인:**
```
테스트 케이스 → 8B 모델 평가 → 0.6B 모델 평가 → 성능 비교 → 분석 리포트
```

**4. 데이터 저장소:**
- **학습 데이터**: `data/sft/`, `data/dpo/`
- **모델 체크포인트**: `models/checkpoints/`
- **평가 결과**: `results/evaluations/`
- **시각화 데이터**: `results/visualizations/`
- **실험 로그**: `logs/experiments/`

## API 설계

### OpenAI 호환 엔드포인트

**메인 엔드포인트:**
```python
POST /v1/chat/completions
```
- **목적**: 디스틸레이션된 0.6B 모델로 추론 실행
- **호환성**: OpenAI API 100% 호환
- **기능**: 스트리밍/비스트리밍, temperature, max_tokens 등

**학습 관리 엔드포인트:**
```python
POST /api/v1/training/sft      # SFT 학습 시작
GET  /api/v1/training/status   # 학습 상태 조회
POST /api/v1/training/dpo      # DPO 실험 시작
GET  /api/v1/models           # 사용 가능한 모델 목록
```

**평가 엔드포인트:**
```python
POST /api/v1/evaluation/run    # 성능 평가 실행
GET  /api/v1/evaluation/results/{experiment_id}  # 평가 결과 조회
POST /api/v1/comparison        # 모델 간 비교
```

**분석 엔드포인트:**
```python
GET  /api/v1/reports/generate  # 분석 리포트 생성
GET  /api/v1/visualizations/{type}  # 시각화 데이터
POST /api/v1/export/{format}   # PDF/마크다운 내보내기
```

### 내부 컴포넌트 아키텍처

**1. 학습 관리자 (TrainingManager):**
- SFT 학습 조율 및 진행 모니터링
- DPO 실험 설정 및 β값 튜닝 관리
- 체크포인트 저장 및 복원

**2. 데이터 처리기 (DataProcessor):**
- 학습 데이터 전처리 및 증강
- DPO 쌍 데이터 생성 및 검증
- 데이터 품질 메타 분석

**3. 평가 엔진 (EvaluationEngine):**
- LLM API 기반 자동 성능 평가
- 다양한 테스트 케이스 실행
- 실시간 성능 비교 및 분석

**4. 분석기 (Analyzer):**
- 실험 결과 통계 분석
- 학습 곡 시각화 생성
- 비용-성능 분석 리포트

**5. 문서화기 (DocumentGenerator):**
- 학습 일기 자동 생성
- 연구 수준 분석 리포트 작성
- 결과물 다양한 형식으로 내보내기

### 통합 패턴

**OpenAI API 호환성:**
- 완전한 `/v1/chat/completions` 스펙 준수
- 스트리밍 응답 지원 (Server-Sent Events)
- 기존 OpenAI 클라이언트 코드 수정 없이 사용 가능

**비동기 처리 패턴:**
- asyncio 기반 동시 처리
- 백그라운드 학습 작업 지원
- 실시간 상태 업데이트

**모듈 통합:**
- 각 컴포넌트 독립적 테스트 가능
- 플러그인 방식으로 새로운 평가 지표 추가
- 설정 파일 기반 유연한 실험 설계

## 컴포넌트 아키텍처

### 핵심 컴포넌트 상세 설계

**1. 디스틸레이션 엔진 (DistillationEngine)**
```python
class DistillationEngine:
    def __init__(self):
        self.teacher_model = "8B-teacher"
        self.student_model = "0.6B-student"
        self.trainer = SFTTrainer()
        self.dpo_trainer = DPOTrainer()
    
    def run_sft_pipeline(self, dataset: Dataset) -> Model:
        """SFT 학습 파이프라인 실행"""
        
    def run_dpo_experiments(self, model: Model, beta_values: List[float]) -> Dict:
        """다양한 β값으로 DPO 실험 실행"""
```

**2. 실험 관리자 (ExperimentManager)**
```python
class ExperimentManager:
    def create_experiment(self, config: ExperimentConfig) -> str:
        """새 실험 생성 및 설정"""
        
    def monitor_progress(self, experiment_id: str) -> Progress:
        """실험 진행 상태 실시간 모니터링"""
        
    def compare_results(self, experiment_ids: List[str]) -> ComparisonReport:
        """여러 실험 결과 비교 분석"""
```

**3. 평가 프레임워크 (EvaluationFramework)**
```python
class EvaluationFramework:
    def __init__(self):
        self.llm_client = OpenAIClient()
        self.test_suites = {
            "reasoning": ReasoningTestSuite(),
            "creative": CreativeTestSuite(),
            "mixed_language": MixedLanguageTestSuite()
        }
    
    def evaluate_model(self, model: Model, test_type: str) -> EvaluationResult:
        """모델 성능 평가 실행"""
        
    def benchmark_comparison(self, base_model: Model, distilled_model: Model) -> Benchmark:
        """기본 모델 vs 디스틸레이션 모델 비교"""
```

**4. 데이터 분석기 (DataAnalyzer)**
```python
class DataAnalyzer:
    def analyze_training_data(self, dataset: Dataset) -> DataQualityReport:
        """학습 데이터 품질 분석"""
        
    def analyze_performance_by_type(self, results: List[EvaluationResult]) -> TypeAnalysis:
        """데이터 유형별 성능 분석"""
        
    def generate_insights(self, experiment_data: Dict) -> List[Insight]:
        """실험 데이터에서 인사이트 추출"""
```

**5. 리포트 생성기 (ReportGenerator)**
```python
class ReportGenerator:
    def generate_learning_diary(self, experiment: Experiment) -> str:
        """학습 일기 형식 문서 생성"""
        
    def generate_research_report(self, results: ExperimentResults) -> str:
        """연구 수준 분석 리포트 생성 (5-10페이지)"""
        
    def export_visualizations(self, data: Dict, format: str) -> bytes:
        """시각화 자료 내보내기 (PDF/PNG)"""
```

### 컴포넌트 상호작용

**데이터 흐름:**
```
원본 데이터 → DataProcessor → DistillationEngine → EvaluationEngine
     ↓              ↓                ↓                    ↓
  품질 분석 → 학습 실행 → 성능 평가 → DataAnalyzer → ReportGenerator
```

**제어 흐름:**
```
ExperimentManager → 각 컴포넌트 조율 → 실시간 상태 업데이트 → 결과 통합
```

### 확장성 설계

**플러그인 아키텍처:**
- 새로운 학습 알고리즘 플러그인 가능
- 커스텀 평가 지표 추가 가능
- 다양한 시각화 템플릿 지원

**설정 기반 유연성:**
- 실험 설정 YAML 파일로 관리
- 모델 하이퍼파라미터 동적 조정
- 평가 기준 사용자 정의 가능

## 소스 트리 아키텍처

```
serving_exam/                          # 프로젝트 루트
├── .bmad/                            # BMad 워크플로우 시스템
│   ├── bmb/                          # BMad Builder 모듈
│   ├── bmm/                          # BMad Main 모듈
│   ├── cis/                          # Creative Innovation Suite
│   └── core/                         # 핵심 워크플로우 엔진
├── src/                              # 핵심 소스 코드
│   ├── __init__.py
│   ├── main.py                       # 메인 진입점
│   ├── distillation/                 # 디스틸레이션 엔진
│   │   ├── __init__.py
│   │   ├── engine.py                 # DistillationEngine
│   │   ├── sft_trainer.py            # SFT 학습기
│   │   ├── dpo_trainer.py            # DPO 학습기
│   │   └── models.py                 # 모델 정의
│   ├── evaluation/                   # 평가 프레임워크
│   │   ├── __init__.py
│   │   ├── framework.py              # EvaluationFramework
│   │   ├── test_suites/              # 테스트 스위트
│   │   │   ├── reasoning.py
│   │   │   ├── creative.py
│   │   │   └── mixed_language.py
│   │   └── metrics.py                # 평가 지표
│   ├── data/                         # 데이터 처리
│   │   ├── __init__.py
│   │   ├── processor.py              # DataProcessor
│   │   ├── datasets.py               # 데이터셋 정의
│   │   └── quality.py                # 데이터 품질 분석
│   ├── analysis/                     # 분석 및 시각화
│   │   ├── __init__.py
│   │   ├── analyzer.py               # DataAnalyzer
│   │   ├── visualizer.py             # 시각화 도구
│   │   └── insights.py               # 인사이트 추출
│   ├── reporting/                    # 문서화
│   │   ├── __init__.py
│   │   ├── generator.py              # ReportGenerator
│   │   ├── templates/                # 리포트 템플릿
│   │   └── exporters.py               # 내보내기 도구
│   ├── api/                          # API 계층
│   │   ├── __init__.py
│   │   ├── server.py                 # FastAPI 서버
│   │   ├── routes/                   # API 라우트
│   │   │   ├── training.py
│   │   │   ├── evaluation.py
│   │   │   ├── comparison.py
│   │   │   └── reports.py
│   │   └── models.py                 # Pydantic 모델
│   └── utils/                        # 유틸리티
│       ├── __init__.py
│       ├── config.py                 # 설정 관리
│       ├── logging.py                # 로깅
│       └── monitoring.py             # 모니터링
├── data/                             # 데이터 저장소
│   ├── raw/                          # 원본 데이터
│   ├── sft/                          # SFT 학습 데이터
│   ├── dpo/                          # DPO 학습 데이터
│   └── test/                         # 평가 데이터
├── models/                           # 모델 저장소
│   ├── checkpoints/                  # 학습 체크포인트
│   ├── teacher/                      # 교사 모델 (8B)
│   └── student/                      # 학생 모델 (0.6B)
├── results/                          # 결과 저장소
│   ├── evaluations/                  # 평가 결과
│   ├── experiments/                  # 실험 결과
│   ├── visualizations/               # 시각화 데이터
│   └── reports/                      # 생성된 리포트
├── logs/                             # 로그 파일
│   ├── experiments/                  # 실험 로그
│   ├── training/                     # 학습 로그
│   └── evaluation/                   # 평가 로그
├── config/                           # 설정 파일
│   ├── models.yaml                   # 모델 설정
│   ├── training.yaml                 # 학습 설정
│   └── evaluation.yaml               # 평가 설정
├── notebooks/                        # Jupyter 노트북
│   ├── experiments/                  # 실험 노트북
│   ├── visualizations/               # 시각화 노트북
│   └── tutorials/                    # 튜토리얼 노트북
├── tests/                            # 테스트 코드
│   ├── unit/                         # 단위 테스트
│   ├── integration/                  # 통합 테스트
│   └── fixtures/                     # 테스트 데이터
├── docs/                             # 문서
│   ├── prd.md                        # 제품 요구사항
│   ├── architecture.md               # 아키텍처 문서
│   ├── epics.md                      # 에픽 및 스토리
│   └── api/                          # API 문서
├── scripts/                          # 실행 스크립트
│   ├── setup.sh                      # 환경 설정
│   ├── train.sh                      # 학습 실행
│   └── evaluate.sh                   # 평가 실행
├── .python-version                   # Python 버전
├── pyproject.toml                    # 프로젝트 설정
├── uv.lock                           # 의존성 잠금
├── README.md                         # 프로젝트 설명
└── docker-compose.yml                # Docker 설정 (선택사항)
```

## 개발 워크플로우

### 사전 요구사항
- Python >= 3.12
- CUDA 지원 GPU (권장) 또는 Apple Silicon MPS
- 최소 16GB RAM (8B 모델 로딩용)
- 50GB 이상 디스크 공간

### 환경 설정

**1. 프로젝트 클론 및 설정:**
```bash
git clone <repository-url>
cd serving_exam

# Python 버전 확인
python --version  # >= 3.12 필요

# uv로 의존성 설치 (재현성 보장)
uv sync

# 개발 환경 활성화
source .venv/bin/activate  # Linux/Mac
```

**2. 모델 준비:**
```bash
# 교사 모델 (8B) 다운로드
python scripts/download_models.py --model teacher

# 기본 학생 모델 (0.6B) 다운로드
python scripts/download_models.py --model student

# 데이터셋 준비
python scripts/prepare_data.py --source <data_source>
```

**3. 설정 파일 설정:**
```bash
# 모델 설정 복사 및 수정
cp config/models.yaml.example config/models.yaml
# config/models.yaml에서 모델 경로 설정

# 학습 설정 복사 및 수정
cp config/training.yaml.example config/training.yaml
# config/training.yaml에서 학습 파라미터 설정
```

### 개발 실행 흐름

**1. SFT 학습 실행:**
```bash
# 기본 SFT 학습
python src/main.py --mode sft --config config/training.yaml

# 학습 진행 상태 모니터링
python src/main.py --mode monitor --experiment-id <exp_id>
```

**2. DPO 실험 실행:**
```bash
# 단일 β값으로 DPO 실험
python src/main.py --mode dpo --beta 0.3 --base-model <sft_model>

# 다양한 β값으로 실험
python src/main.py --mode dpo-batch --betas 0.1,0.3,0.5 --base-model <sft_model>
```

**3. 성능 평가 실행:**
```bash
# 전체 평가 스위트 실행
python src/main.py --mode evaluate --model <model_path>

# 특정 테스트만 실행
python src/main.py --mode evaluate --model <model_path> --test-type reasoning
```

**4. API 서버 실행:**
```bash
# OpenAI 호환 API 서버 시작
python src/api/server.py --model <distilled_model_path> --port 8000

# 스트리밍 테스트
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "distilled-0.6B", "messages": [{"role": "user", "content": "Hello"}], "stream": true}'
```

**5. 분석 리포트 생성:**
```bash
# 학습 일기 생성
python src/main.py --mode diary --experiment-id <exp_id>

# 연구 리포트 생성
python src/main.py --mode report --experiment-ids <exp1,exp2,exp3>

# 시각화 생성
python src/main.py --mode visualize --data <results_path>
```

### JupyterLab 통합

**1. JupyterLab 시작:**
```bash
# JupyterLab 실행
jupyter lab --port 8888

# 또는 uv로 실행
uv run jupyter lab --port 8888
```

**2. 실험 노트북:**
- `notebooks/experiments/sft_experiment.ipynb` - SFT 학습 실험
- `notebooks/experiments/dpo_tuning.ipynb` - DPO 하이퍼파라미터 튜닝
- `notebooks/visualizations/learning_curves.ipynb` - 학습 곡선 시각화
- `notebooks/tutorials/getting_started.ipynb` - 시작 가이드

### 테스트 실행

**1. 단위 테스트:**
```bash
# 전체 단위 테스트
pytest tests/unit/

# 특정 모듈 테스트
pytest tests/unit/test_distillation.py -v
```

**2. 통합 테스트:**
```bash
# 전체 파이프라인 테스트
pytest tests/integration/test_full_pipeline.py -v

# API 엔드포인트 테스트
pytest tests/integration/test_api.py -v
```

## 배포 아키텍처

### 로컬 개발 환경

**하드웨어 요구사항:**
- **CPU**: 8코어 이상 (권장: 16코어)
- **RAM**: 최소 16GB (권장: 32GB)
- **GPU**: CUDA 지원 GPU (권장: RTX 4090 또는 A100)
- **스토리지**: 최소 100GB SSD

**소프트웨어 요구사항:**
- Python 3.12+
- CUDA 12.0+ (GPU 사용 시)
- Docker (선택사항)

### 클라우드 배포 아키텍처

**AWS 배포 구성:**
```yaml
# EC2 인스턴스
Compute:
  - Type: p3.2xlarge (V100 GPU) 또는 g5.xlarge (A10G)
  - RAM: 16GB
  - Storage: 100GB gp3 SSD

# EBS 볼륨
Storage:
  - Models: 200GB gp3 (모델 저장용)
  - Data: 100GB gp3 (학습 데이터용)
  - Results: 50GB gp3 (결과 저장용)

# 네트워크
Networking:
  - VPC: Private subnet
  - Security Group: 8000 포트 오픈 (API)
  - Load Balancer: Application LB (선택사항)
```

**Docker 컨테이너화:**
```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY uv.lock pyproject.toml ./
RUN pip install uv && uv sync --frozen

COPY src/ ./src/
COPY config/ ./config/
COPY models/ ./models/

EXPOSE 8000
CMD ["uv", "run", "python", "src/api/server.py"]
```

**Docker Compose:**
```yaml
version: '3.8'
services:
  distillation-api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
      - ./data:/app/data
      - ./results:/app/results
    environment:
      - CUDA_VISIBLE_DEVICES=0
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

### 모델 서빙 아키텍처

**VLLM 서빙 (권장):**
```bash
# 8B 교사 모델 서빙
vllm serve meta-llama/Meta-Llama-3.1-8B-Instruct \
  --port 8001 \
  --tensor-parallel-size 1 \
  --gpu-memory-utilization 0.8

# 0.6B 학생 모델 서빙
vllm serve ./models/student/0.6B-distilled \
  --port 8002 \
  --tensor-parallel-size 1 \
  --gpu-memory-utilization 0.4
```

**FastAPI API 게이트웨이:**
```python
# src/api/gateway.py
class ModelGateway:
    def __init__(self):
        self.teacher_client = OpenAI(base_url="http://localhost:8001/v1")
        self.student_client = OpenAI(base_url="http://localhost:8002/v1")
    
    def route_request(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        """요청을 적절한 모델로 라우팅"""
        if request.model == "teacher-8B":
            return self.teacher_client.chat.completions.create(**request.dict())
        elif request.model == "student-0.6B":
            return self.student_client.chat.completions.create(**request.dict())
```

### 모니터링 및 로깅

**프로메테우스 메트릭:**
```python
# src/utils/monitoring.py
from prometheus_client import Counter, Histogram, Gauge

# 학습 메트릭
training_loss = Histogram('training_loss', 'Training loss')
training_accuracy = Gauge('training_accuracy', 'Training accuracy')
experiments_completed = Counter('experiments_completed', 'Total experiments')

# 추론 메트릭
inference_latency = Histogram('inference_latency_seconds', 'Inference latency')
requests_total = Counter('requests_total', 'Total API requests')
active_models = Gauge('active_models', 'Number of active models')
```

**로깅 구성:**
```python
# src/utils/logging.py
import structlog

logger = structlog.get_logger()

# 구조화된 로깅
logger.info("experiment_started", 
           experiment_id=exp_id, 
           model_type="SFT",
           dataset_size=len(dataset))
```

### 확장성 전략

**수평적 확장:**
- 여러 GPU 서버로 모델 분산
- 로드 밸런서를 통한 요청 분산
- Kubernetes를 통한 컨테이너 오케스트레이션

**수직적 확장:**
- 더 큰 GPU 인스턴스로 업그레이드
- 모델 병렬화 (Tensor Parallelism)
- 메모리 최적화 (Quantization)

**비용 최적화:**
- Spot 인스턴스 활용 (학습 작업)
- 온디맨드 인스턴스 (서빙 작업)
- Auto Scaling 그룹 설정

## 테스트 전략

### 테스트 피라미드

**1. 단위 테스트 (70%)**
- 각 컴포넌트의 개별 기능 테스트
- 빠른 실행 속도로 개발 피드백 루프 유지
- 모듈별 경계 명확히 검증

**2. 통합 테스트 (20%)**
- 컴포넌트 간 상호작용 테스트
- 데이터 흐름 검증
- API 엔드포인트 기능 테스트

**3. 엔드투엔드 테스트 (10%)**
- 전체 디스틸레이션 파이프라인 테스트
- 실제 사용자 시나리오 시뮬레이션
- 성능 및 안정성 검증

### 단위 테스트 전략

**디스틸레이션 엔진 테스트:**
```python
# tests/unit/test_distillation.py
import pytest
from src.distillation.engine import DistillationEngine

class TestDistillationEngine:
    def test_sft_initialization(self):
        engine = DistillationEngine()
        assert engine.teacher_model is not None
        assert engine.student_model is not None
    
    def test_sft_training_step(self, mock_dataset):
        engine = DistillationEngine()
        loss = engine.trainer.train_step(mock_dataset)
        assert isinstance(loss, float)
        assert loss >= 0
    
    @pytest.mark.parametrize("beta", [0.1, 0.3, 0.5])
    def test_dpo_with_different_beta(self, beta, mock_model):
        engine = DistillationEngine()
        result = engine.run_dpo_experiment(mock_model, beta)
        assert result.beta == beta
        assert result.metrics is not None
```

**평가 프레임워크 테스트:**
```python
# tests/unit/test_evaluation.py
import pytest
from src.evaluation.framework import EvaluationFramework

class TestEvaluationFramework:
    def test_reasoning_evaluation(self, mock_model):
        framework = EvaluationFramework()
        result = framework.evaluate_model(mock_model, "reasoning")
        assert result.test_type == "reasoning"
        assert 0 <= result.accuracy <= 1
    
    def test_model_comparison(self, mock_teacher, mock_student):
        framework = EvaluationFramework()
        comparison = framework.benchmark_comparison(mock_teacher, mock_student)
        assert comparison.performance_ratio is not None
        assert comparison.cost_savings_percent > 0
```

### 통합 테스트 전략

**API 엔드포인트 테스트:**
```python
# tests/integration/test_api.py
import pytest
from fastapi.testclient import TestClient
from src.api.server import app

client = TestClient(app)

class TestAPIEndpoints:
    def test_chat_completions_endpoint(self):
        response = client.post("/v1/chat/completions", json={
            "model": "student-0.6B",
            "messages": [{"role": "user", "content": "Hello"}]
        })
        assert response.status_code == 200
        assert "choices" in response.json()
    
    def test_training_status_endpoint(self):
        response = client.get("/api/v1/training/status")
        assert response.status_code == 200
        assert "status" in response.json()
    
    def test_evaluation_results_endpoint(self):
        # 먼저 평가 실행
        eval_response = client.post("/api/v1/evaluation/run", json={
            "model": "student-0.6B",
            "test_type": "reasoning"
        })
        assert eval_response.status_code == 200
        
        experiment_id = eval_response.json()["experiment_id"]
        
        # 결과 조회
        result_response = client.get(f"/api/v1/evaluation/results/{experiment_id}")
        assert result_response.status_code == 200
        assert "accuracy" in result_response.json()
```

**파이프라인 통합 테스트:**
```python
# tests/integration/test_full_pipeline.py
import pytest
from src.distillation.engine import DistillationEngine
from src.evaluation.framework import EvaluationFramework

class TestFullPipeline:
    def test_sft_to_evaluation_pipeline(self, mock_dataset):
        # SFT 학습
        engine = DistillationEngine()
        trained_model = engine.run_sft_pipeline(mock_dataset)
        
        # 평가 실행
        framework = EvaluationFramework()
        result = framework.evaluate_model(trained_model, "reasoning")
        
        assert result.accuracy > 0.5  # 최소 성능 기준
        assert result.latency_ms < 5000  # 최대 지연 시간
    
    def test_dpo_experiment_pipeline(self, mock_sft_model):
        engine = DistillationEngine()
        
        # 다양한 β값으로 DPO 실험
        beta_values = [0.1, 0.3, 0.5]
        results = {}
        
        for beta in beta_values:
            result = engine.run_dpo_experiments(mock_sft_model, [beta])
            results[beta] = result[beta]
        
        # 최적 β값 찾기
        best_beta = max(results.keys(), key=lambda b: results[b].accuracy)
        assert results[best_beta].accuracy > 0.6
```

### 성능 테스트 전략

**부하 테스트:**
```python
# tests/performance/test_load.py
import pytest
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

class TestLoadPerformance:
    @pytest.mark.slow
    def test_concurrent_requests(self):
        """동시 요청 처리 능력 테스트"""
        
        async def make_request(session, prompt):
            async with session.post("/v1/chat/completions", json={
                "model": "student-0.6B",
                "messages": [{"role": "user", "content": prompt}]
            }) as response:
                return await response.json()
        
        async def run_load_test():
            connector = aiohttp.TCPConnector(limit=100)
            async with aiohttp.ClientSession(connector=connector) as session:
                tasks = []
                for i in range(50):  # 50개 동시 요청
                    task = make_request(session, f"Test prompt {i}")
                    tasks.append(task)
                
                results = await asyncio.gather(*tasks)
                return results
        
        # 실행 및 검증
        results = asyncio.run(run_load_test())
        assert len(results) == 50
        assert all(result.get("choices") for result in results)
    
    def test_memory_usage(self):
        """메모리 사용량 테스트"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # 대규모 배치 처리
        engine = DistillationEngine()
        large_dataset = create_large_test_dataset(1000)
        engine.run_sft_pipeline(large_dataset)
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # 메모리 증가가 2GB 이하인지 확인
        assert memory_increase < 2 * 1024 * 1024 * 1024
```

### 테스트 데이터 관리

**테스트 픽스처:**
```python
# tests/fixtures/datasets.py
import pytest
from src.data.datasets import SFTDataset, DPODataset

@pytest.fixture
def mock_sft_dataset():
    """소규모 SFT 테스트 데이터셋"""
    data = [
        {"instruction": "Translate to English", "input": "안녕하세요", "output": "Hello"},
        {"instruction": "Summarize", "input": "Long text...", "output": "Summary"},
    ]
    return SFTDataset(data)

@pytest.fixture
def mock_dpo_dataset():
    """소규모 DPO 테스트 데이터셋"""
    data = [
        {
            "prompt": "What is AI?",
            "chosen": [{"role": "assistant", "content": "AI is..."}],
            "rejected": [{"role": "assistant", "content": "I don't know"}]
        }
    ]
    return DPODataset(data)

@pytest.fixture
def mock_models():
    """가짜 모델 객체 (실제 모델 로딩 없이)"""
    from unittest.mock import Mock
    return {
        "teacher": Mock(),
        "student": Mock()
    }
```

### CI/CD 통합

**GitHub Actions 워크플로우:**
```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          pip install uv
          uv sync
      
      - name: Run unit tests
        run: uv run pytest tests/unit/ -v --cov=src
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  integration-tests:
    runs-on: ubuntu-latest
    needs: unit-tests
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          pip install uv
          uv sync
      
      - name: Run integration tests
        run: uv run pytest tests/integration/ -v

  performance-tests:
    runs-on: ubuntu-latest
    needs: [unit-tests, integration-tests]
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          pip install uv
          uv sync
      
      - name: Run performance tests
        run: uv run pytest tests/performance/ -v -m slow
```

## 설정 관리

### 계층적 설정 아키텍처

**1. 기본 설정 파일 구조:**
```
config/
├── base.yaml                    # 기본 설정
├── models.yaml                  # 모델별 설정
├── training.yaml                # 학습 설정
├── evaluation.yaml              # 평가 설정
├── api.yaml                     # API 서버 설정
├── environments/                # 환경별 설정
│   ├── development.yaml
│   ├── staging.yaml
│   └── production.yaml
└── experiments/                 # 실험별 설정
    ├── sft_experiment_001.yaml
    └── dpo_experiment_001.yaml
```

**2. 기본 설정 (config/base.yaml):**
```yaml
# 프로젝트 기본 설정
project:
  name: "serving_exam"
  version: "1.0.0"
  description: "TRL 디스틸레이션 교육용 프로젝트"

# 시스템 설정
system:
  python_version: "3.12"
  device_priority: ["cuda", "mps", "cpu"]
  random_seed: 42
  log_level: "INFO"

# 경로 설정
paths:
  data_root: "./data"
  models_root: "./models"
  results_root: "./results"
  logs_root: "./logs"
  cache_root: "./cache"

# 데이터베이스 설정 (선택사항)
database:
  type: "sqlite"  # sqlite, postgresql, mysql
  url: "sqlite:///./data/experiments.db"
```

**3. 모델 설정 (config/models.yaml):**
```yaml
# 교사 모델 (8B)
teacher_model:
  name: "meta-llama/Meta-Llama-3.1-8B-Instruct"
  type: "huggingface"
  device: "cuda"
  dtype: "float16"
  max_length: 4096
  batch_size: 8

# 학생 모델 (0.6B)
student_model:
  name: "microsoft/DialoGPT-small"  # 예시
  type: "huggingface"
  device: "cuda"
  dtype: "float16"
  max_length: 2048
  batch_size: 32

# 리랭커 모델
reranker_model:
  name: "jinaai/jina-reranker-v2-base-multilingual"
  device: "cuda"
  max_length: 512

# API 클라이언트 설정
api_clients:
  openai:
    base_url: "https://api.openai.com/v1"
    api_key: "${OPENAI_API_KEY}"
    timeout: 30
    max_retries: 3
  
  local_llm:
    base_url: "http://localhost:8000/v1"
    api_key: "EMPTY"
    timeout: 60
    max_retries: 5
```

**4. 학습 설정 (config/training.yaml):**
```yaml
# SFT 학습 설정
sft:
  learning_rate: 5e-5
  num_epochs: 3
  batch_size: 8
  gradient_accumulation_steps: 4
  warmup_steps: 100
  weight_decay: 0.01
  max_grad_norm: 1.0
  save_steps: 500
  eval_steps: 100
  logging_steps: 10
  
  # 데이터 설정
  data:
    train_file: "./data/sft/train.jsonl"
    val_file: "./data/sft/val.jsonl"
    max_length: 2048
    truncation: true
    padding: true

# DPO 학습 설정
dpo:
  beta_values: [0.1, 0.3, 0.5, 0.7]
  learning_rate: 1e-6
  num_epochs: 2
  batch_size: 4
  gradient_accumulation_steps: 8
  warmup_steps: 50
  weight_decay: 0.01
  max_grad_norm: 1.0
  save_steps: 250
  eval_steps: 50
  logging_steps: 5
  
  # 데이터 설정
  data:
    train_file: "./data/dpo/train.jsonl"
    val_file: "./data/dpo/val.jsonl"
    max_length: 2048
    truncation: true
    padding: true

# 공통 학습 설정
training:
  output_dir: "./models/checkpoints"
  logging_dir: "./logs/training"
  save_total_limit: 3
  load_best_model_at_end: true
  metric_for_best_model: "eval_loss"
  greater_is_better: false
  early_stopping_patience: 5
```

**5. 평가 설정 (config/evaluation.yaml):**
```yaml
# 평가 기본 설정
evaluation:
  output_dir: "./results/evaluations"
  batch_size: 16
  max_length: 2048
  
# 테스트 스위트 설정
test_suites:
  reasoning:
    name: "추론 능력 테스트"
    dataset: "./data/test/reasoning.jsonl"
    metrics: ["accuracy", "f1", "bleu"]
    
  creative:
    name: "창의적 글쓰기 테스트"
    dataset: "./data/test/creative.jsonl"
    metrics: ["creativity_score", "coherence", "diversity"]
    
  mixed_language:
    name: "다국어 혼합 테스트"
    dataset: "./data/test/mixed_language.jsonl"
    metrics: ["accuracy", "language_detection", "consistency"]

# 평가 지표 설정
metrics:
  accuracy:
    name: "정확도"
    higher_is_better: true
    
  latency_ms:
    name: "지연 시간 (ms)"
    higher_is_better: false
    
  cost_per_1k_tokens:
    name: "1K 토큰당 비용"
    higher_is_better: false
    
  memory_usage_mb:
    name: "메모리 사용량 (MB)"
    higher_is_better: false

# 비교 평가 설정
comparison:
  baseline_model: "teacher-8B"
  target_models: ["student-0.6B-sft", "student-0.6B-dpo"]
  significance_threshold: 0.05
  cost_calculation:
    teacher_cost_per_1k: 0.002
    student_cost_per_1k: 0.0001
```

**6. API 서버 설정 (config/api.yaml):**
```yaml
# FastAPI 서버 설정
server:
  host: "0.0.0.0"
  port: 8000
  workers: 1
  reload: false
  log_level: "info"

# 모델 서빙 설정
model_serving:
  default_model: "student-0.6B-dpo"
  max_concurrent_requests: 10
  request_timeout: 60
  max_tokens: 2048
  temperature: 0.7
  top_p: 0.9
  
# 스트리밍 설정
streaming:
  enabled: true
  chunk_size: 100
  delay_between_chunks: 0.01

# 속도 제한 설정
rate_limiting:
  enabled: true
  requests_per_minute: 60
  burst_size: 10

# 캐싱 설정
caching:
  enabled: true
  ttl_seconds: 300
  max_size: 1000
```

### 환경별 설정 관리

**개발 환경 (config/environments/development.yaml):**
```yaml
# 개발 환경 오버라이드
system:
  log_level: "DEBUG"

training:
  sft:
    num_epochs: 1  # 빠른 테스트용
    save_steps: 50

evaluation:
  batch_size: 4  # 메모리 절약

server:
  reload: true
  workers: 1
```

**프로덕션 환경 (config/environments/production.yaml):**
```yaml
# 프로덕션 환경 오버라이드
system:
  log_level: "WARNING"

server:
  reload: false
  workers: 4

rate_limiting:
  requests_per_minute: 1000

caching:
  ttl_seconds: 3600
  max_size: 10000
```

### 설정 로딩 시스템

**설정 관리자 (src/utils/config.py):**
```python
import yaml
import os
from pathlib import Path
from typing import Dict, Any

class ConfigManager:
    def __init__(self, config_dir: str = "config", environment: str = "development"):
        self.config_dir = Path(config_dir)
        self.environment = environment
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """계층적 설정 로딩"""
        # 1. 기본 설정 로드
        base_config = self._load_yaml("base.yaml")
        
        # 2. 모듈별 설정 로드
        modules = ["models", "training", "evaluation", "api"]
        for module in modules:
            module_config = self._load_yaml(f"{module}.yaml")
            base_config.update(module_config)
        
        # 3. 환경별 설정 오버라이드
        env_config = self._load_yaml(f"environments/{self.environment}.yaml")
        self._deep_update(base_config, env_config)
        
        # 4. 환경 변수 치환
        self._config = self._substitute_env_vars(base_config)
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """YAML 파일 로드"""
        filepath = self.config_dir / filename
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _deep_update(self, base: Dict, update: Dict):
        """딕셔너리 깊은 업데이트"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value
    
    def _substitute_env_vars(self, config: Any) -> Any:
        """환경 변수 치환"""
        if isinstance(config, dict):
            return {k: self._substitute_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._substitute_env_vars(item) for item in config]
        elif isinstance(config, str) and config.startswith("${") and config.endswith("}"):
            env_var = config[2:-1]
            return os.getenv(env_var, config)
        else:
            return config
    
    def get(self, key: str, default=None):
        """설정 값 가져오기 (점 표기법 지원)"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    @property
    def config(self) -> Dict[str, Any]:
        """전체 설정 반환"""
        return self._config.copy()

# 전역 설정 인스턴스
config = ConfigManager()
```

### 동적 설정 관리

**실험별 설정 (config/experiments/):**
```yaml
# config/experiments/sft_experiment_001.yaml
name: "SFT 기본 실험"
description: "8B → 0.6B 기본 SFT 학습"
base_config: "training.yaml"

# 오버라이드 설정
overrides:
  sft:
    learning_rate: 3e-5
    num_epochs: 5
    batch_size: 16
  
  data:
    train_file: "./data/sft/experiment_001/train.jsonl"
    val_file: "./data/sft/experiment_001/val.jsonl"

# 실험 메타데이터
metadata:
  created_by: "Master"
  created_at: "2025-12-02"
  tags: ["sft", "baseline", "experiment"]
```

## 인증/보안 아키텍처

### API 인증 시스템

**JWT 기반 인증:**
```python
# src/api/auth.py
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime, timedelta

security = HTTPBearer()

class AuthManager:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.algorithm = "HS256"
    
    def create_access_token(self, user_id: str, expires_delta: timedelta = None):
        to_encode = {"sub": user_id}
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(hours=24)
        
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, credentials: HTTPAuthorizationCredentials = Depends(security)):
        try:
            payload = jwt.decode(credentials.credentials, self.secret_key, algorithms=[self.algorithm])
            user_id = payload.get("sub")
            if user_id is None:
                raise HTTPException(status_code=401, detail="Invalid token")
            return user_id
        except jwt.PyJWTError:
            raise HTTPException(status_code=401, detail="Invalid token")

# 의존성 주입
async def get_current_user(user_id: str = Depends(auth_manager.verify_token)):
    return user_id
```

**API 키 관리:**
```python
# src/api/api_keys.py
from typing import Dict, Optional
import hashlib
import secrets

class APIKeyManager:
    def __init__(self):
        self.api_keys: Dict[str, Dict] = {}
    
    def generate_api_key(self, user_id: str, name: str) -> str:
        """API 키 생성"""
        key = f"sk-{secrets.token_urlsafe(32)}"
        hashed_key = hashlib.sha256(key.encode()).hexdigest()
        
        self.api_keys[hashed_key] = {
            "user_id": user_id,
            "name": name,
            "created_at": datetime.utcnow(),
            "last_used": None,
            "usage_count": 0
        }
        
        return key
    
    def validate_api_key(self, api_key: str) -> Optional[str]:
        """API 키 검증"""
        hashed_key = hashlib.sha256(api_key.encode()).hexdigest()
        
        if hashed_key in self.api_keys:
            key_info = self.api_keys[hashed_key]
            key_info["last_used"] = datetime.utcnow()
            key_info["usage_count"] += 1
            return key_info["user_id"]
        
        return None
```

### 보안 미들웨어

**속도 제한:**
```python
# src/api/rate_limiting.py
from fastapi import HTTPException, Request
from collections import defaultdict
import time

class RateLimiter:
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)
    
    def is_allowed(self, key: str) -> bool:
        now = time.time()
        minute_ago = now - 60
        
        # 오래된 요청 제거
        self.requests[key] = [req_time for req_time in self.requests[key] if req_time > minute_ago]
        
        # 현재 요청 추가
        if len(self.requests[key]) >= self.requests_per_minute:
            return False
        
        self.requests[key].append(now)
        return True

# 미들웨어
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    limiter = RateLimiter()
    
    if not limiter.is_allowed(client_ip):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    response = await call_next(request)
    return response
```

**입력 검증:**
```python
# src/api/validation.py
from pydantic import BaseModel, validator
import re

class ChatCompletionRequest(BaseModel):
    model: str
    messages: list
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False
    
    @validator('temperature')
    def validate_temperature(cls, v):
        if not 0 <= v <= 2:
            raise ValueError('Temperature must be between 0 and 2')
        return v
    
    @validator('max_tokens')
    def validate_max_tokens(cls, v):
        if v <= 0 or v > 4096:
            raise ValueError('Max tokens must be between 1 and 4096')
        return v
    
    @validator('messages')
    def validate_messages(cls, v):
        if not v:
            raise ValueError('Messages cannot be empty')
        
        for message in v:
            if not isinstance(message, dict):
                raise ValueError('Each message must be a dictionary')
            if 'role' not in message or 'content' not in message:
                raise ValueError('Each message must have role and content')
            if message['role'] not in ['user', 'assistant', 'system']:
                raise ValueError('Invalid role')
        
        return v
```

### 데이터 보안

**민감 정보 마스킹:**
```python
# src/utils/security.py
import re
from typing import Any, Dict

class SecurityUtils:
    @staticmethod
    def mask_sensitive_data(data: Any) -> Any:
        """민감 정보 마스킹"""
        if isinstance(data, dict):
            masked = {}
            for key, value in data.items():
                if SecurityUtils._is_sensitive_key(key):
                    masked[key] = SecurityUtils._mask_value(value)
                else:
                    masked[key] = SecurityUtils.mask_sensitive_data(value)
            return masked
        elif isinstance(data, list):
            return [SecurityUtils.mask_sensitive_data(item) for item in data]
        else:
            return data
    
    @staticmethod
    def _is_sensitive_key(key: str) -> bool:
        """민감 정보 키 식별"""
        sensitive_patterns = [
            r'password', r'token', r'key', r'secret', r'credential',
            r'api_key', r'auth', r'private', r'confidential'
        ]
        
        key_lower = key.lower()
        return any(re.search(pattern, key_lower) for pattern in sensitive_patterns)
    
    @staticmethod
    def _mask_value(value: str) -> str:
        """값 마스킹"""
        if len(value) <= 4:
            return "*" * len(value)
        return value[:2] + "*" * (len(value) - 4) + value[-2:]
```

**로그 보안:**
```python
# src/utils/secure_logging.py
import logging
import json
from src.utils.security import SecurityUtils

class SecureLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def log_request(self, request_data: Dict):
        """요청 로깅 (민감 정보 제외)**
        masked_data = SecurityUtils.mask_sensitive_data(request_data)
        self.logger.info(f"Request: {json.dumps(masked_data)}")
    
    def log_response(self, response_data: Dict):
        """응답 로깅 (민감 정보 제외)**
        masked_data = SecurityUtils.mask_sensitive_data(response_data)
        self.logger.info(f"Response: {json.dumps(masked_data)}")
```