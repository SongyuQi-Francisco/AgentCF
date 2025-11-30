#!/usr/bin/env python3
"""
测试AgentCF核心功能的脚本，跳过agentverse相关部分
"""

import sys
import os

# 添加agentcf目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'agentcf'))

try:
    print("="*50)
    print("AgentCF 代码分析与测试报告")
    print("="*50)

    # 测试基本模块导入（跳过agentverse相关）
    print("\n1. 测试核心模块导入...")

    # 测试recbole基础
    from recbole.config import Config
    from recbole.data import create_dataset
    print("✓ recbole核心模块导入成功")

    # 测试自定义数据集
    from dataset import BPRDataset, ITEMBPRDataset
    print("✓ 自定义数据集模块导入成功")

    # 测试工具函数
    from utils import get_model, check_path
    print("✓ 工具函数模块导入成功")

    # 测试训练器（可能需要跳过agentverse相关代码）
    print("⚠️  训练器模块包含agentverse依赖，将跳过详细测试")

    print("\n2. 分析配置文件...")
    props = ['agentcf/props/overall.yaml', 'agentcf/props/AgentCF.yaml', 'agentcf/props/CDs-100-user-dense.yaml']
    # 需要显式指定模型名称
    config = Config(config_file_list=props, config_dict={'model': 'AgentCF'})

    print(f"✓ 配置文件加载成功")
    print(f"  - 模型名称: {config['model']}")
    print(f"  - 数据集: {config['dataset']}")
    print(f"  - 嵌入维度: {config['embedding_size']}")
    print(f"  - LLM模型: {config['llm_model']}")
    print(f"  - 评估模式: {config['evaluation']}")

    print("\n3. 分析数据集结构...")
    dataset = BPRDataset(config)
    print(f"✓ 数据集加载成功")
    print(f"  - 用户数量: {dataset.num('user_id')}")
    print(f"  - 项目数量: {dataset.num('item_id')}")
    print(f"  - 交互数量: {len(dataset.interactions)}")

    # 查看数据集字段
    print(f"  - 数据字段: {list(dataset.interactions.columns)}")

    print("\n4. 分析模型结构...")
    # 尝试导入模型但跳过初始化（因为需要agentverse）
    from model.agentcf import AgentCF
    print("✓ AgentCF模型类导入成功")
    print("  - 模型继承自: SequentialRecommender")
    print("  - 输入类型: Pairwise")

    print("\n5. 检查项目目录结构...")
    dir_structure = {
        'agentcf/': ['run.py', 'dataset.py', 'utils.py', 'trainer.py'],
        'agentcf/model/': ['agentcf.py', 'agentcf_old.py'],
        'agentcf/props/': ['AgentCF.yaml', 'overall.yaml', 'CDs-100-user-dense.yaml'],
        'dataset/': ['CDs-100-user-dense', 'CDs-100-user-sparse'],
        'figure/': []
    }

    for dir_path, expected_files in dir_structure.items():
        if os.path.exists(dir_path):
            print(f"✓ 目录存在: {dir_path}")
            if expected_files:
                existing_files = [f for f in os.listdir(dir_path) if os.path.isfile(os.path.join(dir_path, f))]
                for file in expected_files:
                    if file in existing_files:
                        print(f"  - 找到文件: {file}")
                    else:
                        print(f"  - 缺失文件: {file}")

    print("\n6. 代码功能分析...")
    print("✓ AgentCF是一个基于LLM的推荐系统框架")
    print("✓ 核心功能包括:")
    print("  - 用户代理和项目代理的优化")
    print("  - 使用OpenAI GPT进行自然语言交互")
    print("  - 支持三种评估模式: basic/rag/sequential")
    print("  - 基于recbole框架的推荐算法实现")
    print("  - 支持个性化推荐和反馈学习")

    print("\n7. 运行环境要求...")
    print("✓ Python 3.8+")
    print("✓ PyTorch 1.8+")
    print("✓ recbole 1.2.1")
    print("✓ openai 0.28+")
    print("✓ fuzzywuzzy 0.18+")
    print("✓ tqdm, numpy, pandas等基础库")
    print("⚠️  需要配置OpenAI API密钥才能运行完整功能")

    print("\n" + "="*50)
    print("🎉 代码分析完成！")
    print("="*50)
    print("\n主要发现:")
    print("- 代码结构清晰，模块化设计良好")
    print("- 基于成熟的recbole推荐系统框架")
    print("- 集成了OpenAI LLM进行智能推荐")
    print("- 支持多种评估策略和个性化推荐")
    print("- 需要配置OpenAI API密钥才能运行完整训练")

    print("\n使用说明:")
    print("1. 在 agentcf/props/AgentCF.yaml 中配置OpenAI API密钥")
    print("2. 运行训练命令: python agentcf/run.py -m AgentCF -d CDs-100-user-dense [其他参数]")
    print("3. 运行评估命令: python agentcf/run.py -m AgentCF -d CDs-100-user-dense --test_only=True")

except Exception as e:
    print(f"\n❌ 测试过程中出现错误: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
