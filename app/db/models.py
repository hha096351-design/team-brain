from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=False)
    email = Column(String(100))
    role = Column(String(20), default="member")
    member_id = Column(Integer, ForeignKey("members.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    member = relationship("Member", back_populates="user", foreign_keys=[member_id])
    knowledge_items = relationship("KnowledgeItem", back_populates="owner")
    submissions = relationship("Submission", foreign_keys="Submission.submitter_id", back_populates="submitter")


class Member(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    feishu_user_id = Column(String(100), unique=True, nullable=True)
    feishu_name = Column(String(100))
    skills = Column(Text)
    strengths = Column(Text)
    weaknesses = Column(Text)
    past_roles = Column(Text)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="member", uselist=False)
    subtasks = relationship("SubTask", back_populates="member")
    progress_reports = relationship("ProgressReport", back_populates="member")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    context = Column(Text)
    status = Column(String(20), default="created")
    created_by = Column(String(100))
    deadline = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    subtasks = relationship("SubTask", back_populates="task")
    conversations = relationship("Conversation", back_populates="task")
    knowledge_items = relationship("KnowledgeItem", back_populates="task")
    submissions = relationship("Submission", back_populates="task")


class SubTask(Base):
    __tablename__ = "subtasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    member_id = Column(Integer, ForeignKey("members.id"))
    title = Column(String(200), nullable=False)
    description = Column(Text)
    requirements = Column(Text)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    task = relationship("Task", back_populates="subtasks")
    member = relationship("Member", back_populates="subtasks")
    progress_reports = relationship("ProgressReport", back_populates="subtask")
    submissions = relationship("Submission", back_populates="subtask")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    feishu_user_id = Column(String(100), nullable=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    agent_type = Column(String(20), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", back_populates="conversations")


class ProgressReport(Base):
    __tablename__ = "progress_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subtask_id = Column(Integer, ForeignKey("subtasks.id"))
    member_id = Column(Integer, ForeignKey("members.id"))
    content = Column(Text, nullable=False)
    status = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    subtask = relationship("SubTask", back_populates="progress_reports")
    member = relationship("Member", back_populates="progress_reports")


class KnowledgeItem(Base):
    __tablename__ = "knowledge_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    file_path = Column(String(500))
    file_type = Column(String(50))
    file_size = Column(Integer)
    category = Column(String(50))
    tags = Column(Text)
    scope = Column(String(20), default="personal")
    owner_id = Column(Integer, ForeignKey("users.id"))
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="knowledge_items")
    task = relationship("Task", back_populates="knowledge_items")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    content = Column(Text)
    file_path = Column(String(500))
    submitter_id = Column(Integer, ForeignKey("users.id"))
    task_id = Column(Integer, ForeignKey("tasks.id"))
    subtask_id = Column(Integer, ForeignKey("subtasks.id"), nullable=True)
    status = Column(String(20), default="submitted")
    ai_review_result = Column(Text)
    human_review_result = Column(Text)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    knowledge_item_id = Column(Integer, ForeignKey("knowledge_items.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    submitter = relationship("User", foreign_keys=[submitter_id], back_populates="submissions")
    reviewer = relationship("User", foreign_keys=[reviewer_id])
    task = relationship("Task", back_populates="submissions")
    subtask = relationship("SubTask", back_populates="submissions")
    knowledge_item = relationship("KnowledgeItem")
