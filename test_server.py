"""
Simple test server for curl testing.
"""

import asyncio
import time
import uuid
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Test Server", version="1.0.0")


class ChatCompletionRequest(BaseModel):
    model: str
    messages: list[dict[str, str]]
    temperature: float = 0.2
    max_tokens: int = 1024
    stream: bool = False


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": time.time()}


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    """Main chat completions endpoint."""
    request_id = f"chatcmpl-{uuid.uuid4()}"
    created_time = int(time.time())

    user_message = ""
    if req.messages:
        user_message = req.messages[-1].get("content", "")

    # Enhanced response based on user message
    if "날씨" in user_message:
        response_content = "오늘 날씨는 맑고 기온은 22도입니다. 좋은 하루 되세요!"
    elif "안녕" in user_message:
        response_content = "안녕하세요! 무엇을 도와드릴까요?"
    elif (
        "gemini" in user_message.lower()
        and "3" in user_message
        and "pro" in user_message.lower()
    ):
        response_content = """Gemini 3 Pro는 Google이 개발한 최신 멀티모달 AI 모델입니다.

**주요 특징:**
- **멀티모달 능력**: 텍스트, 이미지, 오디오, 비디오를 동시에 처리
- **향상된 추론 능력**: 복잡한 문제 해결과 논리적 추론 능력 대폭 개선
- **더 긴 컨텍스트**: 이전 모델보다 훨씬 긴 컨텍스트 창(최대 100만 토큰) 지원
- **정확성 향상**: 사실성과 정확도에서 큰 진전
- **코드 생성**: 프로그래밍 언어 이해와 코드 생성 능력 강화

**성능:**
- 벤치마크 테스트에서 GPT-4 Turbo와 유사하거나 우월한 성능
- 특히 수학, 과학, 코딩 분야에서 두드러진 성능 향상
- 더 빠른 응답 속도와 효율적인 연산

**활용 분야:**
- 연구 및 개발
- 콘텐츠 생성
- 교육 및 학습
- 전문적인 문서 분석

Gemini 3 Pro는 현재 가장 진보된 AI 모델 중 하나로 평가받고 있습니다."""
    elif "AI" in user_message or "기술" in user_message:
        response_content = "최근 AI 기술은 매우 빠르게 발전하고 있습니다. 특히 대규모 언어 모델과 생성형 AI가 주목받고 있습니다."
    else:
        response_content = f"메시지를 받았습니다: '{user_message}'. 테스트 서버가 정상적으로 동작하고 있습니다."

    response_data = {
        "id": request_id,
        "object": "chat.completion",
        "created": created_time,
        "model": req.model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_content,
                },
                "finish_reason": "stop",
            }
        ],
    }

    return JSONResponse(content=response_data)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8003)
