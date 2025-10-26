from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Text
from typing import Optional

Base = declarative_base()

class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(64))
    color: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    material: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    style_tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # "smart,casual"
    season: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    buy_link: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
