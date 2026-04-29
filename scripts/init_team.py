import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.member_manager import member_manager
from app.db.database import init_db
from loguru import logger


async def add_member_interactive():
    print("\n--- 添加团队成员 ---")
    name = input("姓名: ").strip()
    if not name:
        print("姓名不能为空")
        return

    feishu_user_id = input("飞书 open_id: ").strip()
    if not feishu_user_id:
        print("飞书ID不能为空")
        return

    feishu_name = input("飞书显示名 (可选): ").strip() or None

    skills_input = input("技能 (逗号分隔，可选): ").strip()
    skills = [s.strip() for s in skills_input.split(",") if s.strip()] if skills_input else None

    strengths = input("优势描述 (可选): ").strip() or None
    weaknesses = input("短板描述 (可选): ").strip() or None

    member = await member_manager.add_member(
        name=name,
        feishu_user_id=feishu_user_id,
        feishu_name=feishu_name,
        skills=skills,
        strengths=strengths,
        weaknesses=weaknesses,
    )

    print(f"\n✅ 成功添加成员: {member.name} (ID: {member.feishu_user_id})")


async def main():
    print("=" * 50)
    print("TeamBrain 团队初始化向导")
    print("=" * 50)

    logger.info("Initializing database...")
    await init_db()
    logger.info("Database ready")

    while True:
        print("\n1. 添加团队成员")
        print("2. 查看所有成员")
        print("3. 退出")

        choice = input("\n请选择操作 (1/2/3): ").strip()

        if choice == "1":
            await add_member_interactive()
        elif choice == "2":
            members_list = await member_manager.list_all_members()
            print(f"\n{members_list}")
        elif choice == "3":
            print("\n初始化完成！")
            break
        else:
            print("无效选择，请重试")


if __name__ == "__main__":
    asyncio.run(main())
