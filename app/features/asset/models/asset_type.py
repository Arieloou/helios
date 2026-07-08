# features/asset/models/asset_type.py

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
import uuid

from app.core.Base import TimestampMixin, Base

class AssetType(TimestampMixin, Base):
    __tablename__ = "asset_types"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)    