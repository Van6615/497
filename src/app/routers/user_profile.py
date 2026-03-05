# src/app/routers/user_profile.py

from pathlib import Path
from typing import Annotated, List, Optional

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlmodel import Session, select

# 引入数据库依赖
from app.db import get_db

# 引入模型和Schema
from app.model_user import UserProfile
from app.schema_user import (
    UserProfileCreate,
    UserProfileRead,
    UserProfileUpdate,
    UserLogin,
)

# 引入 AI 服务
from app.services.vision import analyze_body_features

# 依赖注入
SessionDep = Annotated[Session, Depends(get_db)]

# 路径设置
APP_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = APP_DIR.parent.parent 
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/api/user_profile", tags=["user_profile"])
compat_router = APIRouter(prefix="/api/profile", tags=["profile"])

# --- 工具函数 ---
def _save_photo(user_id: str, photo: UploadFile) -> str:
    if photo.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPEG and PNG images are allowed.",
        )
    
    photo.file.seek(0, 2)
    size = photo.file.tell()
    if size > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is too large. Max size is 5MB.",
        )
    photo.file.seek(0)

    suffix = ".jpg" if "jpeg" in photo.content_type or "jpg" in photo.content_type else ".png"
    filename = f"{user_id}{suffix}"
    save_path = UPLOAD_DIR / filename

    with save_path.open("wb") as f:
        f.write(photo.file.read())

    return f"uploads/{filename}"

def _delete_photo_if_exists(photo_path: Optional[str]) -> None:
    if not photo_path:
        return
    abs_path = BASE_DIR / photo_path
    if abs_path.exists():
        abs_path.unlink()

# --- 注册接口 ---
@router.post("/", response_model=UserProfile)
async def create_user_profile(
    session: SessionDep,
    username: str = Form(...),
    password: str = Form(...),
    name: str = Form(...),
    height: float = Form(...),
    weight: float = Form(...),
    style_preferences: str = Form(...),
    gender: Optional[str] = Form(None),
    body_type: Optional[str] = Form(None),
    skin_tone: Optional[str] = Form(None),
    thermo_pref: Optional[str] = Form(None),
    photo: Optional[UploadFile] = File(None),
):
    # 🔥 修复点 1：把 exec 改为 execute(...).scalars()
    statement = select(UserProfile).where(UserProfile.username == username)
    existing_user = session.execute(statement).scalars().first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    profile = UserProfile(
        username=username,
        password=password,
        name=name,
        height=height,
        weight=weight,
        style_preferences=style_preferences,
        gender=gender,
        body_type=body_type,
        skin_tone=skin_tone,
        thermo_pref=thermo_pref,
    )

    session.add(profile)
    session.commit()
    session.refresh(profile)

    if photo:
        photo_path = _save_photo(profile.id, photo)
        profile.photo_path = photo_path
        session.add(profile)
        session.commit()
        session.refresh(profile)

    return profile

# --- 登录接口 ---
@router.post("/login")
async def login(data: UserLogin, session: SessionDep):
    # 🔥 修复点 2：把 exec 改为 execute(...).scalars()
    statement = select(UserProfile).where(UserProfile.username == data.username)
    user = session.execute(statement).scalars().first()

    if not user or user.password != data.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return {
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username,
        "name": user.name,
        "has_photo": bool(user.photo_path)
    }

# --- 其他 CRUD 接口 ---

@router.get("/", response_model=List[UserProfileRead])
async def list_user_profiles(session: SessionDep):
    stmt = select(UserProfile)
    # 🔥 修复点 3：把 exec 改为 execute(...).scalars()
    profiles = session.execute(stmt).scalars().all()
    return profiles

@router.get("/{user_id}", response_model=UserProfileRead)
async def get_user_profile(user_id: str, session: SessionDep):
    profile = session.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")
    return profile

@router.patch("/{user_id}", response_model=UserProfileRead)
async def update_user_profile(
    user_id: str,
    session: SessionDep,
    name: Optional[str] = Form(None),
    height: Optional[float] = Form(None),
    weight: Optional[float] = Form(None),
    style_preferences: Optional[str] = Form(None),
    gender: Optional[str] = Form(None),
    body_type: Optional[str] = Form(None),
    skin_tone: Optional[str] = Form(None),
    thermo_pref: Optional[str] = Form(None),
    photo: Optional[UploadFile] = File(None),
):
    profile = session.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    if name is not None: profile.name = name
    if height is not None: profile.height = height
    if weight is not None: profile.weight = weight
    if style_preferences is not None: profile.style_preferences = style_preferences
    if gender is not None: profile.gender = gender
    if body_type is not None: profile.body_type = body_type
    if skin_tone is not None: profile.skin_tone = skin_tone
    if thermo_pref is not None: profile.thermo_pref = thermo_pref

    if photo:
        _delete_photo_if_exists(profile.photo_path)
        photo_path = _save_photo(profile.id, photo)
        profile.photo_path = photo_path

    session.add(profile)
    session.commit()
    session.refresh(profile)
    return profile

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_profile(user_id: str, session: SessionDep):
    profile = session.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found.")

    _delete_photo_if_exists(profile.photo_path)
    session.delete(profile)
    session.commit()
    return

# --- 图片与 AI 接口 ---

@router.get("/photo/{user_id}")
async def get_profile_photo(user_id: str, session: SessionDep):
    profile = session.get(UserProfile, user_id)
    if not profile or not profile.photo_path:
        raise HTTPException(status_code=404, detail="Photo not found.")

    abs_path = BASE_DIR / profile.photo_path
    if not abs_path.exists():
        raise HTTPException(status_code=404, detail="Photo file missing on disk.")

    return FileResponse(abs_path)

@router.post("/{user_id}/analyze", response_model=UserProfileRead)
async def analyze_user_profile(user_id: str, session: SessionDep):
    profile = session.get(UserProfile, user_id)
    if not profile:
        raise HTTPException(404, "User profile not found.")

    if not profile.photo_path:
        raise HTTPException(400, "User has not uploaded a photo yet.")

    abs_path = BASE_DIR / profile.photo_path
    if not abs_path.exists():
        raise HTTPException(404, "Photo file missing on disk.")

    image_bytes = abs_path.read_bytes()

    features = await analyze_body_features(image_bytes)

    if features.get("gender"): profile.gender = features["gender"]
    if features.get("body_type"): profile.body_type = features["body_type"]
    if features.get("skin_tone"): profile.skin_tone = features["skin_tone"]
    if features.get("thermo_pref"): profile.thermo_pref = features["thermo_pref"]

    session.add(profile)
    session.commit()
    session.refresh(profile)

    return profile

# --- 兼容路由 ---
@compat_router.get("/{user_id}", response_model=UserProfileRead)
async def get_profile_compat(user_id: str, session: SessionDep):
    return await get_user_profile(user_id=user_id, session=session)