"""
TeamBrain 智慧大脑 - 主入口

使用新的 Gateway 架构
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loguru import logger

logger.remove()
logger.add(
    sys.stderr,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
)


def main():
    """主函数"""
    import uvicorn
    from agent.config.settings import get_settings

    settings = get_settings()

    logger.info("=" * 50)
    logger.info("TeamBrain 智慧大脑 v2.0.0")
    logger.info(f"端口: {settings.gateway.port}")
    logger.info("=" * 50)

    uvicorn.run(
        "gateway.server:create_app",
        host=settings.gateway.host,
        port=settings.gateway.port,
        reload=True,
        factory=True,
    )


if __name__ == "__main__":
    main()
