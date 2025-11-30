#!/usr/bin/env python3
"""
测试AgentCF代码基本功能的脚本
"""

import sys
import os

# 添加agentcf目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'agentcf'))

try:
    # 测试导入基本模块
    print("测试导入基本模块...")
    from model.agentcf import AgentCF
    from dataset import BPRDataset
    from utils import get_model
    from trainer import LanguageLossTrainer
    print("✓ 基本模块导入成功")

    # 测试配置文件读取
    print("\n测试配置文件读取...")
    from recbole.config import Config
    props = ['agentcf/props/overall.yaml', 'agentcf/props/AgentCF.yaml', 'agentcf/props/CDs-100-user-dense.yaml']
    config = Config(config_file_list=props)
    print(f"✓ 配置文件读取成功，模型: {config['model']}, 数据集: {config['dataset']}")

    # 测试数据集创建
    print("\n测试数据集创建...")
    dataset = BPRDataset(config)
    print(f"✓ 数据集创建成功，用户数: {dataset.num('user_id')}, 项目数: {dataset.num('item_id')}")

    # 测试模型创建
    print("\n测试模型创建...")
    model_class = get_model('AgentCF')
    model = model_class(config, dataset)
    print("✓ 模型创建成功")

    # 测试训练器创建
    print("\n测试训练器创建...")
    trainer = LanguageLossTrainer(config, model, dataset)
    print("✓ 训练器创建成功")

    print("\n🎉 所有基本功能测试通过！")
    print("\n注意：要运行完整训练，需要在 agentcf/props/AgentCF.yaml 中设置有效的 OpenAI API 密钥")

except Exception as e:
    print(f"\n❌ 测试失败: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
