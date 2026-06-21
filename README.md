# AI音频创作系统 — 基于Multi-Agent的自动化内容生产流水线

## 项目简介
一个基于 LangChain + DeepSeek + ChromaDB 构建的Multi-Agent协作系统，实现从“选题策划→资料收集→撰稿→配音”全流程自动化，最终输出可直接发布的MP3音频文件。

## 技术栈
- **大模型**：DeepSeek-chat
- **Agent框架**：LangChain（Multi-Agent协作）
- **向量数据库**：ChromaDB（资料素材库语义检索）
- **语音合成**：Edge-TTS（免费，多音色可选）
- **数据存储**：SQLite + SQLAlchemy ORM
- **网络搜索**：DuckDuckGo Search API（免费）

## 架构设计

系统由4个独立Agent + 1个流水线脚本组成：

| Agent | 职责 | 输入 → 输出 |
|:---|:---|:---|
| **资料收集Agent** | 联网搜索指定关键词，自动总结提炼为结构化素材，存入ChromaDB知识库 | 关键词 → 资料摘要 |
| **选题策划Agent** | 从知识库检索最新素材，生成3个爆款选题方案（含钩子标题、核心观点、目标受众、时长） | 领域/关键词 → 选题方案 |
| **撰稿Agent** | 根据选定选题，从知识库检索相关素材，生成口语化、节奏感强的完整播客讲稿 | 选题方案 → 讲稿 |
| **配音模块** | 将讲稿转为MP3音频文件，支持多音色切换 | 讲稿文本 → MP3音频 |

## 项目亮点
- **全流程自动化**：从关键词到最终音频，一键生成
- **Multi-Agent协作**：4个Agent各司其职，流水线串联
- **知识库驱动**：基于ChromaDB的语义检索，素材可积累、可复用
- **生产级安全**：API Key环境变量管理，敏感信息不入库
- **零成本运行**：DeepSeek提供免费额度，Edge-TTS完全免费

## 使用方法
1. 克隆本仓库
2. 创建虚拟环境并安装依赖：`pip install -r requirements.txt`
3. 创建 `.env` 文件，填入 `DEEPSEEK_API_KEY=你的Key`
4. 运行全流程流水线：`python pipeline.py`
5. 或分步运行各Agent：`research_agent.py` → `topic_agent.py` → `script_agent.py` → `tts_agent.py`

## 项目演进
本项目是AI应用开发能力从“单Agent”到“Multi-Agent协作”的集大成之作，完整演进路径：
- V1 单工具天气Agent（学习API调用）→ V2 多工具生活助手 → V3 RAG增强型助手 → V4 Agentic RAG智能路由 → V5 Multi-Agent协作系统 → V6 FastAPI服务化 + Docker部署 → V7 AI音频创作全流程系统

## 作者
GitHub: [Z-ang-12]