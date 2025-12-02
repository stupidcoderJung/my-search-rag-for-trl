import re
import logging
import json
import asyncio
import httpx
import time
import uuid
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime

# ====== [CORE] Reranking & Scraping Libraries ======
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import trafilatura

from fastapi import FastAPI
from fastapi.responses import JSONResponse, StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

# ================= CONFIGURATION =================
# 1. Main LLM (똑똑한 모델: 답변 생성 및 의도 파악)
MAIN_LLM_URL = "http://127.0.0.1:8000/v1"
MAIN_MODEL_NAME = "Qwen/Qwen3-8B-AWQ"

# 2. Router LLM (빠른 모델: 검색어 생성)
# ROUTER_LLM_URL = "http://127.0.0.1:8002/v1"
# ROUTER_MODEL_NAME = "unsloth/Qwen3-0.6B-GGUF:Q4_K_XL"

ROUTER_LLM_URL = "http://127.0.0.1:8000/v1"
ROUTER_MODEL_NAME = "Qwen/Qwen3-8B-AWQ"

# Negative Model (Bad Response for DPO)
ROUTER_LLM_URL_NEGATIVE = "http://127.0.0.1:8002/v1"
ROUTER_MODEL_NAME_NEGATIVE = "unsloth/Qwen3-0.6B-GGUF:Q4_K_XL"

# 3. Search Engine (SearXNG)
SEARXNG_URL = "http://127.0.0.1:8081/search"
MAX_SEARCH_RESULTS_PER_QUERY = 15  # 검색어 1개당 가져올 문서 수 (5→10 증가)
FIRST_RERANK_K = 10  # 1차 리랭킹 (snippet 기반) → 상위 K개 선택
FINAL_K_CONTEXT = 3  # 2차 리랭킹 (본문 기반) → 최종 K개 선택
SEARCH_TIMEOUT = 10.0  # 검색 타임아웃 (초) - SearXNG 설정에 맞춰 증가

# 4. Reranker Model (Jina AI V2 - Multilingual)
RERANK_MODEL_NAME = "jinaai/jina-reranker-v2-base-multilingual"
# 하드웨어 가속 설정 (NVIDIA CUDA > Apple MPS > CPU)
device = (
    "cuda"
    if torch.cuda.is_available()
    else "mps"
    if torch.backends.mps.is_available()
    else "cpu"
)

# ================= LOGGING SETUP =================
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",  # 메시지만 깔끔하게 출력 (타임스탬프는 함수 내에서 처리)
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("AgentRAG")
# httpx의 지저분한 로그 끄기
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

app = FastAPI(title="Agentic RAG Proxy (Jina V2 + Scraper)")

# ================= GLOBAL OBJECTS =================
# OpenAI API 호환 클라이언트
main_client = AsyncOpenAI(base_url=MAIN_LLM_URL, api_key="EMPTY")
router_client = AsyncOpenAI(base_url=ROUTER_LLM_URL, api_key="EMPTY")
negative_router_client = AsyncOpenAI(base_url=ROUTER_LLM_URL_NEGATIVE, api_key="EMPTY")

# Reranker 모델 (Startup 시 로드)
rerank_model = None
rerank_tokenizer = None


def log_step(step: str, message: str):
    """예쁜 로그 출력을 위한 헬퍼"""
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {step} {message}")


@app.on_event("startup")
async def startup_event():
    """서버 시작 시 무거운 Reranker 모델을 미리 로드합니다."""
    global rerank_model, rerank_tokenizer
    log_step("🚀 STARTUP", f"Loading Reranker Model: {RERANK_MODEL_NAME}")
    log_step("⚙️  DEVICE", f"Running on: {device.upper()}")

    try:
        rerank_tokenizer = AutoTokenizer.from_pretrained(
            RERANK_MODEL_NAME, trust_remote_code=True
        )
        rerank_model = AutoModelForSequenceClassification.from_pretrained(
            RERANK_MODEL_NAME,
            torch_dtype=torch.float16 if device != "cpu" else torch.float32,
            trust_remote_code=True,
        ).to(device)
        rerank_model.eval()  # 추론 모드 전환
        log_step("✅ SUCCESS", "Reranker Loaded Successfully!")
    except Exception as e:
        logger.error(f"❌ Failed to load Reranker: {e}")
        raise e


# ================= DATA MODELS =================
class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Dict[str, str]]
    temperature: Optional[float] = 0.2
    max_tokens: Optional[int] = 1024
    stream: Optional[bool] = False


# ================= HELPER FUNCTIONS =================


# 1. [SCRAPER] 웹페이지 본문 추출
async def fetch_url_content(url: str) -> str:
    """URL 내용을 비동기 스레드에서 스크래핑합니다."""

    def _scrape():
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded is None:
                return ""
            # 본문만 깔끔하게 추출
            return trafilatura.extract(
                downloaded,
                include_comments=False,
                include_tables=True,
                include_images=False,
                no_fallback=True,
            )
        except Exception:
            return ""

    try:
        # trafilatura는 동기 함수이므로 별도 스레드에서 실행
        text = await asyncio.to_thread(_scrape)
        if text:
            return text[:3000]  # 너무 긴 텍스트는 3000자로 제한
        return ""
    except Exception:
        return ""


# 2. [RERANKER] Jina AI 모델 실행
def run_jina_rerank(query: str, documents: List[str]) -> List[Tuple[int, float]]:
    """
    Jina Reranker를 사용하여 문서의 관련성 점수를 계산합니다.
    (동기 함수 -> asyncio.to_thread로 호출 예정)
    """
    if not documents:
        return []

    # Jina V2는 [Query, Document] 쌍으로 입력받음
    pairs = [[query, doc] for doc in documents]

    with torch.no_grad():
        inputs = rerank_tokenizer(
            pairs, padding=True, truncation=True, return_tensors="pt", max_length=1024
        ).to(device)

        # Logits 계산
        scores = rerank_model(**inputs).logits.squeeze(-1)
        # CPU로 이동 및 numpy 변환
        scores = scores.cpu().numpy()

    if isinstance(scores, float):
        scores = [scores]

    # (원래 인덱스, 점수) 튜플 리스트 생성 및 정렬
    ranked_indices = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    return ranked_indices


# 3. [SEARCH ORCHESTRATOR] 검색 -> 리랭킹 -> 스크래핑 통합 로직
async def search_and_rerank(user_query: str, search_queries: List[str]) -> str:
    """
    1. SearXNG 멀티 쿼리 검색
    2. 중복 제거
    3. Jina Reranking (상위 N개 선정)
    4. 선정된 문서 스크래핑
    """
    log_step("🔎 SEARCH", f"Executing SearXNG for: {search_queries}")

    # --- Step 1: SearXNG 검색 (병렬) ---
    unique_results = {}
    async with httpx.AsyncClient(timeout=SEARCH_TIMEOUT) as client:
        tasks = []
        for q in search_queries:
            # 검색 파라미터 최적화 (engines는 settings.yml 설정 따름)
            params = {
                "q": q,
                "format": "json",
                "categories": "news,general,science,social media",  # 다양한 카테고리
                "language": "ko-KR",  # 한국어 우선
                "time_range": "year",  # 1년 이내로 확장 (더 많은 결과)
                "safesearch": "0",  # 필터링 최소화로 더 많은 결과
            }
            tasks.append(client.get(SEARXNG_URL, params=params))

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        for resp in responses:
            if isinstance(resp, Exception):
                continue
            try:
                data = resp.json()
                results = data.get("results", [])
                for item in results[:MAX_SEARCH_RESULTS_PER_QUERY]:
                    url = item.get("url")

                    # [FILTER] 스팸 도메인 필터링
                    if any(
                        bad in url
                        for bad in [
                            ".cn",
                            ".cy",
                            ".xyz",
                            ".top",
                            "spam",
                            "baidu.com",
                            "zhihu.com",
                            "google.com",
                        ]
                    ):
                        continue

                    if url and url not in unique_results:
                        unique_results[url] = {
                            "title": item.get("title", ""),
                            "snippet": item.get("content", ""),
                            "url": url,
                            # 리랭킹 시 점수 계산용 텍스트 (제목 + 요약)
                            "rank_text": f"Title: {item.get('title', '')}\nContent: {item.get('content', '')}",
                        }
            except:
                continue

    if not unique_results:
        log_step("⚠️ SEARCH", "No results found.")
        return ""  # 검색 결과 없음

    candidates = list(unique_results.values())
    cand_texts = [c["rank_text"] for c in candidates]

    # 검색 결과 상세 로깅
    log_step("📦 SEARCH", f"Found {len(candidates)} unique candidates (after dedup).")
    log_step("📋 RAW RESULTS", "Top 5 search results:")
    for i, c in enumerate(candidates[:5], 1):
        log_step(f"   [{i}]", f"{c['title'][:60]}... | {c['url']}")

    # --- Step 2: 1차 리랭킹 (Snippet 기반) ---
    log_step(
        "⚖️  RERANK 1",
        f"1차 리랭킹 (snippet): {len(candidates)} candidates → Top {FIRST_RERANK_K}",
    )
    try:
        # GPU 연산은 메인 루프를 막을 수 있으므로 스레드 풀 사용
        ranked_indices = await asyncio.to_thread(
            run_jina_rerank, user_query, cand_texts
        )

        # 상위 점수 로깅
        top_scores = [f"{score:.4f}" for _, score in ranked_indices[:FIRST_RERANK_K]]
        log_step("📊 SCORES 1", f"Top {FIRST_RERANK_K} Scores: {top_scores}")

    except Exception as e:
        logger.error(f"1차 Reranking failed: {e}. Using default order.")
        ranked_indices = [(i, 0) for i in range(len(candidates))]

    # 상위 K개만 선택 (스크래핑 대상)
    first_top_indices = [idx for idx, score in ranked_indices[:FIRST_RERANK_K]]
    first_top_docs = [candidates[i] for i in first_top_indices]

    # 1차 리랭킹 결과 로깅
    log_step("🏆 RERANKED 1", f"Top {FIRST_RERANK_K} documents (snippet-based):")
    for i, (doc, (idx, score)) in enumerate(
        zip(first_top_docs, ranked_indices[:FIRST_RERANK_K]), 1
    ):
        log_step(f"   [{i}]", f"Score: {score:.4f} | {doc['title'][:50]}...")

    # --- Step 3: Deep Scraping (1차 선정된 문서만) ---
    log_step("🕷️  SCRAPE", f"Scraping Top {len(first_top_docs)} pages...")
    scrape_tasks = [fetch_url_content(doc["url"]) for doc in first_top_docs]
    scraped_contents = await asyncio.gather(*scrape_tasks)

    # 스크래핑 성공한 것만 필터링
    scraped_docs = []
    log_step("📝 SCRAPING", "Content quality check:")
    for i, (doc, content) in enumerate(zip(first_top_docs, scraped_contents), 1):
        if content and len(content) > 50:
            log_step(
                f"   [{i}]",
                f"✅ SCRAPED ({len(content)} chars) | {doc['title'][:40]}...",
            )
            scraped_docs.append({"doc": doc, "content": content})
        else:
            log_step(f"   [{i}]", f"⚠️ FAILED (using snippet) | {doc['title'][:40]}...")
            # snippet도 포함시켜서 기회 부여
            scraped_docs.append({"doc": doc, "content": doc["snippet"]})

    log_step("✅ SCRAPE DONE", f"{len(scraped_docs)} documents ready for 2nd reranking")

    # --- Step 4: 2차 리랭킹 (본문 기반) ---
    log_step(
        "⚖️  RERANK 2",
        f"2차 리랭킹 (본문): {len(scraped_docs)} candidates → Top {FINAL_K_CONTEXT}",
    )

    # 본문 텍스트로 리랭킹
    scraped_texts = [
        f"Title: {item['doc']['title']}\nContent: {item['content']}"
        for item in scraped_docs
    ]

    try:
        second_ranked = await asyncio.to_thread(
            run_jina_rerank, user_query, scraped_texts
        )

        # 상위 점수 로깅
        final_scores = [f"{score:.4f}" for _, score in second_ranked[:FINAL_K_CONTEXT]]
        log_step("📊 SCORES 2", f"Top {FINAL_K_CONTEXT} Final Scores: {final_scores}")

    except Exception as e:
        logger.error(f"2차 Reranking failed: {e}. Using default order.")
        second_ranked = [(i, 0) for i in range(len(scraped_docs))]

    # 최종 선택
    final_indices = [idx for idx, score in second_ranked[:FINAL_K_CONTEXT]]
    final_docs = [scraped_docs[i] for i in final_indices]

    # 최종 결과 로깅
    log_step("🏆 FINAL", f"Top {FINAL_K_CONTEXT} documents (content-based):")
    for i, (item, (idx, score)) in enumerate(
        zip(final_docs, second_ranked[:FINAL_K_CONTEXT]), 1
    ):
        log_step(f"   [{i}]", f"Score: {score:.4f} | {item['doc']['title'][:50]}...")
        log_step(f"       ", f"URL: {item['doc']['url']}")

    # --- Step 5: Final Context Building ---
    final_context = []
    for i, item in enumerate(final_docs, 1):
        entry = (
            f"[{i}] Source: {item['doc']['title']}\n"
            f"URL: {item['doc']['url']}\n"
            f"Content: {item['content']}\n"
        )
        final_context.append(entry)

    final_text = "\n".join(final_context)
    log_step("📊 FINAL CONTEXT", f"Total context length: {len(final_text)} characters")

    return final_text


# 4. [INTENT ANALYZER] 8B 모델로 의도 및 추론 생성
async def analyze_intent_with_8b(messages: List[Dict[str, str]]) -> Tuple[bool, str]:
    """
    8B 모델을 사용하여 사용자의 의도를 파악하고, 검색이 필요한지 판단합니다.
    <think> 태그 내에 추론 과정을 출력하도록 유도합니다.
    """
    log_step("🤔 INTENT", "Analyzing user intent with 8B model...")

    # 시스템 메시지 제외하고 최근 대화만 전달 (너무 길면 비효율적)
    relevant_msgs = [m for m in messages if m["role"] != "system"][-5:]

    prompt = (
        "You are an intelligent reasoning engine. Your task is to analyze the user's request and conversation history.\n"
        "1. Determine if the user's request requires external information (search) or if it can be answered directly.\n"
        "2. If search is needed, explain WHAT needs to be searched and WHY. Identify specific keywords (proper nouns).\n"
        "3. If no search is needed (greeting, small talk, general knowledge), output 'Action: PASS'.\n\n"
        "IMPORTANT: Output your internal thought process inside <think> tags.\n"
        "Example:\n"
        "<think>\n"
        "User is asking about the weather. I need to check the forecast for Seoul.\n"
        "</think>\n\n"
        "Conversation History:\n"
    )

    for m in relevant_msgs:
        prompt += f"{m['role'].upper()}: {m['content']}\n"

    prompt += "\nAnalysis:"

    try:
        response = await main_client.chat.completions.create(
            model=MAIN_MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=2560,
        )
        content = response.choices[0].message.content.strip()

        log_step(
            "💭 RAW 8B",
            f"Output: {content[:100]}..."
            if len(content) > 100
            else f"Output: {content}",
        )

        # <think> 추출
        think_pattern = re.compile(r"<think>(.*?)</think>", re.DOTALL)
        match = think_pattern.search(content)

        reasoning = ""
        if match:
            reasoning = match.group(1).strip()
        else:
            # 태그가 없으면 전체를 reasoning으로 간주하되, PASS 체크
            reasoning = content

        log_step("🧠 REASON", f"{reasoning}")

        if "Action: PASS" in content or "Action: PASS" in reasoning:
            log_step("🛑 DECISION", "PASS (No Search Needed)")
            return False, reasoning

        log_step("✅ DECISION", "SEARCH REQUIRED")
        return True, reasoning

    except Exception as e:
        logger.error(f"Intent Analysis Error: {e}")
        # 에러 시 안전하게 검색 시도
        return True, "Error in reasoning, defaulting to search."


# 5. [QUERY GENERATOR] 0.6B 모델로 검색어 생성
async def generate_search_queries(reasoning: str) -> List[str]:
    """
    8B 모델(Positive)과 0.6B 모델(Negative)을 모두 실행하여 DPO 데이터를 수집하고,
    Positive 모델의 결과를 검색어로 사용합니다.
    """
    log_step(
        "📝 QUERY GEN",
        "Generating queries with Positive (8B) & Negative (0.6B) models...",
    )

    prompt = (
        "Generate 3 search queries. Follow these rules exactly:\n\n"
        "RULES:\n"
        "1. Korea-related topics → Korean queries. Others → English.\n"
        "2. Use keywords only, not sentences.\n"
        "3. Format: 'Query: [terms]'\n"
        "4. NO thinking, NO explanations.\n"
        "5. Exactly 3 queries.\n\n"
        "EXAMPLES:\n"
        "Input: Korean executives meeting\n"
        "Query: 젠슨황 이재용 만남\n"
        "Query: Jensen Huang Lee Jae-yong meeting\n\n"
        "Input: iPhone release\n"
        "Query: 아이폰 16 출시일\n"
        "Query: iPhone 16 release date\n\n"
        f"Input: {reasoning}\n\n"
        "Output:"
    )

    async def call_model(client, model_name):
        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1280,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Model {model_name} failed: {e}")
            return ""

    # Run both models in parallel
    chosen_text, rejected_text = await asyncio.gather(
        call_model(router_client, ROUTER_MODEL_NAME),
        call_model(negative_router_client, ROUTER_MODEL_NAME_NEGATIVE),
    )

    # Remove <think> tags from chosen_text for DPO logging
    clean_chosen_text = re.sub(
        r"<think>.*?</think>", "", chosen_text, flags=re.DOTALL
    ).strip()

    # Log DPO Data
    if chosen_text and rejected_text:
        dpo_entry = {
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "chosen": clean_chosen_text,
            "rejected": rejected_text,
        }
        with open("dpo_dataset.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(dpo_entry, ensure_ascii=False) + "\n")
        log_step("💾 DPO LOG", "Saved (Prompt, Chosen, Rejected) triplet.")

    # Process Chosen Text (Positive)
    log_step("🤖 POSITIVE 8B", f"Output: {chosen_text}")

    # <think> 태그 제거
    text = re.sub(r"<think>.*?</think>", "", chosen_text, flags=re.DOTALL).strip()

    queries = []
    for line in text.split("\n"):
        clean_line = line.strip()
        if clean_line.lower().startswith("query:"):
            q = clean_line[6:].strip()
            if q:
                queries.append(q)
        elif clean_line and len(clean_line) < 50:  # "Query:" 없어도 짧으면 쿼리로 인정
            queries.append(clean_line)

    log_step("📋 PARSED", f"Queries: {queries[:3]}")
    return queries[:3]


# 6. [PROMPT] 시스템 프롬프트 조립
def construct_system_prompt(orig_sys: str, context: str) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    return (
        f"Current Date: {now}\n"
        "You are an intelligent assistant. Answer the user's question using the [Search Results] provided below.\n"
        "Rules:\n"
        "1. Prioritize the content in [Search Results].\n"
        "2. Write a comprehensive, professional, and detailed response.\n"
        "3. Do NOT use citation markers like [1], [2] in the final output.\n"
        "4. If the results don't contain the answer, state that you don't know based on the context.\n\n"
        "### Search Results (Reranked & Verified):\n"
        f"{context}\n\n"
        "### User Instructions:\n"
        f"{orig_sys}"
    )


# ====== API ENDPOINT ======
@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    request_id = f"chatcmpl-{uuid.uuid4()}"
    created_time = int(time.time())

    log_step("📥 REQUEST", f"Incoming request for model: {req.model}")

    session_messages = req.messages
    last_user_msg = session_messages[-1]["content"] if session_messages else ""

    # 1. [Async] Intent Analysis (8B)
    start_time = time.time()
    should_search, reasoning = await analyze_intent_with_8b(session_messages)
    intent_time = time.time() - start_time

    web_context = None
    queries = []
    search_time = 0

    if should_search:
        # 2. [Async] Query Generation (0.6B)
        query_start = time.time()
        queries = await generate_search_queries(reasoning)
        query_time = time.time() - query_start

        if not queries:
            queries = [last_user_msg]  # 쿼리 생성 실패 시 원본 질문 사용

        # 3. [Async] Search & Rerank
        search_start = time.time()
        web_context = await search_and_rerank(last_user_msg, queries)
        search_time = time.time() - search_start
    else:
        query_time = 0

    total_prep_time = time.time() - start_time
    log_step(
        "⏱️  TIMING",
        f"Intent: {intent_time:.2f}s | Query: {query_time:.2f}s | Search: {search_time:.2f}s | Total Prep: {total_prep_time:.2f}s",
    )

    # 4. Context Injection
    final_messages = []

    if session_messages and session_messages[0]["role"] == "system":
        orig_sys = session_messages[0]["content"]
        new_sys = (
            construct_system_prompt(orig_sys, web_context) if web_context else orig_sys
        )
        final_messages.append({"role": "system", "content": new_sys})
        final_messages.extend(session_messages[1:])
    else:
        base_sys = "You are a helpful assistant."
        new_sys = (
            construct_system_prompt(base_sys, web_context) if web_context else base_sys
        )
        final_messages.append({"role": "system", "content": new_sys})
        final_messages.extend(session_messages)

    log_step("📤 GENERATE", "Calling Main LLM for final response...")

    # 5. Main Generation (8B)
    if req.stream:

        async def stream_generator():
            try:
                # 첫 청크로 Reasoning 전달
                if reasoning:
                    init_chunk = {
                        "id": request_id,
                        "object": "chat.completion.chunk",
                        "created": created_time,
                        "model": req.model,
                        "choices": [
                            {
                                "index": 0,
                                "delta": {"reasoning_content": reasoning},
                                "finish_reason": None,
                            }
                        ],
                    }
                    yield f"data: {json.dumps(init_chunk)}\n\n"

                stream = await main_client.chat.completions.create(
                    model=MAIN_MODEL_NAME,
                    messages=final_messages,
                    temperature=req.temperature,
                    max_tokens=req.max_tokens,
                    stream=True,
                )

                is_thinking = False

                async for chunk in stream:
                    delta = chunk.choices[0].delta
                    content = delta.content or ""

                    if "<think>" in content:
                        is_thinking = True
                        content = content.replace("<think>", "")
                    if "</think>" in content:
                        is_thinking = False
                        content = content.replace("</think>", "")

                    if not content:
                        continue

                    chunk_data = chunk.model_dump()
                    chunk_data["id"] = request_id
                    chunk_data["created"] = created_time
                    chunk_data["model"] = req.model
                    chunk_data["object"] = "chat.completion.chunk"

                    if is_thinking:
                        chunk_data["choices"][0]["delta"]["content"] = None
                        chunk_data["choices"][0]["delta"]["reasoning_content"] = content
                    else:
                        chunk_data["choices"][0]["delta"]["content"] = content
                        if "reasoning_content" in chunk_data["choices"][0]["delta"]:
                            del chunk_data["choices"][0]["delta"]["reasoning_content"]

                    yield f"data: {json.dumps(chunk_data)}\n\n"
                yield "data: [DONE]\n\n"

            except Exception as e:
                logger.error(f"Stream Error: {e}")
                err_resp = {"error": str(e)}
                yield f"data: {json.dumps(err_resp)}\n\n"

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    else:
        response = await main_client.chat.completions.create(
            model=MAIN_MODEL_NAME,
            messages=final_messages,
            temperature=req.temperature,
            max_tokens=req.max_tokens,
            stream=False,
        )

        resp_dict = response.model_dump()
        resp_dict["id"] = request_id
        resp_dict["created"] = created_time
        resp_dict["model"] = req.model
        resp_dict["object"] = "chat.completion"

        content = resp_dict["choices"][0]["message"]["content"]

        think_pattern = re.compile(r"<think>(.*?)</think>", re.DOTALL)
        match = think_pattern.search(content)

        if match:
            final_reasoning = match.group(1).strip()
            clean_text = think_pattern.sub("", content).strip()

            resp_dict["choices"][0]["message"]["content"] = clean_text
            combined_reasoning = f"[Intent Analysis]\n{reasoning}\n\n[Final Answer Reasoning]\n{final_reasoning}"
            resp_dict["choices"][0]["message"]["reasoning_content"] = combined_reasoning
        else:
            resp_dict["choices"][0]["message"]["reasoning_content"] = reasoning

        log_step("🏁 DONE", f"Response sent. Length: {len(content)}")
        return JSONResponse(content=resp_dict)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
