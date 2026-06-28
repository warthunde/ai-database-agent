import os
import logging
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit

load_dotenv()

# ==================== 配置 ====================
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "game_ad_analysis")

# 构造 SQLAlchemy 连接 URI
db_uri = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 初始化 LLM（使用 DeepSeek）
llm = ChatOpenAI(
    model="deepseek-chat",
    openai_api_key=DEEPSEEK_API_KEY,
    openai_api_base="https://api.deepseek.com/v1",
    temperature=0,
    request_timeout=30
)

# 连接数据库
print("正在连接数据库...")
db = SQLDatabase.from_uri(db_uri)
print("✅ 数据库连接成功！包含以下表：")
print(db.get_usable_table_names())

# 创建 SQL Agent
toolkit = SQLDatabaseToolkit(db=db, llm=llm)
agent_executor = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,               # 打印思考过程
    handle_parsing_errors=True,
    agent_type="openai-tools",
    max_iterations=10
)

# 交互式问答
if __name__ == "__main__":
    print("\n🤖 SQL Agent 已启动，输入自然语言问题（输入 quit 退出）\n")
    while True:
        user_input = input("你: ")
        if user_input.lower() in ["quit", "exit"]:
            print("再见！")
            break
        if not user_input.strip():
            continue
        try:
            response = agent_executor.invoke({"input": user_input})
            print(f"\nAgent: {response['output']}\n")
        except Exception as e:
            logging.error(f"调用失败: {e}")
            print("Agent: 查询出错，请检查数据库连接或问题表述。\n")