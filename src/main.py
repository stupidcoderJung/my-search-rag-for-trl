"""
Serving Exam - TRL 디스틸레이션 교육용 프로젝트

Main entry point for RAG proxy server and distillation pipeline.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.api.server import create_app
from src.utils.config import get_config
from src.utils.logging import setup_logging


async def main():
    """Main application entry point."""
    # Load configuration
    config_manager = get_config()
    config = config_manager.config

    # Setup logging
    log_level = config.get("system", {}).get("log_level", "INFO") or "INFO"
    setup_logging(log_level)

    # Create FastAPI app
    app = create_app(config)

    import uvicorn

    # Run server
    server_config = config.get("server", {})
    host = server_config.get("host", "0.0.0.0") or "0.0.0.0"
    port = server_config.get("port", 8003) or 8003
    reload = server_config.get("reload", False) or False
    log_level = str(server_config.get("log_level", "info") or "info").lower()

    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
        log_level=log_level,
    )


if __name__ == "__main__":
    asyncio.run(main())
