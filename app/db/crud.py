import json
from typing import Optional, List
from sqlalchemy import select, update, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import (
    Member, Task, SubTask, Conversation, ProgressReport,
    User, KnowledgeItem, Submission,
)
from app.auth import hash_password


# ==================== User CRUD ====================

async def create_user(
    session: AsyncSession,
    username: str,
    password: str,
    display_name: str,
    email: str = None,
    role: str = "member",
    member_id: int = None,
) -> User:
    user = User(
        username=username,
        password_hash=hash_password(password),
        display_name=display_name,
        email=email,
        role=role,
        member_id=member_id,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
    result = await session.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_username(session: AsyncSession, username: str) -> Optional[User]:
    result = await session.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_all_users(session: AsyncSession) -> List[User]:
    result = await session.execute(select(User).order_by(User.created_at))
    return list(result.scalars().all())


async def update_user(session: AsyncSession, user_id: int, **kwargs) -> Optional[User]:
    kwargs["updated_at"] = __import__("datetime").datetime.utcnow()
    if "password" in kwargs:
        kwargs["password_hash"] = hash_password(kwargs.pop("password"))
    await session.execute(update(User).where(User.id == user_id).values(**kwargs))
    await session.commit()
    return await get_user_by_id(session, user_id)


# ==================== Member CRUD ====================

async def create_member(
    session: AsyncSession,
    name: str,
    feishu_user_id: str = None,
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


# ==================== Task CRUD ====================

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


async def get_all_tasks(session: AsyncSession, status: str = None) -> List[Task]:
    stmt = select(Task)
    if status:
        stmt = stmt.where(Task.status == status)
    stmt = stmt.order_by(Task.created_at.desc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def update_task_status(session: AsyncSession, task_id: int, status: str) -> None:
    await session.execute(update(Task).where(Task.id == task_id).values(status=status, updated_at=__import__("datetime").datetime.utcnow()))
    await session.commit()


# ==================== SubTask CRUD ====================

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


# ==================== Conversation CRUD ====================

async def save_conversation(
    session: AsyncSession,
    role: str,
    content: str,
    agent_type: str,
    user_id: int = None,
    feishu_user_id: str = None,
    task_id: int = None,
) -> Conversation:
    conv = Conversation(
        user_id=user_id,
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
    user_id: int = None,
    feishu_user_id: str = None,
    agent_type: str = "brain",
    limit: int = 20,
) -> List[Conversation]:
    stmt = select(Conversation).where(Conversation.agent_type == agent_type)
    if user_id:
        stmt = stmt.where(Conversation.user_id == user_id)
    elif feishu_user_id:
        stmt = stmt.where(Conversation.feishu_user_id == feishu_user_id)
    stmt = stmt.order_by(Conversation.created_at.desc()).limit(limit)
    result = await session.execute(stmt)
    return list(reversed(result.scalars().all()))


# ==================== Knowledge CRUD ====================

async def create_knowledge_item(
    session: AsyncSession,
    title: str,
    owner_id: int,
    scope: str = "personal",
    description: str = None,
    file_path: str = None,
    file_type: str = None,
    file_size: int = None,
    category: str = None,
    tags: List[str] = None,
    task_id: int = None,
) -> KnowledgeItem:
    item = KnowledgeItem(
        title=title,
        description=description,
        file_path=file_path,
        file_type=file_type,
        file_size=file_size,
        category=category,
        tags=json.dumps(tags or []),
        scope=scope,
        owner_id=owner_id,
        task_id=task_id,
    )
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def get_knowledge_item_by_id(session: AsyncSession, item_id: int) -> Optional[KnowledgeItem]:
    result = await session.execute(select(KnowledgeItem).where(KnowledgeItem.id == item_id))
    return result.scalar_one_or_none()


async def get_knowledge_items(
    session: AsyncSession,
    owner_id: int = None,
    scope: str = None,
    category: str = None,
    keyword: str = None,
) -> List[KnowledgeItem]:
    stmt = select(KnowledgeItem)
    if owner_id:
        stmt = stmt.where(
            or_(
                KnowledgeItem.owner_id == owner_id,
                KnowledgeItem.scope == "public",
            )
        )
    if scope:
        stmt = stmt.where(KnowledgeItem.scope == scope)
    if category:
        stmt = stmt.where(KnowledgeItem.category == category)
    if keyword:
        stmt = stmt.where(
            or_(
                KnowledgeItem.title.contains(keyword),
                KnowledgeItem.description.contains(keyword),
            )
        )
    stmt = stmt.order_by(KnowledgeItem.created_at.desc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def update_knowledge_item(session: AsyncSession, item_id: int, **kwargs) -> Optional[KnowledgeItem]:
    kwargs["updated_at"] = __import__("datetime").datetime.utcnow()
    if "tags" in kwargs and isinstance(kwargs["tags"], list):
        kwargs["tags"] = json.dumps(kwargs["tags"])
    await session.execute(update(KnowledgeItem).where(KnowledgeItem.id == item_id).values(**kwargs))
    await session.commit()
    return await get_knowledge_item_by_id(session, item_id)


async def delete_knowledge_item(session: AsyncSession, item_id: int) -> bool:
    item = await get_knowledge_item_by_id(session, item_id)
    if not item:
        return False
    await session.delete(item)
    await session.commit()
    return True


# ==================== Submission CRUD ====================

async def create_submission(
    session: AsyncSession,
    title: str,
    submitter_id: int,
    task_id: int,
    description: str = None,
    content: str = None,
    file_path: str = None,
    subtask_id: int = None,
) -> Submission:
    submission = Submission(
        title=title,
        description=description,
        content=content,
        file_path=file_path,
        submitter_id=submitter_id,
        task_id=task_id,
        subtask_id=subtask_id,
        status="submitted",
    )
    session.add(submission)
    await session.commit()
    await session.refresh(submission)
    return submission


async def get_submission_by_id(session: AsyncSession, submission_id: int) -> Optional[Submission]:
    result = await session.execute(select(Submission).where(Submission.id == submission_id))
    return result.scalar_one_or_none()


async def get_submissions(
    session: AsyncSession,
    submitter_id: int = None,
    task_id: int = None,
    status: str = None,
    reviewer_id: int = None,
) -> List[Submission]:
    stmt = select(Submission)
    if submitter_id:
        stmt = stmt.where(Submission.submitter_id == submitter_id)
    if task_id:
        stmt = stmt.where(Submission.task_id == task_id)
    if status:
        stmt = stmt.where(Submission.status == status)
    if reviewer_id:
        stmt = stmt.where(Submission.reviewer_id == reviewer_id)
    stmt = stmt.order_by(Submission.created_at.desc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def update_submission(session: AsyncSession, submission_id: int, **kwargs) -> Optional[Submission]:
    kwargs["updated_at"] = __import__("datetime").datetime.utcnow()
    await session.execute(update(Submission).where(Submission.id == submission_id).values(**kwargs))
    await session.commit()
    return await get_submission_by_id(session, submission_id)


# ==================== ProgressReport CRUD ====================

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
