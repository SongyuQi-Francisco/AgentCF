# 豆包API集成指南

本文档介绍如何将AgentCF项目中的OpenAI API替换为豆包API。

## 目录

1. [概述](#概述)
2. [获取豆包API密钥](#获取豆包API密钥)
3. [环境配置](#环境配置)
4. [代码修改说明](#代码修改说明)
5. [测试豆包API集成](#测试豆包API集成)
6. [运行项目](#运行项目)
7. [常见问题](#常见问题)

## 概述

AgentCF项目已经集成了豆包API作为OpenAI API的替代方案。豆包API提供了类似的大语言模型功能，包括聊天和嵌入功能。

## 获取豆包API密钥

1. 访问[火山引擎控制台](https://console.volcengine.com/)
2. 登录或注册账号
3. 进入[方舟平台](https://console.volcengine.com/ark/)
4. 创建应用并获取API Key和API Secret
5. 确保你的账号有足够的API调用配额

## 环境配置

### 1. 安装依赖

确保已经安装了所有必要的依赖：

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制示例环境配置文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的豆包API密钥：

```env
# 豆包API配置
DOUBAO_API_KEY=your_actual_doubao_api_key
DOUBAO_API_SECRET=your_actual_doubao_api_secret
```

### 3. 配置模型参数

在 `agentcf/props/AgentCF.yaml` 文件中，模型已经默认配置为使用豆包：

```yaml
# llm_model: gpt-3.5-turbo
llm_model: doubao-pro-1-5-250929
# embedding_model: text-embedding-ada-002
embedding_model: doubao-embedding
```

你可以根据需要调整其他参数：

- `llm_temperature`: 控制生成文本的随机性 (0-2)
- `max_tokens`: 最大生成token数
- `api_batch`: API调用批量大小

## 代码修改说明

### 1. 豆包API实现

新增了 `agentcf/agentverse/llms/doubao.py` 文件，包含：

- `DoubaoChat`: 豆包聊天模型实现
- `DoubaoEmbedding`: 豆包嵌入模型实现
- `generate_access_token`: 生成访问令牌的工具函数

### 2. 模型注册

在 `agentcf/agentverse/llms/__init__.py` 中添加了豆包模型的导入和注册。

### 3. 配置文件更新

更新了 `agentcf/props/AgentCF.yaml`，默认使用豆包模型。

## 测试豆包API集成

运行测试脚本验证集成是否正常工作：

```bash
python test_doubao_integration.py
```

测试脚本将检查：
- 环境变量配置
- 模块导入
- 访问令牌生成
- 聊天模型功能
- 嵌入模型功能
- 模型注册

## 运行项目

### 训练模型

```bash
cd agentcf/
python run.py -m AgentCF -d CDs-100-user-dense --train_batch_size=20 --eval_batch_size=200 --max_his_len=20 --MAX_ITEM_LIST_LENGTH=20 --epochs=1 --shuffle=False --api_batch=20 --test_only=False
```

### 评估模型

```bash
cd agentcf/
python run.py -m AgentCF -d CDs-100-user-dense --train_batch_size=20 --eval_batch_size=200 --max_his_len=20 --MAX_ITEM_LIST_LENGTH=20 --epochs=1 --shuffle=False --api_batch=20 --test_only=True
```

### 加载预训练模型

```bash
cd agentcf/
python run.py -m AgentCF -d CDs-100-user-dense --train_batch_size=20 --eval_batch_size=200 --max_his_len=20 --MAX_ITEM_LIST_LENGTH=20 --epochs=1 --shuffle=False --api_batch=20 --test_only=True --loaded=True --saved=False --saved_idx=1000
```

## 常见问题

### 1. API调用失败

- 检查API密钥是否正确配置在 `.env` 文件中
- 确保网络连接正常
- 检查API配额是否充足
- 查看错误日志，根据具体错误信息进行调整

### 2. 模型响应不符合预期

- 调整 `llm_temperature` 参数
- 检查提示模板是否适合豆包模型
- 尝试调整 `max_tokens` 参数

### 3. 性能问题

- 调整 `api_batch` 参数优化批量处理
- 确保网络连接稳定
- 考虑使用更强大的服务器配置

### 4. 访问令牌过期

- 豆包API访问令牌会自动刷新，无需手动处理
- 如果遇到令牌相关问题，重启程序即可

## 技术支持

如果遇到问题，可以：

1. 查看项目的错误日志
2. 检查豆包API控制台的调用记录
3. 参考[豆包API官方文档](https://www.volcengine.com/docs/82379)
4. 查看项目的GitHub Issues页面

## 许可证

本项目的豆包API集成部分遵循原项目的许可证条款。
