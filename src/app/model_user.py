# backend/models/user_profile.py

import uuid
from typing import Optional

from sqlmodel import SQLModel, Field


class UserProfile(SQLModel, table=True):
    """
    持久化在数据库里的用户档案模型。

    其中部分字段（gender / body_type / skin_tone / thermo_pref）
    是专门为 AI 侧 /api/command 所需的 profile_public 而设计的。
    """

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        primary_key=True,
        index=True,
        description="User profile ID (UUID string)",
    )
    #账号密码
    username: str = Field(index=True, unique=True)
    password: str
    # 基础信息
    name: str = Field(description="User display name or nickname")
    height: float = Field(description="User height in cm")
    weight: float = Field(description="User weight in kg")

    # 文本形式的风格偏好（可以是逗号分隔或自由文本描述）
    style_preferences: str = Field(
        description="Free-form style preference text, e.g. 'casual,minimal,streetwear'"
    )

    # === 下面这些字段是为了和 AI 侧对齐而新增的 ===
    # 性别：/api/command 中如果 profile 或 payload 里都没有 gender，会直接报错
    gender: Optional[str] = Field(
        default=None,
        description="User gender, e.g. 'male', 'female'",
        max_length=16,
    )

    # 体型：由你的图片分析模块或用户手动输入
    body_type: Optional[str] = Field(
        default=None,
        description=(
            "Body shape label, e.g. 'rectangle', 'triangle', "
            "'inverted_triangle', 'hourglass', 'round'"
        ),
        max_length=64,
    )

    # 肤色：用于后续色彩搭配建议
    skin_tone: Optional[str] = Field(
        default=None,
        description=(
            "Skin tone label, e.g. 'light-warm', 'light-cool', "
            "'medium-warm', 'deep-neutral'"
        ),
        max_length=64,
    )

    # 冷热偏好：AI 侧 thermo_pref，取值建议 'cold' / 'normal' / 'hot'
    thermo_pref: Optional[str] = Field(
        default=None,
        description="Thermal preference: 'cold', 'normal', or 'hot'",
        max_length=16,
    )

    # 照片路径：你上传保存到本地后的相对路径
    photo_path: Optional[str] = Field(
        default=None,
        description="Relative path to the stored profile photo under /uploads",
    )
