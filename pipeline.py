import subprocess
import sys
import os

# ==================== 配置 ====================
KEYWORD = input("请输入要收集资料的关键词（如 'AI Agent 2026'）：")

# ==================== 第一步：资料收集 ====================
print("\n" + "=" * 50)
print("📚 第一步：收集最新资料...")
print("=" * 50)
subprocess.run([sys.executable, "research_agent.py"], input=KEYWORD, text=True)

# ==================== 第二步：选题策划 ====================
print("\n" + "=" * 50)
print("💡 第二步：策划选题...")
print("=" * 50)
topic_input = f"帮我策划几个关于{KEYWORD}的选题"
subprocess.run([sys.executable, "topic_agent.py"], input=topic_input, text=True)

# ==================== 第三步：撰稿（可重复） ====================
while True:
    print("\n" + "=" * 50)
    print("✍️  第三步：撰写讲稿...")
    print("=" * 50)
    script_input = input("请粘贴选题信息（或输入'重选'返回第二步，或输入'退出'）：")
    
    if script_input.strip() == "重选":
        subprocess.run([sys.executable, "topic_agent.py"], input=topic_input, text=True)
        continue
    elif script_input.strip() == "退出":
        print("👋 已退出")
        sys.exit(0)
    
    subprocess.run([sys.executable, "script_agent.py"], input=script_input, text=True)
    
    # 确认讲稿
    confirm = input("\n讲稿是否满意？（y=满意，n=重写，r=重选选题）：")
    if confirm.lower() == "y":
        break
    elif confirm.lower() == "r":
        subprocess.run([sys.executable, "topic_agent.py"], input=topic_input, text=True)
    # 其他输入默认重写

# ==================== 第四步：生成配音 ====================
print("\n" + "=" * 50)
print("🎙️  第四步：生成配音...")
print("=" * 50)
subprocess.run([sys.executable, "tts_agent.py"])

print("\n✅ 全流程完成！请在当前目录查看生成的MP3文件。")