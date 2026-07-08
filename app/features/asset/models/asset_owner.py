# features/asset/models/asset_owner.py

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
import uuid

from app.core.Base import TimestampMixin, Base

class AssetOwner(TimestampMixin, Base):
    __tablename__ = "asset_owners"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)