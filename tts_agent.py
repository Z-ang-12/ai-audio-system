import asyncio
import edge_tts
import os
from datetime import datetime

# ==================== 配置 ====================
INPUT_FILE = "latest_script.txt"
OUTPUT_FILE = f"audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
VOICE = "zh-CN-XiaoxiaoNeural"  # 自然女声
RATE = "+5%"
VOLUME = "+0%"

async def generate_audio(text: str, output_path: str):
    """生成语音"""
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE, volume=VOLUME)
    await communicate.save(output_path)
    print(f"✅ 音频已生成：{output_path}")

if __name__ == "__main__":
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 找不到讲稿文件：{INPUT_FILE}")
        exit(1)

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        script = f.read()

    # 去除"---"之后的时长预估
    lines = script.strip().split('\n')
    cleaned = []
    for line in lines:
        if line.strip().startswith('---'):
            break
        cleaned.append(line)
    script = '\n'.join(cleaned).strip()

    # 移除 Markdown 标记
    script = script.replace('#', '').replace('**', '').replace('*', '')

    if not script:
        print("❌ 讲稿内容为空")
        exit(1)

    print(f"📖 已加载讲稿，共 {len(script)} 字")
    print(f"🎙️  正在生成配音...")

    asyncio.run(generate_audio(script, OUTPUT_FILE))