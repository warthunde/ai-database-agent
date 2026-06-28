import os
import logging
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage

load_dotenv()

# ==================== 配置 ====================
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 初始化 LLM（使用 DeepSeek）
llm = ChatOpenAI(
    model="deepseek-chat",
    openai_api_key=DEEPSEEK_API_KEY,
    openai_api_base="https://api.deepseek.com/v1",
    temperature=0,
    request_timeout=30
)

# ==================== 工具定义 ====================
@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气（示例：北京、上海）"""
    # 实际项目中可替换为真实天气 API，这里先返回模拟数据
    return f"{city}，晴天，24°C，湿度55%，空气质量良好"

@tool
def calculate(expression: str) -> str:
    """计算数学表达式，例如 '12*3+4'"""
    try:
        # 安全限制：只允许数字和基本运算符
        allowed = set("0123456789+-*/(). ")
        if not all(c in allowed for c in expression):
            return "表达式包含不支持的字符"
        result = eval(expression, {"__builtins__": {}}, {})
        return f"计算结果：{result}"
    except Exception as e:
        return f"计算错误：{str(e)}"

tools = [get_weather, calculate]

# ==================== 创建 Agent ====================
system_prompt = """你是一个智能助手，可以查询天气和进行数学计算。请根据用户的问题，调用合适的工具来获取信息。
如果用户问天气，调用 get_weather 工具，传入城市名。
如果用户要求计算数学表达式，调用 calculate 工具，传入表达式字符串。
对于其他问题，直接回答。"""

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)

# ==================== 带重试的执行函数 ====================
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def run_with_retry(user_input: str):
    logger.info(f"处理用户输入: {user_input[:50]}")
    # 新版 API 的输入格式
    result = agent.invoke({"messages": [HumanMessage(content=user_input)]})
    # 输出是最后一条消息的内容
    final_response = result["messages"][-1].content
    return {"output": final_response}

# ==================== 主程序（多轮对话） ====================
def main():
    print("\n🤖 对话式 AI Agent 已启动（输入 quit 退出）\n")
    while True:
        user_input = input("你: ")
        if user_input.lower() in ["quit", "exit"]:
            print("再见！")
            break
        if not user_input.strip():
            continue
        try:
            response = run_with_retry(user_input)
            print(f"Agent: {response['output']}\n")
        except Exception as e:
            logger.error(f"调用失败: {e}")
            print("Agent: 服务暂时不可用，请稍后重试。\n")

if __name__ == "__main__":
    main()