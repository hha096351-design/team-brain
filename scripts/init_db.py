"""
初始化数据库脚本

创建数据库表和默认管理员账号
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from app.db.database import init_db, async_session
from app.db.crud import get_user_by_username, create_user


async def main():
    print("正在初始化数据库...")

    # 创建表
    await init_db()
    print("数据库表已创建")

    # 创建默认管理员
    async with async_session() as session:
        admin = await get_user_by_username(session, "admin")
        if not admin:
            await create_user(
                session,
                username="admin",
                password="admin123",
                display_name="管理员",
                role="admin",
            )
            print("已创建默认管理员账号:")
            print("  用户名: admin")
            print("  密码: admin123")
            print("  请登录后立即修改密码！")
        else:
            print("管理员账号已存在，跳过创建")

    # 创建数据目录
    data_dir = Path(__file__).parent.parent / "data"
    (data_dir / "knowledge" / "public").mkdir(parents=True, exist_ok=True)
    (data_dir / "knowledge" / "personal").mkdir(parents=True, exist_ok=True)
    (data_dir / "submissions").mkdir(parents=True, exist_ok=True)
    print("数据目录已创建")

    print("\n初始化完成！")
    print("运行 'python start.py' 启动服务")


if __name__ == "__main__":
    asyncio.run(main())
