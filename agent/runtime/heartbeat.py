"""
心跳系统

负责：
- 定时任务调度
- 主动检查（进度、超时等）
- 静默时间管理
"""

import asyncio
from datetime import datetime, time
from typing import List, Callable, Awaitable, Optional
from loguru import logger


class HeartbeatTask:
    """心跳任务"""
    
    def __init__(
        self,
        name: str,
        handler: Callable[[], Awaitable[None]],
        interval_seconds: int,
        quiet_hours: Optional[tuple] = None
    ):
        self.name = name
        self.handler = handler
        self.interval_seconds = interval_seconds
        self.quiet_hours = quiet_hours
        self.last_run: Optional[datetime] = None


class HeartbeatRunner:
    """心跳运行器"""
    
    def __init__(self, config: dict = None):
        config = config or {}
        heartbeat_config = config.get("heartbeat", {})
        
        self.enabled = heartbeat_config.get("enabled", True)
        self.quiet_start = self._parse_time(
            heartbeat_config.get("quiet_hours", {}).get("start", "23:00")
        )
        self.quiet_end = self._parse_time(
            heartbeat_config.get("quiet_hours", {}).get("end", "08:00")
        )
        self._tasks: List[HeartbeatTask] = []
        self._running = False
        self._task: Optional[asyncio.Task] = None
    
    def _parse_time(self, time_str: str) -> time:
        """解析时间字符串"""
        parts = time_str.split(":")
        return time(int(parts[0]), int(parts[1]))
    
    def register_task(self, task: HeartbeatTask):
        """注册心跳任务"""
        self._tasks.append(task)
        logger.info(f"已注册心跳任务: {task.name}")
    
    def is_quiet_time(self) -> bool:
        """检查是否在静默时间"""
        now = datetime.now().time()
        
        if self.quiet_start <= self.quiet_end:
            # 同一天内
            return self.quiet_start <= now <= self.quiet_end
        else:
            # 跨午夜
            return now >= self.quiet_start or now <= self.quiet_end
    
    async def start(self):
        """启动心跳"""
        if not self.enabled:
            logger.info("心跳系统已禁用")
            return
        
        if self._running:
            logger.warning("心跳系统已在运行")
            return
        
        self._running = True
        logger.info("心跳系统已启动")
        
        # 注册内置任务
        self._register_builtin_tasks()
        
        # 启动调度循环
        self._task = asyncio.create_task(self._run_loop())
    
    async def stop(self):
        """停止心跳"""
        self._running = False
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        
        logger.info("心跳系统已停止")
    
    async def _run_loop(self):
        """调度循环"""
        while self._running:
            try:
                now = datetime.now()
                
                # 检查每个任务
                for task in self._tasks:
                    # 检查是否在静默时间
                    if task.quiet_hours and self.is_quiet_time():
                        continue
                    
                    # 检查是否到了执行时间
                    if task.last_run is None:
                        should_run = True
                    else:
                        elapsed = (now - task.last_run).total_seconds()
                        should_run = elapsed >= task.interval_seconds
                    
                    if should_run:
                        try:
                            logger.debug(f"执行心跳任务: {task.name}")
                            await task.handler()
                            task.last_run = now
                        except Exception as e:
                            logger.error(f"心跳任务 {task.name} 执行失败: {e}")
                
                # 每分钟检查一次
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"心跳循环异常: {e}")
                await asyncio.sleep(60)
    
    def _register_builtin_tasks(self):
        """注册内置任务"""
        
        # 每日进度检查（每天 9:00）
        self.register_task(HeartbeatTask(
            name="daily_progress_check",
            handler=self._daily_progress_check,
            interval_seconds=86400,  # 24 小时
            quiet_hours=(self.quiet_start, self.quiet_end)
        ))
        
        # 每日汇总（每天 18:00）
        self.register_task(HeartbeatTask(
            name="daily_summary",
            handler=self._daily_summary,
            interval_seconds=86400,
            quiet_hours=(self.quiet_start, self.quiet_end)
        ))
        
        # 超时检查（每小时）
        self.register_task(HeartbeatTask(
            name="overdue_check",
            handler=self._overdue_check,
            interval_seconds=3600  # 1 小时
        ))
    
    async def _daily_progress_check(self):
        """每日进度检查"""
        logger.info("执行每日进度检查")
        # TODO: 实现进度检查逻辑
        # 1. 查询所有进行中的任务
        # 2. 向成员询问进度
        # 3. 汇总报告给队长
        pass
    
    async def _daily_summary(self):
        """每日汇总"""
        logger.info("执行每日汇总")
        # TODO: 实现每日汇总逻辑
        # 1. 统计今日完成的任务
        # 2. 生成日报
        # 3. 发送给队长
        pass
    
    async def _overdue_check(self):
        """超时检查"""
        logger.info("执行超时检查")
        # TODO: 实现超时检查逻辑
        # 1. 查询所有任务
        # 2. 检查是否超过截止时间
        # 3. 发送提醒
        pass
