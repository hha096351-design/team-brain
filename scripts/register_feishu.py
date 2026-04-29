import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings


def main():
    print("=" * 50)
    print("飞书应用配置向导")
    print("=" * 50)

    print("\n请确保你已经：")
    print("1. 在飞书开放平台创建了自建应用")
    print("2. 开启了机器人能力")
    print("3. 获取了以下信息：")

    print("\n当前配置:")
    print(f"  App ID: {settings.feishu.app_id[:10]}..." if settings.feishu.app_id else "  App ID: 未配置")
    print(f"  App Secret: {settings.feishu.app_secret[:10]}..." if settings.feishu.app_secret else "  App Secret: 未配置")
    print(f"  Verification Token: {'已配置' if settings.feishu.verification_token else '未配置'}")
    print(f"  Encrypt Key: {'已配置' if settings.feishu.encrypt_key else '未配置'}")

    print("\n配置步骤:")
    print("1. 打开 .env 文件")
    print("2. 填入你的飞书应用凭证")
    print("3. 设置 CAPTAIN_FEISHU_ID 为队长的飞书 open_id")
    print("4. 运行 python -m app.main 启动服务")
    print("5. 在飞书开放平台设置事件订阅 URL: https://your-domain/feishu/webhook")
    print("6. 订阅事件: im.message.receive_v1")

    print("\n获取 open_id 的方法:")
    print("- 使用飞书 API 调试工具: https://open.feishu.cn/api-explorer")
    print("- 或让成员给机器人发消息，从日志中获取")


if __name__ == "__main__":
    main()
