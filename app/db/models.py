from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class Member(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    feishu_user_id = Column(String(100), unique=True, nullable=False)
    feishu_name = Column(String(100))
    skills = Column(Text)
    strengths = Column(Text)
    weaknesses = Column(Text)
    past_roles = Column(Text)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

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


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    feishu_user_id = Column(String(100), nullable=False)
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
