from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Text, Float, DateTime, func
from typing import Optional
from datetime import datetime

Base = declarative_base()

class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(64))
    brand: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    color: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    material: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    style_tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # "smart,casual"
    season: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    buy_link: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime, server_default=func.current_timestamp())
