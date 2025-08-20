import os
import sys
import time


def check_dependencies():
    try:
        import flask
        import openai
        import requests

        print("✅ 依赖检查通过")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False


def check_environment():
    print("🔍 检查环境配置...")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key and api_key != "your-openai-key":
        print("✅ OpenAI API密钥已设置")
        return True
    else:
        print("⚠️  OpenAI API密钥未设置")
        print("MetaMind将在回退模式下运行")
        print("\n要启用完整功能，请设置环境变量：")
        print("Windows: set OPENAI_API_KEY=your_actual_api_key")
        print("Linux/Mac: export OPENAI_API_KEY=your_actual_api_key")
        return False


def run_tests():
    print("\n🧪 运行基础测试...")
    try:
        sys.path.insert(0, "src")
        from services.metamind_service import metamind_service

        health = metamind_service.health_check()
        print(f"✅ MetaMind服务状态: {health}")
        result = metamind_service.process_message("测试消息", [], "test_user", 1)
        print(f"✅ 对话测试: {'成功' if result.get('success') else '失败'}")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def start_application():
    print("\n🚀 启动MetaMind聊天应用...")
    print("应用将在 http://localhost:5000 运行")
    print("按 Ctrl+C 停止应用")
    print("-" * 50)
    try:
        os.chdir("src")
        os.system("python main.py")
    except KeyboardInterrupt:
        print("\n👋 应用已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")


def main():
    print("🤖 MetaMind聊天应用启动器\n")
    if not check_dependencies():
        return False
    env_ok = check_environment()
    if not run_tests():
        print("⚠️  基础测试失败，但应用仍可启动")
    start_application()
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
