"""
RAG pipeline core functions extracted from rag_proxy_server.py.

This module contains the complete RAG pipeline with search, reranking,
and streaming support, adapted for the new modular architecture.
"""

import re
import json
import asyncio
import httpx
import time
import uuid
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime

# Import ML libraries
try:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    import trafilatura

    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    torch = None
    AutoModelForSequenceClassification = None
    AutoTokenizer = None
    trafilatura = None

from openai import AsyncOpenAI


class RAGPipeline:
    """Complete RAG pipeline with search, reranking, and streaming."""

    def __init__(self, config, logger):
        self.config = config
        self.logger = logger

        # Initialize global objects
        self.rerank_model = None
        self.rerank_tokenizer = None
        self.main_client = None
        self.router_client = None
        self.negative_router_client = None

        # Load configuration
        self._load_config()

    def _load_config(self):
        """Load RAG pipeline configuration."""
        # API clients configuration
        api_config = self.config.get("api_clients", {})

        self.main_llm_url = api_config.get("main_llm", {}).get(
            "base_url", "http://127.0.0.1:8000/v1"
        )
        self.main_model_name = api_config.get("main_llm", {}).get(
            "model_name", "Qwen/Qwen3-8B-AWQ"
        )

        self.router_llm_url = api_config.get("router_llm", {}).get(
            "base_url", "http://127.0.0.1:8000/v1"
        )
        self.router_model_name = api_config.get("router_llm", {}).get(
            "model_name", "Qwen/Qwen3-8B-AWQ"
        )

        self.router_llm_url_negative = api_config.get("negative_router_llm", {}).get(
            "base_url", "http://127.0.0.1:8002/v1"
        )
        self.router_model_name_negative = api_config.get("negative_router_llm", {}).get(
            "model_name", "unsloth/Qwen3-0.6B-GGUF:Q4_K_XL"
        )

        # Search configuration
        search_config = self.config.get("search", {})
        self.searxng_url = search_config.get(
            "searxng_url", "http://127.0.0.1:8081/search"
        )
        self.max_search_results_per_query = search_config.get(
            "max_results_per_query", 15
        )
        self.first_rerank_k = search_config.get("first_rerank_k", 10)
        self.final_k_context = search_config.get("final_k_context", 3)
        self.search_timeout = search_config.get("timeout", 10.0)

        # Reranker configuration
        reranker_config = self.config.get("reranker", {})
        self.rerank_model_name = reranker_config.get(
            "model_name", "jinaai/jina-reranker-v2-base-multilingual"
        )

    def initialize_clients(self):
        """Initialize OpenAI API clients."""
        self.main_client = AsyncOpenAI(base_url=self.main_llm_url, api_key="EMPTY")
        self.router_client = AsyncOpenAI(base_url=self.router_llm_url, api_key="EMPTY")
        self.negative_router_client = AsyncOpenAI(
            base_url=self.router_llm_url_negative, api_key="EMPTY"
        )

    def initialize_reranker(self, device):
        """Initialize reranker model and tokenizer."""
        if not ML_AVAILABLE:
            raise ImportError(
                "ML libraries not available. Please install torch, transformers, and trafilatura."
            )

        self.logger.info(
            "Loading reranker model", model=self.rerank_model_name, device=device
        )

        try:
            self.rerank_tokenizer = AutoTokenizer.from_pretrained(
                self.rerank_model_name, trust_remote_code=True
            )
            self.rerank_model = AutoModelForSequenceClassification.from_pretrained(
                self.rerank_model_name,
                torch_dtype=torch.float16 if device != "cpu" else torch.float32,
                trust_remote_code=True,
            ).to(device)
            self.rerank_model.eval()
            self.logger.info("Reranker model loaded successfully")
        except Exception as e:
            self.logger.error("Failed to load reranker model", error=str(e))
            raise

    def log_step(self, step: str, message: str):
        """Pretty logging helper."""
        now = datetime.now().strftime("%H:%M:%S")
        print(f"[{now}] {step} {message}")

    async def fetch_url_content(self, url: str) -> str:
        """Fetch and extract content from URL."""

        def _scrape():
            try:
                downloaded = trafilatura.fetch_url(url)
                if downloaded is None:
                    return ""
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
            text = await asyncio.to_thread(_scrape)
            if text:
                return text[:3000]
            return ""
        except Exception:
            return ""

    def run_jina_rerank(
        self, query: str, documents: List[str], device: str
    ) -> List[Tuple[int, float]]:
        """Run Jina Reranker to score document relevance."""
        if not documents or not ML_AVAILABLE:
            return []

        pairs = [[query, doc] for doc in documents]

        with torch.no_grad():
            inputs = self.rerank_tokenizer(
                pairs,
                padding=True,
                truncation=True,
                return_tensors="pt",
                max_length=1024,
            ).to(device)

            scores = self.rerank_model(**inputs).logits.squeeze(-1)
            scores = scores.cpu().numpy()

        if isinstance(scores, float):
            scores = [scores]

        ranked_indices = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
        return ranked_indices

    async def search_and_rerank(
        self, user_query: str, search_queries: List[str], device: str
    ) -> str:
        """Complete search and reranking pipeline."""
        self.log_step("🔎 SEARCH", f"Executing SearXNG for: {search_queries}")

        # Step 1: SearXNG search (parallel)
        unique_results = {}
        async with httpx.AsyncClient(timeout=self.search_timeout) as client:
            tasks = []
            for q in search_queries:
                params = {
                    "q": q,
                    "format": "json",
                    "categories": "news,general,science,social media",
                    "language": "ko-KR",
                    "time_range": "year",
                    "safesearch": "0",
                }
                tasks.append(client.get(self.searxng_url, params=params))

            responses = await asyncio.gather(*tasks, return_exceptions=True)

            for resp in responses:
                if isinstance(resp, Exception):
                    continue
                try:
                    data = resp.json()
                    results = data.get("results", [])
                    for item in results[: self.max_search_results_per_query]:
                        url = item.get("url")

                        # Filter spam domains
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
                                "rank_text": f"Title: {item.get('title', '')}\nContent: {item.get('content', '')}",
                            }
                except:
                    continue

        if not unique_results:
            self.log_step("⚠️ SEARCH", "No results found.")
            return ""

        candidates = list(unique_results.values())
        cand_texts = [c["rank_text"] for c in candidates]

        self.log_step(
            "📦 SEARCH", f"Found {len(candidates)} unique candidates (after dedup)."
        )

        # Step 2: First reranking (snippet-based)
        self.log_step(
            "⚖️  RERANK 1",
            f"1차 리랭킹 (snippet): {len(candidates)} candidates → Top {self.first_rerank_k}",
        )

        try:
            ranked_indices = await asyncio.to_thread(
                self.run_jina_rerank, user_query, cand_texts, device
            )
            top_scores = [
                f"{score:.4f}" for _, score in ranked_indices[: self.first_rerank_k]
            ]
            self.log_step(
                "📊 SCORES 1", f"Top {self.first_rerank_k} Scores: {top_scores}"
            )
        except Exception as e:
            self.logger.error("1차 Reranking failed: %s. Using default order.", str(e))
            ranked_indices = [(i, 0) for i in range(len(candidates))]

        # Select top K for scraping
        first_top_indices = [
            idx for idx, score in ranked_indices[: self.first_rerank_k]
        ]
        first_top_docs = [candidates[i] for i in first_top_indices]

        # Step 3: Deep scraping
        self.log_step("🕷️  SCRAPE", f"Scraping Top {len(first_top_docs)} pages...")
        scrape_tasks = [self.fetch_url_content(doc["url"]) for doc in first_top_docs]
        scraped_contents = await asyncio.gather(*scrape_tasks)

        scraped_docs = []
        for i, (doc, content) in enumerate(zip(first_top_docs, scraped_contents), 1):
            if content and len(content) > 50:
                self.log_step(
                    f"   [{i}]",
                    f"✅ SCRAPED ({len(content)} chars) | {doc['title'][:40]}...",
                )
                scraped_docs.append({"doc": doc, "content": content})
            else:
                self.log_step(
                    f"   [{i}]", f"⚠️ FAILED (using snippet) | {doc['title'][:40]}..."
                )
                scraped_docs.append({"doc": doc, "content": doc["snippet"]})

        # Step 4: Second reranking (content-based)
        self.log_step(
            "⚖️  RERANK 2",
            f"2차 리랭킹 (본문): {len(scraped_docs)} candidates → Top {self.final_k_context}",
        )

        scraped_texts = [
            f"Title: {item['doc']['title']}\nContent: {item['content']}"
            for item in scraped_docs
        ]

        try:
            second_ranked = await asyncio.to_thread(
                self.run_jina_rerank, user_query, scraped_texts, device
            )
            final_scores = [
                f"{score:.4f}" for _, score in second_ranked[: self.final_k_context]
            ]
            self.log_step(
                "📊 SCORES 2",
                f"Top {self.final_k_context} Final Scores: {final_scores}",
            )
        except Exception as e:
            self.logger.error("2차 Reranking failed: %s. Using default order.", str(e))
            second_ranked = [(i, 0) for i in range(len(scraped_docs))]

        # Final selection
        final_indices = [idx for idx, score in second_ranked[: self.final_k_context]]
        final_docs = [scraped_docs[i] for i in final_indices]

        # Step 5: Final context building
        final_context = []
        for i, item in enumerate(final_docs, 1):
            entry = (
                f"[{i}] Source: {item['doc']['title']}\n"
                f"URL: {item['doc']['url']}\n"
                f"Content: {item['content']}\n"
            )
            final_context.append(entry)

        final_text = "\n".join(final_context)
        self.log_step(
            "📊 FINAL CONTEXT", f"Total context length: {len(final_text)} characters"
        )

        return final_text

    async def analyze_intent_with_8b(
        self, messages: List[Dict[str, str]]
    ) -> Tuple[bool, str]:
        """Analyze user intent using 8B model."""
        self.log_step("🤔 INTENT", "Analyzing user intent with 8B model...")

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
            response = await self.main_client.chat.completions.create(
                model=self.main_model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=2560,
            )
            content = response.choices[0].message.content.strip()

            self.log_step(
                "💭 RAW 8B",
                f"Output: {content[:100]}..."
                if len(content) > 100
                else f"Output: {content}",
            )

            # Extract <think> reasoning (fallback to <thinking> for compatibility)
            think_pattern = re.compile(r"<(think|thinking)>(.*?)</\\1>", re.DOTALL)
            match = think_pattern.search(content)

            reasoning = ""
            if match:
                reasoning = match.group(2).strip()
            else:
                reasoning = content

            self.log_step("🧠 REASON", f"{reasoning}")

            if "Action: PASS" in content or "Action: PASS" in reasoning:
                self.log_step("🛑 DECISION", "PASS (No Search Needed)")
                return False, reasoning

            self.log_step("✅ DECISION", "SEARCH REQUIRED")
            return True, reasoning

        except Exception as e:
            self.logger.error("Intent Analysis Error: %s", str(e))
            return True, "Error in reasoning, defaulting to search."

    async def generate_search_queries(self, reasoning: str) -> List[str]:
        """Generate search queries using both positive and negative models for DPO data."""
        self.log_step(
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
                self.logger.error("Model %s failed: %s", model_name, str(e))
                return ""

        # Run both models in parallel
        chosen_text, rejected_text = await asyncio.gather(
            call_model(self.router_client, self.router_model_name),
            call_model(self.negative_router_client, self.router_model_name_negative),
        )

        # Clean <think> tags from chosen_text for DPO logging (backwards compatible)
        clean_chosen_text = re.sub(
            r"<(think|thinking)>.*?</\\1>", "", chosen_text, flags=re.DOTALL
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
            self.log_step("💾 DPO LOG", "Saved (Prompt, Chosen, Rejected) triplet.")

        # Process Chosen Text (Positive)
        self.log_step("🤖 POSITIVE 8B", f"Output: {chosen_text}")

        # Remove <think> tags (case-insensitive, supports legacy <thinking>)
        text = re.sub(
            r"<(think|thinking)>.*?</\\1>",
            "",
            chosen_text,
            flags=re.DOTALL | re.IGNORECASE,
        ).strip()

        # 줄바꿈 정규화
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # "Query:"로 시작하는 모든 줄 찾기
        queries = []
        for line in text.split("\n"):
            line = line.strip()
            if line.startswith("Query:"):
                query = line[6:].strip()  # "Query:" 제거
                if query and len(query) > 0:  # 빈 문자열이 아닌 경우만 추가
                    queries.append(query)

        # 3개 미만이면 빈 문자열로 채워서 항상 3개 반환
        while len(queries) < 3:
            queries.append("")

        self.log_step("📋 PARSED", f"Queries: {queries[:3]}")
        return queries[:3]

    def construct_system_prompt(self, orig_sys: str, context: str) -> str:
        """Construct system prompt with search context."""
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

    async def process_chat_completion(self, req, device: str):
        """Process complete chat completion with RAG pipeline."""
        request_id = f"chatcmpl-{uuid.uuid4()}"
        created_time = int(time.time())

        self.log_step("📥 REQUEST", f"Incoming request for model: {req.model}")

        session_messages = req.messages
        last_user_msg = session_messages[-1]["content"] if session_messages else ""

        # 1. Intent Analysis
        start_time = time.time()
        should_search, reasoning = await self.analyze_intent_with_8b(session_messages)
        intent_time = time.time() - start_time

        web_context = None
        queries = []
        search_time = 0

        if should_search:
            # 2. Query Generation
            query_start = time.time()
            queries = await self.generate_search_queries(reasoning)
            query_time = time.time() - query_start

            if not queries:
                queries = [last_user_msg]

            # 3. Search & Rerank
            search_start = time.time()
            web_context = await self.search_and_rerank(last_user_msg, queries, device)
            search_time = time.time() - search_start
        else:
            query_time = 0

        total_prep_time = time.time() - start_time
        self.log_step(
            "⏱️  TIMING",
            f"Intent: {intent_time:.2f}s | Query: {query_time:.2f}s | Search: {search_time:.2f}s | Total Prep: {total_prep_time:.2f}s",
        )

        # 4. Context Injection
        final_messages = []

        if session_messages and session_messages[0]["role"] == "system":
            orig_sys = session_messages[0]["content"]
            new_sys = (
                self.construct_system_prompt(orig_sys, web_context)
                if web_context
                else orig_sys
            )
            # Add instruction to avoid think tags in the final response
            final_system_prompt = new_sys + "\n\nIMPORTANT: Do NOT include any internal thinking process or <think> tags in your response. Provide only the final answer."
            final_messages.append({"role": "system", "content": final_system_prompt})
            final_messages.extend(session_messages[1:])
        else:
            base_sys = "You are a helpful assistant."
            new_sys = (
                self.construct_system_prompt(base_sys, web_context)
                if web_context
                else base_sys
            )
            # Add instruction to avoid think tags in the final response
            final_system_prompt = new_sys + "\n\nIMPORTANT: Do NOT include any internal thinking process or <think> tags in your response. Provide only the final answer."
            final_messages.append({"role": "system", "content": final_system_prompt})
            final_messages.extend(session_messages)

        self.log_step("📤 GENERATE", "Calling Main LLM for final response...")

        return request_id, created_time, final_messages, reasoning

    def extract_reasoning_to_openai_fields(
        self, content: str, intent_reasoning: str = ""
    ) -> Tuple[str, str]:
        """Split <think> content into reasoning and cleaned content for OpenAI schema."""

        think_pattern = re.compile(
            r"<(think|thinking)>(.*?)</\\1>", re.DOTALL | re.IGNORECASE
        )
        match = think_pattern.search(content)

        reasoning = intent_reasoning or ""
        clean_content = content

        if match:
            final_reasoning = match.group(2).strip()
            clean_content = think_pattern.sub("", content).strip()

            if reasoning:
                reasoning = (
                    f"[Intent Analysis]\n{reasoning}\n\n[Final Answer Reasoning]\n{final_reasoning}"
                )
            else:
                reasoning = final_reasoning
        elif intent_reasoning:
            reasoning = intent_reasoning

        return clean_content.strip(), reasoning

    def format_openai_response(
        self,
        response: Any,
        request_id: str,
        created_time: int,
        model_name: str,
        intent_reasoning: str = "",
    ) -> Dict[str, Any]:
        """Convert a main model response to OpenAI format with reasoning content."""

        resp_dict = response.model_dump()
        resp_dict["id"] = request_id
        resp_dict["created"] = created_time
        resp_dict["model"] = model_name
        resp_dict["object"] = "chat.completion"

        message = resp_dict["choices"][0]["message"]
        content = message.get("content", "") or ""

        clean_content, reasoning = self.extract_reasoning_to_openai_fields(
            content, intent_reasoning
        )

        message["content"] = clean_content
        if reasoning:
            message["reasoning_content"] = reasoning

        return resp_dict
