# app/routers/api_command.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ValidationError
from typing import Any, Dict, List, Optional, Tuple
import os, json, re
import requests

# --- 可选依赖：如果你们已有 get_db / search_items，就会优先使用 ---
try:
    from app.db import get_db  # 若不存在，可在下方 fallback 使用 HTTP 调 /api/items/search
except Exception:
    get_db = lambda: None  # type: ignore

try:
    # A 组实现的数据库检索函数（若不可用，自动降级为 HTTP 检索）
    from app.repositories.item_repository import search_items as repo_search_items  # noqa: F401
    HAVE_REPO_SEARCH = True
except Exception:
    HAVE_REPO_SEARCH = False

router = APIRouter(prefix="/api", tags=["command"])

# ---------------------------
#  常量 / 工具
# ---------------------------
OPENAI_TIMEOUT = 30
HTTP_TIMEOUT = 8
MAX_EVENTS = 30

COLOR_SYNONYMS = {
    "off white": "ivory",
    "off-white": "ivory",
    "cream": "ivory",
    "navy blue": "navy",
    "blue jeans": "denim",
    "jeans": "denim",
}

def with_trace_headers(trace_id: Optional[str]) -> Dict[str, str]:
    return {"X-Trace-Id": (trace_id or "")}

def add_event(events: List[Dict[str, Any]], who: str, note: str):
    events.append({"emitted_by": who, "note": note})
    if len(events) > MAX_EVENTS:
        del events[0:len(events)-MAX_EVENTS]

def normalize_text(s: str) -> str:
    t = (s or "").strip().lower()
    for k, v in COLOR_SYNONYMS.items():
        t = t.replace(k, v)
    return t

# ---------------------------
#  请求/响应数据模型（请求是“信封”）
# ---------------------------
class OutfitRequestEnvelope(BaseModel):
    trace_id: Optional[str] = None
    action: str
    tags: List[str] = []
    payload: Dict[str, Any] = {}

# ---------------------------
#  工具函数：解析 tags
# ---------------------------
def parse_tags(tags: List[str]) -> Dict[str, Optional[str]]:
    """
    解析常用 tag：occasion:bla, bias:cold/hot/normal, variant:*, retry:*
    """
    res: Dict[str, Optional[str]] = {"occasion": None, "bias": None, "variant": None, "retry": None}
    for t in tags or []:
        if t.startswith("occasion:"):
            res["occasion"] = t.split("occasion:", 1)[1].strip()
        elif t.startswith("bias:"):
            res["bias"] = t.split("bias:", 1)[1].strip()
        elif t.startswith("variant:"):
            res["variant"] = t.split("variant:", 1)[1].strip()
        elif t.startswith("retry:"):
            res["retry"] = t.split("retry:", 1)[1].strip()
    return res

# ---------------------------
#  手动天气输入兜底
# ---------------------------
def parse_manual_weather(req: OutfitRequestEnvelope) -> Dict[str, Any]:
    """
    需要 payload.weather.temp（℃），可选 payload.weather.desc（文本）
    返回：{"temp_c": float, "desc": Optional[str]} 或 {"_error": "..."}
    """
    payload = req.payload or {}
    pw = payload.get("weather")
    if not isinstance(pw, dict):
        return {"_error": "天气服务不可用，请在表单中手动输入当前温度（℃）与天气描述。"}

    if "temp" not in pw:
        return {"_error": "缺失手动温度（℃），请在表单中填写 weather.temp。"}

    try:
        temp_c = float(pw["temp"])
    except Exception:
        return {"_error": "手动温度（℃）必须是数字。"}

    if not (-60.0 <= temp_c <= 60.0):
        return {"_error": "手动温度不在合理范围（-60~60℃）。"}

    desc = pw.get("desc")
    if desc is not None and not isinstance(desc, str):
        desc = str(desc)
    return {"temp_c": temp_c, "desc": desc}

# ---------------------------
#  Profile 双路径获取（user_id 优先，失败回退 profile_public）
# ---------------------------
def fetch_profile(envelope: OutfitRequestEnvelope) -> Dict[str, Any]:
    payload = envelope.payload or {}
    user_id = payload.get("user_id") or payload.get("uid") or None
    for t in envelope.tags:
        if t.startswith("user:"):
            user_id = t.split("user:", 1)[1].strip() or user_id

    # 1) user_id → 调 Profile 服务
    if user_id:
        profile_base = (os.getenv("PROFILE_SERVICE_BASE") or "http://localhost:8000").rstrip("/")
        url = f"{profile_base}/api/profile/{user_id}"
        try:
            r = requests.get(url, timeout=HTTP_TIMEOUT, headers=with_trace_headers(envelope.trace_id))
            if r.status_code == 200:
                return r.json() or {}
        except Exception:
            pass  # 失败则回退

    # 2) 兜底：payload.profile_public
    prof = payload.get("profile_public") or {}
    bias = prof.get("bias")
    thermo_pref = prof.get("thermo_pref")
    if not thermo_pref:
        if bias in {"cold", "hot", "normal"}:
            thermo_pref = bias
        elif bias == "heat":
            thermo_pref = "hot"
        else:
            thermo_pref = "normal"
    return {
        "style_tags": prof.get("style_tags", []),
        "thermo_pref": thermo_pref,
        "body_type": prof.get("body_type"),
        "skin_tone": prof.get("skin_tone"),
        "gender": prof.get("gender"),
    }

# ---------------------------
#  天气（OpenWeather）+ 体感修正
# ---------------------------
def fetch_weather(city: Optional[str], trace_id: Optional[str] = None) -> Dict[str, Any]:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not city or not api_key:
        return {"ok": False, "temp_c": None, "desc": None, "raw": None}

    try:
        url = (f"https://api.openweathermap.org/data/2.5/weather"
               f"?q={city}&units=metric&appid={api_key}")
        resp = requests.get(url, timeout=HTTP_TIMEOUT, headers=with_trace_headers(trace_id))
        data = resp.json()
        if resp.status_code == 200 and "main" in data:
            temp = data["main"]["temp"]
            desc = (data.get("weather") or [{}])[0].get("description", "") or ""
            return {"ok": True, "temp_c": float(temp), "desc": desc, "raw": data}
    except Exception:
        pass
    return {"ok": False, "temp_c": None, "desc": None, "raw": None}

def effective_temp(temp_c: float, thermo_pref: str) -> int:
    # 注意：你选择了“怕冷感觉更冷”→ 降温5℃；“怕热感觉更热”→ 升温3℃。与团队统一即可
    if thermo_pref == "cold":
        t = temp_c - 5
    elif thermo_pref in ("hot", "heat"):
        t = temp_c + 3
    else:
        t = temp_c
    return int(round(t))

# ---------------------------
#  LLM 输出 Schema（Pydantic 校验）
# ---------------------------
class OutfitLLM(BaseModel):
    TOP: str
    BOTTOM: str
    OUTERWEAR: Optional[str] = None
    SHOES: str
    ACCESSORY: Optional[List[str]] = Field(default=None)
    reason: str
    temp_range: Optional[str] = None  # 允许缺省，后面兜底

def coerce_temp_range(tr: Optional[str], teff: int) -> str:
    if tr:
        tr = str(tr).replace("°C", "").replace("℃", "").strip()
        m = re.match(r"^\s*(\d{1,2})\s*-\s*(\d{1,2})\s*$", tr)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            return f"{lo}-{hi}"
    return f"{max(0, teff-5)}-{teff+5}"

# ---------------------------
#  LLM（OpenAI）生成固定 JSON（含重试/兜底）
# ---------------------------
def llm_generate_outfit(occasion: str,
                        style_tags: List[str],
                        gender: str,
                        teff_c: int,
                        weather_desc: Optional[str],
                        body_type: Optional[str],
                        skin_tone: Optional[str],
                        variant_hint: Optional[str] = None,
                        retry_hint: Optional[str] = None) -> Dict[str, Any]:

    style_text = ", ".join(style_tags) if style_tags else "casual"
    bt = body_type or "N/A"
    st = skin_tone or "N/A"
    gtext = "female" if (gender or "").upper().startswith("F") else "male"

    rules = [
        "You are a professional fashion stylist.",
        "Return ONE outfit as **pure JSON** with keys exactly:",
        "TOP (string), BOTTOM (string), OUTERWEAR (string|null), SHOES (string), ACCESSORY (array of strings), reason (string), temp_range (string like '5-12°C').",
        "Rules:",
        "- Use <= 3 main colors; concise item names; OUTERWEAR can be null when not needed.",
        "- If effective_temp < 10°C, include a warm outerwear.",
        f"- occasion: {occasion or 'everyday'}",
        f"- effective_temperature: {teff_c}°C; weather: {weather_desc or 'N/A'}",
        f"- style: {style_text}; gender: {gtext}",
        f"- body_type: {bt}; skin_tone: {st}",
    ]
    if variant_hint:
        rules.append(f"- Generate a variation: {variant_hint}")
    if retry_hint:
        rules.append(f"- Change palette/details: {retry_hint}")
    rules.append("Output **valid JSON only**, no extra text.")
    prompt = "\n".join(rules)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"_error": "模型不可用，请重试（缺少 OPENAI_API_KEY）。"}

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
    except Exception:
        return {"_error": "模型初始化失败，请重试。"}

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def _try_call(force_json: bool) -> Optional[str]:
        try:
            if force_json:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You must respond with a single valid JSON object only."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.6,
                    response_format={"type": "json_object"},
                )
            else:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.6,
                )
            return (resp.choices[0].message.content or "").strip()
        except Exception:
            return None

    content = _try_call(force_json=False)

    def _parse_json(text: str) -> Optional[Dict[str, Any]]:
        if not text:
            return None
        try:
            return json.loads(text)
        except Exception:
            m = re.search(r"\{[\s\S]*\}", text)
            if m:
                try:
                    return json.loads(m.group(0))
                except Exception:
                    return None
        return None

    obj = _parse_json(content) if content else None
    if obj is None:
        content2 = _try_call(force_json=True)
        obj = _parse_json(content2) if content2 else None
        if obj is None:
            return {"_error": "模型输出异常，请重试。"}

    return obj

# ---------------------------
# 商品匹配：优先用 A 组 Python 函数，失败则 HTTP 调 /api/items/search
# ---------------------------
def http_search_items(q: str,
                      category: Optional[str],
                      page: int = 1,
                      page_size: int = 5) -> List[Dict[str, Any]]:
    base = (os.getenv("BACKEND_BASE") or "http://localhost:8000").rstrip("/")
    url = f"{base}/api/items/search"
    try:
        resp = requests.get(
            url,
            params={"q": q, "category": category, "page": page, "page_size": page_size},
            timeout=HTTP_TIMEOUT,
            headers=with_trace_headers(None)
        )
        if resp.status_code == 200:
            data = resp.json() or {}
            return data.get("items") or []
    except Exception:
        pass
    return []

def match_products(db, slots: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    matches: List[Dict[str, Any]] = []
    for slot in (slots or []):
        cat = (slot.get("category") or "").strip()
        desc = (slot.get("desc") or "").strip()
        if not cat or not desc:
            continue
        db_cat = "OUTER" if cat == "OUTERWEAR" else cat

        items: List[Dict[str, Any]] = []

        if HAVE_REPO_SEARCH and db is not None:
            try:
                result = repo_search_items(
                    db,
                    q=desc,
                    category=db_cat,
                    color=None,
                    page=1,
                    page_size=5
                )
                items = (result or {}).get("items") or []
            except Exception:
                items = []

        if not items:
            items = http_search_items(q=desc, category=db_cat, page=1, page_size=5)

        if items:
            item = items[0]
            # 统一购买链接键名
            if "buy_link" in item and "buy_url" not in item:
                item["buy_url"] = item.pop("buy_link")
            matches.append({
                "category": cat,
                "conceptual": False,
                "score": 1.0,
                "product": item
            })
        # 未匹配 → 不加入，前端以“概念单品”处理
    return matches

# ---------------------------
#  审美简单评分
# ---------------------------
def aesthetic_score(slots: List[Dict[str, str]], teff_c: int) -> Dict[str, Any]:
    score = 8.5
    critique: List[str] = []

    colors = {"black","white","red","green","blue","yellow","brown","beige","khaki","gray","ivory","tan","navy"}
    used = set()
    for s in slots:
        d = (s.get("desc") or "").lower()
        for c in colors:
            if c in d:
                used.add(c)
    if len(used) > 3:
        score -= 1.0
        critique.append("Color palette slightly busy")

    has_outer = any(s["category"] == "OUTERWEAR" and s.get("desc") for s in slots)
    if teff_c < 10 and not has_outer:
        score -= 0.8
        critique.append("No warm outerwear for low temp")

    score = max(1.0, min(10.0, round(score, 1)))
    return {"score": score, "critique": "; ".join(critique) or "Looks great!"}

# ---------------------------
#  图片生成（可选）
# ---------------------------
ALLOWED_IMAGE_PROVIDERS = {"openai", "gemini", "doubao"}

def build_image_prompt(outfit: Dict[str, Any], gender: str, style_tags: List[str], occasion: Optional[str]) -> str:
    parts = []
    for s in outfit.get("slots", []):
        parts.append(f"{s['category']}: {s['desc']}")
    style = ", ".join(style_tags) if style_tags else "casual"
    occ = occasion or "everyday"
    return (
        "Render a realistic fashion lookbook photo for the following outfit. "
        "One model, full-body, clean background. "
        f"Gender: {('female' if (gender or '').upper().startswith('F') else 'male')}. "
        f"Occasion: {occ}. Style: {style}. "
        + " | ".join(parts)
    )

def generate_outfit_image_openai(prompt: str) -> Dict[str, Any]:
    """
    生成服装图片 - OpenAI API
    返回：{"url": "..."} 或 {"b64": "..."} 或 {"_error": "..."}
    """
    try:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")
        resp = client.images.generate(
            model=model,
            prompt=prompt,
            size="1024x1024"
        )
        # 添加数据验证
        if not resp or not getattr(resp, "data", None):
            return {"_error": "No response data"}
        if not isinstance(resp.data, list) or len(resp.data) == 0:
            return {"_error": "Response data is empty"}

        data = resp.data[0]
        if getattr(data, "url", None):
            return {"url": data.url}
        if getattr(data, "b64_json", None):
            return {"b64": data.b64_json}
        return {"_error": "No image data returned"}
    except Exception as e:
        return {"_error": f"OpenAI image error: {e}"}

def generate_outfit_image_gemini(prompt: str) -> Dict[str, Any]:
    """使用 Vertex AI Imagen 3 生成图片（不是 Gemini！）"""
    try:
        from vertexai.preview.vision_models import ImageGenerationModel
        import vertexai
        import base64
        import io

        # 从环境变量读取配置
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

        if not project_id:
            return {"_error": "Missing GOOGLE_CLOUD_PROJECT in .env"}

        # 初始化 Vertex AI
        vertexai.init(project=project_id, location=location)

        # 加载 Imagen 3 模型（生成图片）
        model = ImageGenerationModel.from_pretrained("imagen-3.0-generate-001")

        # 生成图片
        response = model.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="1:1",           # 可选: "16:9", "9:16", "4:3", "3:4"
            safety_filter_level="block_some",
            person_generation="allow_adult",
            language="auto",
        )

        # 检查是否成功生成
        if not response or not response.images:
            return {"_error": "Imagen 3 returned no images"}

        # 获取第一张图片
        image = response.images[0]

        # 转换为 base64（方法 1：直接从 bytes）
        if hasattr(image, '_image_bytes') and image._image_bytes:
            b64_string = base64.b64encode(image._image_bytes).decode('utf-8')
            return {"b64": b64_string}

        # 转换为 base64（方法 2：从 PIL Image）
        if hasattr(image, '_pil_image') and image._pil_image:
            img_byte_arr = io.BytesIO()
            image._pil_image.save(img_byte_arr, format='PNG')
            img_bytes = img_byte_arr.getvalue()
            b64_string = base64.b64encode(img_bytes).decode('utf-8')
            return {"b64": b64_string}

        return {"_error": "Could not extract image data from response"}

    except ImportError as e:
        return {"_error": f"Vertex AI SDK not installed. Run: pip install google-cloud-aiplatform. Details: {e}"}
    except Exception as e:
        error_msg = str(e)
        if "permission" in error_msg.lower():
            return {"_error": "Permission denied. Check your service account has 'Vertex AI User' role."}
        elif "quota" in error_msg.lower():
            return {"_error": "API quota exceeded. Check your GCP billing and quotas."}
        elif "not found" in error_msg.lower():
            return {"_error": "Imagen API not enabled. Enable it in GCP Console."}
        else:
            return {"_error": f"Imagen 3 generation failed: {error_msg}"}

def generate_outfit_image_doubao(prompt: str) -> Dict[str, Any]:
    """
    通过火山方舟（豆包）文生图接口生成图片。
    需要环境变量：
      DOUBAO_API_KEY
      DOUBAO_IMAGE_ENDPOINT  (如: https://ark.cn-beijing.volces.com/api/v3/images/generations)
      DOUBAO_IMAGE_MODEL     (参考官方文档的模型名)
    """
    import os, requests

    api_key   = os.getenv("DOUBAO_API_KEY")
    endpoint  = os.getenv("DOUBAO_IMAGE_ENDPOINT")
    model     = os.getenv("DOUBAO_IMAGE_MODEL")
    if not api_key:
        return {"_error": "Missing DOUBAO_API_KEY"}
    if not endpoint:
        return {"_error": "Missing DOUBAO_IMAGE_ENDPOINT (check official docs for your region)"}
    if not model:
        return {"_error": "Missing DOUBAO_IMAGE_MODEL"}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "prompt": prompt,
        "size": "1024x1024",      # 按需：512x512/1024x1024/… 以文档为准
        "n": 1,
        "response_format": "b64_json"   # 要 URL 就改成 "url"
    }

    try:
        r = requests.post(endpoint, json=payload, headers=headers, timeout=60)
        if r.status_code != 200:
            return {"_error": f"Doubao HTTP {r.status_code}: {r.text}"}
        try:
            data = r.json()
        except Exception as je:
            return {"_error": f"Doubao JSON parse error: {je} | body={r.text[:200]}"}
        item = (data.get("data") or [{}])[0]
        if "b64_json" in item:
            return {"b64": item["b64_json"]}
        if "url" in item:
            return {"url": item["url"]}
        return {"_error": "No image field (b64_json/url) in response"}
    except Exception as e:
        return {"_error": f"Doubao image error: {e}"}

def maybe_generate_image(outfit: Dict[str, Any],
                         gender: str,
                         style_tags: List[str],
                         occasion: Optional[str],
                         image_cfg: Dict[str, Any],
                         events: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    根据 image_cfg 渲染图片；成功返回 {"provider": "...", "url": "..."} 或 {"provider": "...", "b64": "..."}
    """
    if not image_cfg or not image_cfg.get("render"):
        return None
    provider = (image_cfg.get("provider") or "").lower()
    if provider not in ALLOWED_IMAGE_PROVIDERS:
        provider = "openai"  # 默认
    # 组装图片 prompt
    prompt = build_image_prompt(outfit, gender, style_tags, occasion)
    # 可选：根据 image_cfg["style"] 在 prompt 后补充 "flat-lay" / "model" / "catalog look" 等
    style = image_cfg.get("style")
    if style:
        prompt += f" Image style: {style}."
    # 分发调用
    if provider == "openai":
        img = generate_outfit_image_openai(prompt)
    elif provider == "gemini":
        img = generate_outfit_image_gemini(prompt)
    else:
        img = generate_outfit_image_doubao(prompt)
    if img.get("_error"):
        add_event(events, "IMAGE.ERROR", img["_error"])
        return None
    add_event(events, "IMAGE.GENERATE", f"{provider} image ok")
    img["provider"] = provider
    return img

# ---------------------------
#  主路由
# ---------------------------
@router.post("/command")
def handle_command(req: OutfitRequestEnvelope, db = Depends(get_db)):
    if req.action != "OUTFIT.GENERATE":
        raise HTTPException(status_code=400, detail="Unsupported action")

    events: List[Dict[str, Any]] = []

    # 解析 tags
    tag_info = parse_tags(req.tags)
    occasion = tag_info["occasion"] or (req.payload.get("occasion") if req.payload else None)
    variant_hint = tag_info.get("variant")
    retry_hint = tag_info.get("retry")

    # 获取 Profile
    prof = fetch_profile(req)
    style_tags = prof.get("style_tags", [])
    thermo_pref = prof.get("thermo_pref") or "normal"
    body_type = prof.get("body_type")
    skin_tone = prof.get("skin_tone")
    gender = prof.get("gender") or (req.payload.get("gender") if req.payload else None)

    # ===== 强制 gender 必填 =====
    if not gender:
        add_event(events, "INPUT.ERROR", "缺少性别（gender）")
        return {
            "status": "ERROR",
            "code": "MISSING_GENDER",
            "message": "缺少必填字段：gender",
            "events": events
        }

    # 天气 & 城市
    city = req.payload.get("city") if req.payload else None
    w = fetch_weather(city, trace_id=req.trace_id)
    if w["ok"]:
        note = f"{int(round(w['temp_c']))}℃" + (f", {w['desc']}" if w["desc"] else "")
        add_event(events, "WEATHER.FETCH", note)
        temp_c = float(w["temp_c"])
        desc = w["desc"]
    else:
        # API失败 → 一定要用户手动输入天气，并且城市也必须有
        if not city:
            add_event(events, "WEATHER.INPUT_REQUIRED", "缺少城市 city")
            return {
                "status": "ERROR",
                "code": "WEATHER_CITY_REQUIRED",
                "message": "天气服务不可用，请先填写城市 city。",
                "events": events
            }
        mw = parse_manual_weather(req)
        if "_error" in mw:
            add_event(events, "WEATHER.INPUT_REQUIRED", mw["_error"])
            return {
                "status": "ERROR",
                "code": "WEATHER_MANUAL_REQUIRED",
                "message": mw["_error"],
                "events": events
            }
        temp_c = float(mw["temp_c"])
        desc = mw.get("desc")
        add_event(events, "WEATHER.MANUAL", f"{int(round(temp_c))}℃" + (f", {desc}" if desc else ""))

    teff = effective_temp(temp_c, thermo_pref)

    # 生成搭配（LLM）
    outfit_json = llm_generate_outfit(
        occasion=occasion or "everyday",
        style_tags=style_tags,
        gender=gender,
        teff_c=teff,
        weather_desc=desc,
        body_type=body_type,
        skin_tone=skin_tone,
        variant_hint=variant_hint,
        retry_hint=retry_hint
    )

    # LLM 报错
    if isinstance(outfit_json, dict) and outfit_json.get("_error"):
        add_event(events, "OUTFIT.ERROR", outfit_json["_error"])
        return {
            "status": "ERROR",
            "code": "LLM_ERROR",
            "message": outfit_json["_error"],
            "events": events
        }

    # —— 使用 Pydantic 校验与规范化 —— #
    try:
        parsed = OutfitLLM.model_validate(outfit_json)
    except ValidationError as ve:
        add_event(events, "OUTFIT.SCHEMA", f"invalid: {ve.errors()[:1]}")
        return {
            "status": "ERROR",
            "code": "LLM_SCHEMA_INVALID",
            "message": "模型返回不符合约定的 JSON。",
            "events": events
        }

    # 若模型给了 ACCESSORIES 别名但没有 ACCESSORY，做合并
    if "ACCESSORIES" in outfit_json and not parsed.ACCESSORY:
        acc = outfit_json.get("ACCESSORIES") or []
        parsed.ACCESSORY = [str(x) for x in acc if x]

    # 温度范围兜底
    temp_range_c = coerce_temp_range(parsed.temp_range, teff)

    # 解析为 slots（做轻度归一）
    slots: List[Dict[str, str]] = []
    def push_slot(cat: str, val: Any):
        if not val:
            return
        if isinstance(val, list):
            for v in val:
                if v:
                    slots.append({"category": cat, "desc": normalize_text(str(v))})
        else:
            slots.append({"category": cat, "desc": normalize_text(str(val))})

    push_slot("TOP", parsed.TOP)
    push_slot("BOTTOM", parsed.BOTTOM)
    push_slot("OUTERWEAR", parsed.OUTERWEAR)
    push_slot("SHOES", parsed.SHOES)
    push_slot("ACCESSORY", parsed.ACCESSORY)

    outfit = {"slots": slots, "reason": parsed.reason, "temp_range_c": temp_range_c}
    add_event(events, "OUTFIT.GENERATE", "OutfitV1 parsed")

    # 匹配商品
    matches = match_products(db, slots)
    add_event(events, "PRODUCT.MATCH", f"matched {len(matches)} slots")

    # 审美评分
    aesth = aesthetic_score(slots, teff)
    add_event(events, "AESTHETIC.SCORE", f"score {aesth['score']}/10")

    # ===== 可选：图片生成 =====
    image_cfg = (req.payload.get("image") if req.payload else None) or {}
    image_obj = maybe_generate_image(
        outfit=outfit, gender=gender, style_tags=style_tags, occasion=occasion,
        image_cfg=image_cfg, events=events
    )

    data = {"outfit": outfit, "matches": matches, "aesthetic": aesth}
    if image_obj:
        data["image"] = image_obj

    return {"status": "OK", "data": data, "events": events}
