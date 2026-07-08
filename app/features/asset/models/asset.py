# features/asset/models/asset.py

from sqlalchemy import CHAR
from sqlalchemy import ForeignKey
from sqlalchemy import String, Integer,Text
from sqlalchemy.orm import Mapped, mapped_column
import uuid

from app.core.Base import TimestampMixin, Base

class Asset(TimestampMixin, Base):
    __tablename__ = "asset"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=True) # Asset ID (manual)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)    
    
    # Exposition Level: I = Internal, E = External
    exposition_level: Mapped[str] = mapped_column(CHAR(1), nullable=False)
    
    # CID parameters
    confidentiality_score: Mapped[int] = mapped_column(Integer, nullable=False) # Confidentiality
    integrity_score: Mapped[int] = mapped_column(Integer, nullable=False) # Integrity
    availability_score: Mapped[int] = mapped_column(Integer, nullable=False) # Availability    
    total_score: Mapped[int] = mapped_column(Integer, nullable=False) # Total score

    # Bussiness Continuity metrics
    rto: Mapped[int] = mapped_column(Integer, nullable=False) # Recovery Time Objective
    rpo: Mapped[int] = mapped_column(Integer, nullable=False) # Recovery Point Objective  

    asset_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("asset_types.id"),nullable=False)
    assessment_id: Mapped[str] = mapped_column(String(36), ForeignKey("assessments.id"),nullable=False)
    asset_owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("asset_owners.id"),nullable=False)

    __encrypted_fields__ = ["name", "location", "description"]