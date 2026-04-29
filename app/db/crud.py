import json
from typing import Optional, List
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Member, Task, SubTask, Conversation, ProgressReport


async def create_member(
    session: AsyncSession,
    name: str,
    feishu_user_id: str,
    feishu_name: str = None,
    skills: List[str] = None,
    strengths: str = None,
    weaknesses: str = None,
) -> Member:
    member = Member(
        name=name,
        feishu_user_id=feishu_user_id,
        feishu_name=feishu_name,
        skills=json.dumps(skills or []),
        strengths=strengths,
        weaknesses=weaknesses,
    )
    session.add(member)
    await session.commit()
    await session.refresh(member)
    return member


async def get_member_by_feishu_id(session: AsyncSession, feishu_user_id: str) -> Optional[Member]:
    result = await session.execute(select(Member).where(Member.feishu_user_id == feishu_user_id))
    return result.scalar_one_or_none()


async def get_member_by_id(session: AsyncSession, member_id: int) -> Optional[Member]:
    result = await session.execute(select(Member).where(Member.id == member_id))
    return result.scalar_one_or_none()


async def get_all_active_members(session: AsyncSession) -> List[Member]:
    result = await session.execute(select(Member).where(Member.status == "active"))
    return list(result.scalars().all())


async def update_member(session: AsyncSession, member_id: int, **kwargs) -> Optional[Member]:
    kwargs["updated_at"] = __import__("datetime").datetime.utcnow()
    await session.execute(update(Member).where(Member.id == member_id).values(**kwargs))
    await session.commit()
    return await get_member_by_id(session, member_id)


async def create_task(
    session: AsyncSession,
    title: str,
    description: str = None,
    context: str = None,
    created_by: str = None,
    deadline=None,
) -> Task:
    task = Task(
        title=title,
        description=description,
        context=context,
        created_by=created_by,
        deadline=deadline,
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def get_task_by_id(session: AsyncSession, task_id: int) -> Optional[Task]:
    result = await session.execute(select(Task).where(Task.id == task_id))
    return result.scalar_one_or_none()


async def update_task_status(session: AsyncSession, task_id: int, status: str) -> None:
    await session.execute(update(Task).where(Task.id == task_id).values(status=status, updated_at=__import__("datetime").datetime.utcnow()))
    await session.commit()


async def create_subtask(
    session: AsyncSession,
    task_id: int,
    member_id: int,
    title: str,
    description: str = None,
    requirements: str = None,
) -> SubTask:
    subtask = SubTask(
        task_id=task_id,
        member_id=member_id,
        title=title,
        description=description,
        requirements=requirements,
    )
    session.add(subtask)
    await session.commit()
    await session.refresh(subtask)
    return subtask


async def get_subtasks_by_task_id(session: AsyncSession, task_id: int) -> List[SubTask]:
    result = await session.execute(select(SubTask).where(SubTask.task_id == task_id))
    return list(result.scalars().all())


async def get_subtasks_by_member_id(session: AsyncSession, member_id: int) -> List[SubTask]:
    result = await session.execute(select(SubTask).where(SubTask.member_id == member_id))
    return list(result.scalars().all())


async def update_subtask_status(session: AsyncSession, subtask_id: int, status: str) -> None:
    await session.execute(update(SubTask).where(SubTask.id == subtask_id).values(status=status, updated_at=__import__("datetime").datetime.utcnow()))
    await session.commit()


async def save_conversation(
    session: AsyncSession,
    feishu_user_id: str,
    role: str,
    content: str,
    agent_type: str,
    task_id: int = None,
) -> Conversation:
    conv = Conversation(
        feishu_user_id=feishu_user_id,
        role=role,
        content=content,
        agent_type=agent_type,
        task_id=task_id,
    )
    session.add(conv)
    await session.commit()
    await session.refresh(conv)
    return conv


async def get_conversation_history(
    session: AsyncSession,
    feishu_user_id: str,
    agent_type: str,
    limit: int = 20,
) -> List[Conversation]:
    result = await session.execute(
        select(Conversation)
        .where(Conversation.feishu_user_id == feishu_user_id, Conversation.agent_type == agent_type)
        .order_by(Conversation.created_at.desc())
        .limit(limit)
    )
    return list(reversed(result.scalars().all()))


async def create_progress_report(
    session: AsyncSession,
    subtask_id: int,
    member_id: int,
    content: str,
    status: str = None,
) -> ProgressReport:
    report = ProgressReport(
        subtask_id=subtask_id,
        member_id=member_id,
        content=content,
        status=status,
    )
    session.add(report)
    await session.commit()
    await session.refresh(report)
    return report


async def get_progress_reports_by_subtask(session: AsyncSession, subtask_id: int) -> List[ProgressReport]:
    result = await session.execute(select(ProgressReport).where(ProgressReport.subtask_id == subtask_id))
    return list(result.scalars().all())
