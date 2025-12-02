#!/bin/bash

# Development environment setup script for serving_exam
# This script creates the necessary directory structure and sets up the environment

set -e  # Exit on any error

echo "🚀 Setting up serving_exam development environment..."

# Create necessary directories if they don't exist
echo "📁 Creating directory structure..."
mkdir -p data/{raw,sft,dpo,test}
mkdir -p models/{checkpoints,teacher,student}
mkdir -p results/{evaluations,experiments,visualizations,reports}
mkdir -p logs/{experiments,training,evaluation}
mkdir -p cache

# Set proper permissions
echo "🔐 Setting permissions..."
chmod 755 data models results logs cache
chmod -R 755 data/* models/* results/* logs/* cache

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Please install uv first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies with uv..."
uv sync

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.12"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $REQUIRED_VERSION or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python version check passed: $PYTHON_VERSION"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Environment variables for serving_exam
ENVIRONMENT=development
LOG_LEVEL=DEBUG

# API Keys (set your actual keys here)
OPENAI_API_KEY=your-openai-key-here

# Model URLs (adjust as needed)
MAIN_LLM_URL=http://127.0.0.1:8000/v1
ROUTER_LLM_URL=http://127.0.0.1:8000/v1
ROUTER_LLM_URL_NEGATIVE=http://127.0.0.1:8002/v1

# Search Engine
SEARXNG_URL=http://127.0.0.1:8081/search
EOF
    echo "✅ .env file created. Please update with your actual API keys."
fi

# Create basic README if it doesn't exist
if [ ! -f README.md ] || [ ! -s README.md ]; then
    echo "📖 Creating README.md..."
    cat > README.md << EOF
# Serving Exam - TRL 디스틸레이션 교육용 프로젝트

## 빠른 시작

\`\`\`bash
# 개발 환경 설정
./scripts/setup.sh

# 서버 시작
uv run python src/main.py
\`\`\`

## 프로젝트 구조

- \`src/\` - 핵심 소스 코드
- \`config/\` - 설정 파일
- \`data/\` - 학습 데이터
- \`models/\` - 모델 저장소
- \`results/\` - 결과 저장소
- \`logs/\` - 로그 파일
- \`scripts/\` - 실행 스크립트

## 문서

자세한 문서는 \`docs/\` 디렉토리를 참조하세요.
EOF
fi

echo "✅ Development environment setup complete!"
echo ""
echo "🎯 Next steps:"
echo "   1. Update .env file with your API keys"
echo "   2. Run: uv run python src/main.py"
echo "   3. Visit: http://localhost:8000/docs"
echo ""
echo "📚 For more information, see docs/ directory"