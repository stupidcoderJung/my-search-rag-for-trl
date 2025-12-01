#!/usr/bin/env bash
set -euo pipefail

# ====== PATHS ======
SERVE_DIR="$HOME/serving_exam"
LLAMA_DIR="$HOME/llama.cpp"
LOG_DIR="$SERVE_DIR/logs"

mkdir -p "$LOG_DIR"

# ====== CONFIG ======
# vLLM (main generator)  ✅ 1~2명용 라이트 세팅 반영
VLLM_MODEL="Qwen/Qwen3-8B-AWQ"
VLLM_PORT=8000
VLLM_HOST="0.0.0.0"

VLLM_MAX_LEN=8192           # 2048 -> 1536 (KV 캐시 더 축소)
VLLM_GPU_UTIL=0.48           # 0.55 -> 0.48 (캐시 선점 상한 하향)
VLLM_MAX_NUM_SEQS=2          # 4 -> 2 (동시 처리 슬롯 축소)
VLLM_MAX_BATCHED_TOKENS=1536 # 2048 -> 1536 (배치 버퍼 축소)

VLLM_LOG="$LOG_DIR/vllm.log"
VLLM_PID="$LOG_DIR/vllm.pid"

# llama-server (router/rewriter) ✅ 라우터 경량화 유지
LLAMA_MODEL="unsloth/Qwen3-0.6B-GGUF:Q4_K_XL"
LLAMA_PORT=8002
LLAMA_HOST="0.0.0.0"
LLAMA_NGL=30        # GPU 레이어 일부만
LLAMA_CTX=2048      # KV 캐시 절반

LLAMA_LOG="$LOG_DIR/llama_router.log"
LLAMA_PID="$LOG_DIR/llama_router.pid"

# RAG proxy (FastAPI)
PROXY_APP="rag_proxy_server:app"
PROXY_PORT=8001
PROXY_HOST="0.0.0.0"
PROXY_LOG="$LOG_DIR/rag_proxy.log"
PROXY_PID="$LOG_DIR/rag_proxy.pid"

# ====== HELPERS ======
is_running() {
  local pid_file="$1"
  [[ -f "$pid_file" ]] || return 1
  local pid
  pid=$(cat "$pid_file")
  ps -p "$pid" >/dev/null 2>&1
}

start_vllm() {
  if is_running "$VLLM_PID"; then
    echo "[vLLM] already running (pid=$(cat "$VLLM_PID"))"
    return
  fi
  echo "[vLLM] starting..."
  cd "$SERVE_DIR"
  nohup uv run python -m vllm.entrypoints.openai.api_server \
    --model "$VLLM_MODEL" \
    --host "$VLLM_HOST" \
    --port "$VLLM_PORT" \
    --max-model-len "$VLLM_MAX_LEN" \
    --gpu-memory-utilization "$VLLM_GPU_UTIL" \
    --max-num-seqs "$VLLM_MAX_NUM_SEQS" \
    --max-num-batched-tokens "$VLLM_MAX_BATCHED_TOKENS" \
    > "$VLLM_LOG" 2>&1 &
  echo $! > "$VLLM_PID"
  echo "[vLLM] pid=$!"
}

start_llama() {
  if is_running "$LLAMA_PID"; then
    echo "[llama-router] already running (pid=$(cat "$LLAMA_PID"))"
    return
  fi
  echo "[llama-router] starting..."
  cd "$LLAMA_DIR"
  nohup ./build/bin/llama-server \
    -hf "$LLAMA_MODEL" \
    --host "$LLAMA_HOST" \
    --port "$LLAMA_PORT" \
    -ngl "$LLAMA_NGL" \
    -c "$LLAMA_CTX" \
    > "$LLAMA_LOG" 2>&1 &
  echo $! > "$LLAMA_PID"
  echo "[llama-router] pid=$!"
}

start_proxy() {
  if is_running "$PROXY_PID"; then
    echo "[rag-proxy] already running (pid=$(cat "$PROXY_PID"))"
    return
  fi
  echo "[rag-proxy] starting..."
  cd "$SERVE_DIR"
  nohup uv run uvicorn "$PROXY_APP" \
    --host "$PROXY_HOST" \
    --port "$PROXY_PORT" \
    > "$PROXY_LOG" 2>&1 &
  echo $! > "$PROXY_PID"
  echo "[rag-proxy] pid=$!"
}

# ====== UPDATED STOP (process-group kill) ======
stop_one() {
  local name="$1"
  local pid_file="$2"
  if is_running "$pid_file"; then
    local pid
    pid=$(cat "$pid_file")
    echo "[$name] stopping process-group of pid=$pid ..."
    local pgid
    pgid=$(ps -o pgid= "$pid" | tr -d ' ')
    kill -TERM -"${pgid}" || true
    sleep 1
    if ps -p "$pid" >/dev/null 2>&1; then
      echo "[$name] still alive, force kill group..."
      kill -KILL -"${pgid}" || true
    fi
    rm -f "$pid_file"
    echo "[$name] stopped."
  else
    echo "[$name] not running."
  fi
}

status_all() {
  echo "===== STATUS ====="
  if is_running "$VLLM_PID"; then
    echo "[vLLM] running pid=$(cat "$VLLM_PID") port=$VLLM_PORT"
  else
    echo "[vLLM] stopped"
  fi

  if is_running "$LLAMA_PID"; then
    echo "[llama-router] running pid=$(cat "$LLAMA_PID") port=$LLAMA_PORT"
  else
    echo "[llama-router] stopped"
  fi

  if is_running "$PROXY_PID"; then
    echo "[rag-proxy] running pid=$(cat "$PROXY_PID") port=$PROXY_PORT"
  else
    echo "[rag-proxy] stopped"
  fi

  echo ""
  echo "Processes (ps):"
  ps aux | grep -E "vllm|llama-server|uvicorn|rag_proxy_server" | grep -v grep || true

  echo ""
  echo "GPU (nvidia-smi):"
  nvidia-smi || true

  echo "=================="
}

tail_logs() {
  echo "===== TAIL LOGS ====="
  echo "[vLLM] $VLLM_LOG"
  echo "[llama-router] $LLAMA_LOG"
  echo "[rag-proxy] $PROXY_LOG"
  echo "---------------------"
  tail -n 80 "$VLLM_LOG" || true
  tail -n 80 "$LLAMA_LOG" || true
  tail -n 80 "$PROXY_LOG" || true
}

case "${1:-}" in
  start)
    start_vllm
    start_llama
    start_proxy
    ;;
  stop)
    stop_one "rag-proxy" "$PROXY_PID"
    stop_one "llama-router" "$LLAMA_PID"
    stop_one "vLLM" "$VLLM_PID"
    ;;
  restart)
    "$0" stop
    "$0" start
    ;;
  status)
    status_all
    ;;
  logs)
    tail_logs
    ;;
  *)
    echo "Usage: $0 {start|stop|restart|status|logs}"
    exit 1
    ;;
esac
