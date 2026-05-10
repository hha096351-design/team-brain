"""
快速验证脚本

检查代码是否可以正确导入
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """测试导入"""
    print("=" * 50)
    print("Testing imports...")
    print("=" * 50)
    
    errors = []
    
    # 测试配置模块
    try:
        from agent.config.settings import AgentSettings, get_settings
        print("[OK] agent.config.settings")
    except Exception as e:
        print(f"[FAIL] agent.config.settings: {e}")
        errors.append(e)
    
    # 测试 Agent 运行时
    try:
        from agent.runtime.runner import AgentRunner, Message, Response
        print("[OK] agent.runtime.runner")
    except Exception as e:
        print(f"[FAIL] agent.runtime.runner: {e}")
        errors.append(e)
    
    try:
        from agent.runtime.context import ContextBuilder
        print("[OK] agent.runtime.context")
    except Exception as e:
        print(f"[FAIL] agent.runtime.context: {e}")
        errors.append(e)
    
    try:
        from agent.runtime.tool_executor import ToolExecutor, Tool, ToolResult
        print("[OK] agent.runtime.tool_executor")
    except Exception as e:
        print(f"[FAIL] agent.runtime.tool_executor: {e}")
        errors.append(e)
    
    try:
        from agent.runtime.heartbeat import HeartbeatRunner
        print("[OK] agent.runtime.heartbeat")
    except Exception as e:
        print(f"[FAIL] agent.runtime.heartbeat: {e}")
        errors.append(e)
    
    # 测试工具模块
    try:
        from tools.base import tool
        print("[OK] tools.base")
    except Exception as e:
        print(f"[FAIL] tools.base: {e}")
        errors.append(e)
    
    # 测试网关模块
    try:
        from gateway.router import MessageRouter
        print("[OK] gateway.router")
    except Exception as e:
        print(f"[FAIL] gateway.router: {e}")
        errors.append(e)
    
    try:
        from gateway.channels.base import BaseChannel, IncomingMessage, OutgoingMessage
        print("[OK] gateway.channels.base")
    except Exception as e:
        print(f"[FAIL] gateway.channels.base: {e}")
        errors.append(e)
    
    print("=" * 50)
    
    if errors:
        print(f"[FAIL] Found {len(errors)} import errors")
        return False
    else:
        print("[OK] All modules imported successfully!")
        return True


def test_config():
    """测试配置加载"""
    print("\n" + "=" * 50)
    print("Testing config loading...")
    print("=" * 50)
    
    try:
        from agent.config.settings import load_settings
        
        settings = load_settings()
        
        print(f"[OK] Config loaded")
        print(f"  - Agent name: {settings.name}")
        print(f"  - Workspace: {settings.workspace}")
        print(f"  - LLM provider: {settings.llm.provider}")
        print(f"  - LLM model: {settings.llm.model}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Config loading failed: {e}")
        return False


if __name__ == "__main__":
    import_success = test_imports()
    config_success = test_config()
    
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    if import_success and config_success:
        print("[OK] All tests passed!")
        sys.exit(0)
    else:
        print("[FAIL] Some tests failed. Check errors above.")
        sys.exit(1)
