# 데이터 모델 문서

## 데이터베이스 스키마

이 프로젝트는 데이터베이스를 사용하지 않는 서버리스 아키텍처입니다.

## 데이터 모델

### Pydantic 모델
- **ChatCompletionRequest** - 채팅 완료 요청 모델
  - model: str
  - messages: List[Dict[str, str]]
  - temperature: Optional[float] = 0.2
  - max_tokens: Optional[int] = 1024
  - stream: Optional[bool] = False

### 데이터 흐름
1. 사용자 요청 수신
2. 의도 분석 (8B 모델)
3. 검색 쿼리 생성 (0.6B 모델)
4. SearXNG 검색 실행
5. Jina 리랭킹 (2단계)
6. 웹 콘텐츠 스크래핑
7. 최종 응답 생성

## 저장소
- **DPO 데이터셋** - dpo_dataset.jsonl (모델 훈련용)
- **로그 파일** - 라우터 및 프록시 로그