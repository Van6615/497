# backend/schemas/user_profile.py

from typing import Optional
from sqlmodel import SQLModel
from pydantic import BaseModel

class UserProfileBase(SQLModel):
    """
    公共字段：Create / Read 都会用到。
    """

    name: str
    height: float
    weight: float
    style_preferences: str

    # 新增字段（和 AI 对齐）
    gender: Optional[str] = None
    body_type: Optional[str] = None
    skin_tone: Optional[str] = None
    thermo_pref: Optional[str] = None


class UserProfileCreate(UserProfileBase):
    """
    创建时使用的 schema。
    目前和 Base 一致，如果以后有必须字段，可以单独加。
    """
    pass


class UserProfileUpdate(SQLModel):
    """
    局部更新使用的 schema：所有字段都是可选的。
    用于 PATCH /api/user_profile/{id}
    """

    name: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    style_preferences: Optional[str] = None

    gender: Optional[str] = None
    body_type: Optional[str] = None
    skin_tone: Optional[str] = None
    thermo_pref: Optional[str] = None


class UserProfileRead(UserProfileBase):
    """
    返回给前端时使用的 schema。
    在 Base 的基础上增加 id 和 photo_path。
    """

    id: str
    photo_path: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str