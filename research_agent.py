import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
import logging

# 日志配置
logger = logging.getLogger('research_agent')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
if not logger.handlers:
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)
    file_handler = logging.FileHandler('research.log', encoding='utf-8')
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

llm = ChatDeepSeek(model="deepseek-chat", api_key=DEEPSEEK_API_KEY, temperature=0)

# ==================== 初始化向量数据库 ====================
embeddings = HuggingFaceEmbeddings(
    model_name="C:\\Users\\asus\\.cache\\huggingface\\hub\\models--sentence-transformers--all-MiniLM-L6-v2\\snapshots\\1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
)
vectorstore = Chroma(persist_directory="./research_db", embedding_function=embeddings)

# ==================== 搜索工具 ====================
@tool
def web_search(query: str) -> str:
    """
    在互联网上搜索指定关键词，返回前5条结果的标题、摘要和链接。
    输入应为搜索关键词，例如："AI Agent 最新动态"。
    """
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=5):
                title = r.get("title", "无标题")
                body = r.get("body", "无摘要")
                href = r.get("href", "无链接")
                results.append(f"标题：{title}\n摘要：{body}\n链接：{href}\n")
            if not results:
                return "未搜索到相关结果。"
            return "\n---\n".join(results)
    except Exception as e:
        logger.error(f"搜索失败：{str(e)}")
        return f"搜索失败：{str(e)}"

# ==================== 资料总结工具 ====================
@tool
def summarize_material(material: str) -> str:
    """
    对给定的搜索材料进行总结提炼，生成一份结构化的资料摘要。
    输入应为待总结的文本内容。
    输出格式：标题、核心观点（100-200字）、素材标签。
    """
    prompt = f"""请对以下搜索材料进行总结提炼，生成一份结构化的资料摘要。

输出格式要求：
1. 为每条内容提取一个清晰标题
2. 用100-200字总结核心观点
3. 给出2-3个素材标签（如"行业趋势"、"商业案例"、"工具推荐"等）

搜索材料如下：
{material}
"""
    result = llm.invoke(prompt)
    return result.content

# ==================== 资料收集 Agent ====================
agent = create_agent(
    model=llm,
    tools=[web_search, summarize_material],
    system_prompt="""你是一个专业的资料收集助手，专门帮创作者从互联网上收集和整理最新资讯。

工作方式：
1. 使用 web_search 工具搜索用户指定的关键词，获取前5条最相关的结果。
2. 将搜索到的所有材料整理成一段完整的文本。
3. 使用 summarize_material 工具对材料进行总结提炼，生成结构化的资料摘要。
4. 将总结好的资料存储到向量数据库中（这部分由程序自动完成，你不需要手动操作）。
5. 最后向用户呈现清晰的资料总结报告。

用中文回答。""",
)

# ==================== 存储函数 ====================
def save_to_knowledge_base(content: str):
    """将资料摘要存入ChromaDB知识库"""
    from langchain_core.documents import Document
    doc = Document(page_content=content, metadata={"source": "research_agent"})
    vectorstore.add_documents([doc])
    logger.info("资料已存入知识库")

# ==================== 主程序 ====================
def run_research(keyword: str):
    """执行一次资料收集任务"""
    logger.info(f"开始收集关键词：{keyword}")

    # 1. 搜索
    logger.info("正在搜索...")
    search_result = web_search.invoke(keyword)
    print(f"🔍 搜索结果：\n{search_result}\n")

    # 2. 总结
    logger.info("正在总结...")
    summary = summarize_material.invoke(search_result)
    print(f"📝 资料总结：\n{summary}\n")

    # 3. 存储
    save_to_knowledge_base(summary)
    print("💾 资料已自动存入知识库\n")

    return summary

if __name__ == "__main__":
    print("=" * 50)
    print("📚 资料收集 Agent 已就绪！")
    print("=" * 50)

    keyword = input("请输入要收集资料的关键词（如 'AI Agent 最新动态'）：")
    run_research(keyword)