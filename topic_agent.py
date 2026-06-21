import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
import logging

logger = logging.getLogger('topic_agent')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
if not logger.handlers:
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)
    file_handler = logging.FileHandler('topic.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

from dotenv import load_dotenv
load_dotenv()

from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# ==================== 配置 ====================
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("❌ 未找到 API Key！请检查 .env 文件。")

llm = ChatDeepSeek(model="deepseek-chat", api_key=DEEPSEEK_API_KEY, temperature=0.7)

# ==================== 加载知识库 ====================
embeddings = HuggingFaceEmbeddings(
    model_name="C:\\Users\\asus\\.cache\\huggingface\\hub\\models--sentence-transformers--all-MiniLM-L6-v2\\snapshots\\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
vectorstore = Chroma(persist_directory="./research_db", embedding_function=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# ==================== 知识库检索工具 ====================
@tool
def search_materials(query: str) -> str:
    """
    从资料库中检索与选题相关的素材。
    输入应为描述选题方向的自然语言，例如："AI Agent 行业趋势"、"Python 学习技巧"。
    返回最相关的资料内容。
    """
    docs = retriever.invoke(query)
    if not docs:
        return "资料库中暂无相关素材，请先运行资料收集Agent收集最新资料。"
    results = []
    for i, doc in enumerate(docs):
        results.append(f"[素材{i+1}] {doc.page_content}")
    return "\n\n".join(results)

# ==================== 选题Agent ====================
agent = create_agent(
    model=llm,
    tools=[search_materials],
    system_prompt="""你是一个资深自媒体策划人，专门帮创作者策划爆款选题。

工作方式：
1. 使用 search_materials 工具检索资料库中与用户需求相关的素材。
2. 基于检索到的素材，生成3个具体的选题方案。
3. 每个选题方案必须包含：钩子标题、核心观点、目标受众、预期时长。
4. 标题要吸引眼球，遵循爆款标题公式（数字+结果承诺+情绪钩子）。
5. 如果资料库中没有相关素材，诚实告知用户，并建议先运行资料收集Agent。

用中文回答。""",
)

# ==================== 主程序 ====================
if __name__ == "__main__":
    print("=" * 50)
    print("💡 选题策划 Agent 已就绪！")
    print("=" * 50)

    print("\n示例输入：帮我策划几个关于AI Agent的选题")
    print("示例输入：最近有什么值得做的Python学习选题\n")

    user_input = input("请输入你的选题方向：")

    result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    print(f"\n📋 选题建议：\n{result['messages'][-1].content}")