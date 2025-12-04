"""
FastAPI application factory and server setup.

Creates and configures the RAG proxy server with proper lifecycle management.
"""

import asyncio
import time
import uuid
from contextlib import asynccontextmanager
from typing import Dict, List, Optional, Tuple, Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import trafilatura
import httpx

from ..utils.config import get_config
from ..utils.logging import get_logger


# Global objects for model and tokenizer
rerank_model = None
rerank_tokenizer = None
main_client = None
router_client = None
negative_router_client = None

logger = get_logger(__name__)


class ChatCompletionRequest(BaseModel):
    """Chat completion request model."""

    model: str
    messages: List[Dict[str, str]]
    temperature: Optional[float] = 0.2
    max_tokens: Optional[int] = 1024
    stream: Optional[bool] = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global \
        rerank_model, \
        rerank_tokenizer, \
        main_client, \
        router_client, \
        negative_router_client

    config = get_config()
    logger.info("Starting up RAG proxy server...")

    # Load reranker model
    reranker_config = config.get("reranker", {})
    model_name = reranker_config.get(
        "model_name", "jinaai/jina-reranker-v2-base-multilingual"
    )
    device = reranker_config.get(
        "device", "cuda" if torch.cuda.is_available() else "cpu"
    )

    logger.info("Loading reranker model", model=model_name, device=device)

    try:
        rerank_tokenizer = AutoTokenizer.from_pretrained(
            model_name, trust_remote_code=True
        )
        rerank_model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if device != "cpu" else torch.float32,
            trust_remote_code=True,
        ).to(device)
        rerank_model.eval()
        logger.info("Reranker model loaded successfully")
    except Exception as e:
        logger.error("Failed to load reranker model", error=str(e))
        raise

    # Initialize API clients
    api_config = config.get("api_clients", {})

    main_client = AsyncOpenAI(
        base_url=api_config.get("main_llm", {}).get(
            "base_url", "http://127.0.0.1:8000/v1"
        ),
        api_key=api_config.get("main_llm", {}).get("api_key", "EMPTY"),
    )

    router_client = AsyncOpenAI(
        base_url=api_config.get("router_llm", {}).get(
            "base_url", "http://127.0.0.1:8000/v1"
        ),
        api_key=api_config.get("router_llm", {}).get("api_key", "EMPTY"),
    )

    negative_router_client = AsyncOpenAI(
        base_url=api_config.get("negative_router_llm", {}).get(
            "base_url", "http://127.0.0.1:8002/v1"
        ),
        api_key=api_config.get("negative_router_llm", {}).get("api_key", "EMPTY"),
    )

    logger.info("API clients initialized")

    yield

    logger.info("Shutting down RAG proxy server...")


def create_app(config) -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title="Agentic RAG Proxy",
        description="RAG proxy server with reranking and streaming support",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Add routes
    app.add_api_route("/v1/chat/completions", chat_completions, methods=["POST"])
    app.add_api_route("/health", health_check, methods=["GET"])

    return app


async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": time.time()}


async def chat_completions(req: ChatCompletionRequest):
    """Main chat completions endpoint."""
    request_id = f"chatcmpl-{uuid.uuid4()}"
    created_time = int(time.time())

    logger.info(
        "Incoming chat completion request",
        model=req.model,
        request_id=request_id,
        stream=req.stream,
    )

    # For now, return a simple response
    # TODO: Implement full RAG pipeline from original rag_proxy_server.py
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
                    "content": "RAG proxy server is running. Full pipeline implementation in progress.",
                },
                "finish_reason": "stop",
            }
        ],
    }

    return JSONResponse(content=response_data)
