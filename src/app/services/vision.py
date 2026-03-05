import base64
import json
import os
import logging  # <--- 1. 新增：导入 logging 库
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# 2. 强制指定去 app 目录下找 .env 文件
# __file__ 是当前文件 vision.py
# .parent 是 services 文件夹
# .parent.parent 就是 app 文件夹
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# 3. 现在就能读到了
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")

client = OpenAI(api_key=OPENAI_API_KEY)


async def analyze_body_features(image_bytes: bytes) -> dict:
    """
    用 OpenAI 的视觉模型分析用户的照片。
    增加了【非人类检测】功能。
    """
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    # 🔥 核心修改：升级了 Prompt，让 AI 先做判断
    prompt = """
    You are a professional fashion stylist.
    
    Step 1: Check if there is a real human person clearly visible in the photo.
    - If the image contains ONLY animals, objects, cartoons, text, or landscapes, return JSON:
      {"is_person": false, "error": "No human detected"}
      
    Step 2: If a person is detected, analyze them and return JSON:
    {
        "is_person": true,
        "gender": "male" or "female",
        "body_type": "rectangle" | "triangle" | "inverted_triangle" | "hourglass" | "round",
        "skin_tone": "light-warm" | "light-cool" | "medium-warm" | "deep-neutral",
        "thermo_pref": "cold" | "hot" | "normal"
    }

    Output VALID JSON only. Do not wrap in markdown code blocks.
    """

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": prompt}, # 把 Prompt 放这里或 User 里都可以
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Analyze this image."},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                    }
                ],
            },
        ],
        max_tokens=300,
    )

    content = response.choices[0].message.content

    # 清洗 Markdown 符号（保留你之前的修复）
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "")
    elif content.startswith("```"):
        content = content.replace("```", "")
    content = content.strip()

    try:
        result = json.loads(content)
        
        # 🔥 新增逻辑：如果 AI 说“这不是人”
        if result.get("is_person") is False:
            logger.warning("🚫 Non-human image detected! (e.g. cat, dog, or object)")
            # 返回全空的数据，这样数据库就不会被填入脏数据
            return {
                "gender": None,
                "body_type": None,
                "skin_tone": None,
                "thermo_pref": None,
                "error": "No human detected" # 还可以把错误信息传回去
            }

        # 如果是人，正常返回数据
        return result

    except Exception as e:
        logger.error(f"❌ AI Analysis Failed: {e}")
        logger.error(f"❌ Raw response: {content}")
        return {
            "gender": None,
            "body_type": None,
            "skin_tone": None,
            "thermo_pref": None,
            "raw_response": content,
        }