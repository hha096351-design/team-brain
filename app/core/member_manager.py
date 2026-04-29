import json
from typing import List, Optional, Dict
from loguru import logger
from app.db import crud
from app.db.database import async_session
from app.db.models import Member


class MemberManager:
    async def add_member(
        self,
        name: str,
        feishu_user_id: str,
        feishu_name: str = None,
        skills: List[str] = None,
        strengths: str = None,
        weaknesses: str = None,
    ) -> Member:
        async with async_session() as session:
            existing = await crud.get_member_by_feishu_id(session, feishu_user_id)
            if existing:
                logger.warning(f"Member with feishu_id {feishu_user_id} already exists")
                return existing

            member = await crud.create_member(
                session,
                name=name,
                feishu_user_id=feishu_user_id,
                feishu_name=feishu_name,
                skills=skills,
                strengths=strengths,
                weaknesses=weaknesses,
            )
            logger.info(f"Added member: {name}")
            return member

    async def update_member_skills(self, feishu_user_id: str, skills: List[str]) -> bool:
        async with async_session() as session:
            member = await crud.get_member_by_feishu_id(session, feishu_user_id)
            if not member:
                return False

            await crud.update_member(session, member.id, skills=json.dumps(skills))
            logger.info(f"Updated skills for {member.name}")
            return True

    async def update_member_info(self, feishu_user_id: str, **kwargs) -> bool:
        async with async_session() as session:
            member = await crud.get_member_by_feishu_id(session, feishu_user_id)
            if not member:
                return False

            await crud.update_member(session, member.id, **kwargs)
            logger.info(f"Updated info for {member.name}")
            return True

    async def get_member(self, feishu_user_id: str) -> Optional[Member]:
        async with async_session() as session:
            return await crud.get_member_by_feishu_id(session, feishu_user_id)

    async def get_all_active_members(self) -> List[Member]:
        async with async_session() as session:
            return await crud.get_all_active_members(session)

    async def deactivate_member(self, feishu_user_id: str) -> bool:
        async with async_session() as session:
            member = await crud.get_member_by_feishu_id(session, feishu_user_id)
            if not member:
                return False

            await crud.update_member(session, member.id, status="inactive")
            logger.info(f"Deactivated member: {member.name}")
            return True

    async def activate_member(self, feishu_user_id: str) -> bool:
        async with async_session() as session:
            member = await crud.get_member_by_feishu_id(session, feishu_user_id)
            if not member:
                return False

            await crud.update_member(session, member.id, status="active")
            logger.info(f"Activated member: {member.name}")
            return True

    def format_member_profile(self, member: Member) -> str:
        skills = json.loads(member.skills) if member.skills else []
        profile = f"👤 {member.name}\n"
        profile += f"   飞书ID: {member.feishu_user_id}\n"
        profile += f"   技能: {', '.join(skills) if skills else '未设置'}\n"
        if member.strengths:
            profile += f"   优势: {member.strengths}\n"
        if member.weaknesses:
            profile += f"   短板: {member.weaknesses}\n"
        profile += f"   状态: {member.status}"
        return profile

    async def list_all_members(self) -> str:
        members = await self.get_all_active_members()
        if not members:
            return "暂无团队成员"

        result = f"👥 团队成员列表（{len(members)}人）\n"
        result += "━━━━━━━━━━━━━━━━\n"
        for m in members:
            result += self.format_member_profile(m) + "\n\n"
        return result


member_manager = MemberManager()
