# AI Database Agent

基于 LangChain + DeepSeek 的自然语言数据库查询助手，将 AI 接入 MySQL 数据库，支持用日常语言进行数据查询。

## 功能

- **agent.py** — 通用对话 Agent，支持天气查询、数学计算等工具调用
- **sql_agent.py** — SQL Agent，自然语言查询 MySQL 数据库

## 技术栈

- LangChain (Agent / SQL Toolkit)
- DeepSeek Chat API
- MySQL + PyMySQL

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填入真实配置：

```bash
cp .env.example .env
```

编辑 `.env`：

```
DEEPSEEK_API_KEY=sk-your-real-key
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=game_ad_analysis
```

### 3. 运行

```bash
# 通用 Agent
python agent.py

# SQL Agent
python sql_agent.py
```

## 项目结构

```
.
├── agent.py           # 通用对话 Agent
├── sql_agent.py       # SQL 查询 Agent
├── requirements.txt   # Python 依赖
├── .env.example       # 环境变量模板
└── .gitignore
```
