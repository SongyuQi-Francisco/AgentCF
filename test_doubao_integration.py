#!/usr/bin/env python3
"""
测试豆包API集成的脚本
验证豆包API是否能够正常工作
"""

import sys
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加agentcf目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'agentcf'))

try:
    print("="*50)
    print("豆包API集成测试")
    print("="*50)

    # 检查环境变量
    print("\n1. 检查环境变量...")
    doubao_api_key = os.environ.get("DOUBAO_API_KEY")
    doubao_api_secret = os.environ.get("DOUBAO_API_SECRET")

    if not doubao_api_key or not doubao_api_secret:
        print("❌ 豆包API密钥未配置")
        print("请在.env文件中设置DOUBAO_API_KEY和DOUBAO_API_SECRET")
        print("参考.env.example文件")
        sys.exit(1)
    else:
        print(f"✓ DOUBAO_API_KEY: {'已配置' if doubao_api_key else '未配置'}")
        print(f"✓ DOUBAO_API_SECRET: {'已配置' if doubao_api_secret else '未配置'}")

    # 测试豆包API模块导入
    print("\n2. 测试豆包API模块导入...")
    try:
        from agentverse.llms import llm_registry
        from agentverse.llms.doubao import DoubaoChat, DoubaoEmbedding, generate_access_token
        print("✓ 豆包API模块导入成功")
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        sys.exit(1)

    # 测试访问令牌生成
    print("\n3. 测试访问令牌生成...")
    try:
        access_token = generate_access_token(doubao_api_key, doubao_api_secret)
        print(f"✓ 访问令牌生成成功: {access_token[:20]}...")
    except Exception as e:
        print(f"❌ 访问令牌生成失败: {e}")
        sys.exit(1)

    # 测试豆包聊天模型
    print("\n4. 测试豆包聊天模型...")
    try:
        chat_args = {
            "model": "doubao-pro-1-5-250929",
            "temperature": 0.7,
            "max_tokens": 100,
            "api_key_list": [(doubao_api_key, doubao_api_secret)]
        }

        chat_model = DoubaoChat(**chat_args)
        response = chat_model.generate_response(["你好，我是测试用户"])

        print(f"✓ 聊天模型调用成功")
        print(f"  生成内容: {response.content[:100]}...")
        print(f"  令牌使用: 输入{response.send_tokens}, 输出{response.recv_tokens}, 总计{response.total_tokens}")

    except Exception as e:
        print(f"❌ 聊天模型调用失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # 测试豆包嵌入模型
    print("\n5. 测试豆包嵌入模型...")
    try:
        embedding_args = {
            "api_key_list": [(doubao_api_key, doubao_api_secret)]
        }

        embedding_model = DoubaoEmbedding(**embedding_args)
        response = embedding_model.generate_response("测试嵌入向量生成")

        print(f"✓ 嵌入模型调用成功")
        print(f"  嵌入向量维度: {len(response.content)}")
        print(f"  向量示例: {response.content[:5]}...")

    except Exception as e:
        print(f"❌ 嵌入模型调用失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # 测试模型注册
    print("\n6. 测试模型注册...")
    try:
        chat_models = llm_registry.get_registered_names()
        print(f"✓ 已注册的LLM模型: {chat_models}")

        if "doubao-pro-1-5-250929" in chat_models:
            print("✓ 豆包聊天模型已正确注册")
        else:
            print("⚠️  豆包聊天模型未注册")

        if "doubao-embedding" in chat_models:
            print("✓ 豆包嵌入模型已正确注册")
        else:
            print("⚠️  豆包嵌入模型未注册")

    except Exception as e:
        print(f"❌ 模型注册检查失败: {e}")
        sys.exit(1)

    print("\n" + "="*50)
    print("🎉 豆包API集成测试通过！")
    print("="*50)

    print("\n使用说明:")
    print("1. 确保已在.env文件中配置了正确的豆包API密钥")
    print("2. 配置文件已更新为使用豆包模型")
    print("3. 可以使用以下命令运行训练:")
    print("   cd agentcf/")
    print("   python run.py -m AgentCF -d CDs-100-user-dense [其他参数]")
    print("\n注意事项:")
    print("- 豆包API的使用需要网络连接")
    print("- 请确保API密钥有足够的配额")
    print("- 可以在agentcf/props/AgentCF.yaml中调整模型参数")

except Exception as e:
    print(f"\n❌ 测试过程中出现意外错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
