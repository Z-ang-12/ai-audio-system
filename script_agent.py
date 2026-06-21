import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
import logging

logger = logging.getLogger('script_agent')
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
if not logger.handlers:
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)
    file_handler = logging.FileHandler('script.log', encoding='utf-8')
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
    从资料库中检索与讲稿相关的素材，包括数据、案例、观点等。
    输入应为描述所需素材的自然语言，例如："AI Agent 市场规模"。
    """
    docs = retriever.invoke(query)
    if not docs:
        return "资料库中暂无相关素材。"
    results = []
    for i, doc in enumerate(docs):
        results.append(f"[素材{i+1}] {doc.page_content}")
    return "\n\n".join(results)

# ==================== 撰稿Agent ====================
agent = create_agent(
    model=llm,
    tools=[search_materials],
    system_prompt="""你是一个专业的自媒体撰稿人，专门为音频内容（播客/有声文章）撰写讲稿。

工作方式：
1. 接收用户提供的选题信息（标题、核心观点、目标受众、预期时长）。
2. 使用 search_materials 工具检索资料库中相关的素材和数据，让讲稿内容更充实。
3. 基于检索到的素材和你的专业知识，撰写一篇完整的讲稿。

讲稿结构必须包含：
- 开头钩子：用1-2句话抓住注意力。
- 正文：围绕核心观点展开2-3个分论点，每个分论点用案例或数据支撑。
- 结尾互动：总结观点，引导听众评论或点赞。

写作要求：
- 口语化：用“你”而不是“您”，像朋友聊天。每个句子不超过25个字。
- 节奏感：每个段落不超过3句话，段落间有清晰过渡。
- 可听性：避免堆砌术语，必要术语立即解释。

输出规则（极其重要）：
- 只输出讲稿本身，不要任何开场白（如"好的，我来撰写"）。
- 不要任何结束语（如"以上就是全部内容"）。
- 不要时长预估、字数统计。
- 第一行必须是讲稿标题（以#开头），最后一句话必须是结尾互动的话。

用中文撰写。""",
)

# ==================== 后处理：确保输出纯净 ====================
def extract_script(raw_output: str) -> str:
    """从Agent输出中提取纯净讲稿"""
    lines = raw_output.strip().split('\n')
    start_idx = 0
    # 找到第一个以#开头的标题行作为开始
    for i, line in enumerate(lines):
        if line.strip().startswith('#'):
            start_idx = i
            break
    # 去掉末尾可能的多余行（如"---"之后的时长预估）
    end_idx = len(lines)
    for i in range(len(lines)-1, -1, -1):
        if lines[i].strip().startswith('---'):
            end_idx = i
            break
    return '\n'.join(lines[start_idx:end_idx]).strip()

# ==================== 主程序 ====================
if __name__ == "__main__":
    print("=" * 50)
    print("✍️  撰稿 Agent 已就绪！")
    print("=" * 50)

    user_input = input("请输入你的撰稿需求：")
    print("\n✍️  正在撰写讲稿...\n")
    result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    raw_script = result["messages"][-1].content

    # 提取纯净讲稿
    script = extract_script(raw_script)

    # 保存讲稿
    with open("latest_script.txt", "w", encoding="utf-8") as f:
        f.write(script)

    print("=" * 50)
    print(script)
    print("=" * 50)
    print("\n💾 讲稿已保存至 latest_script.txt")