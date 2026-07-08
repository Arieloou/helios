from typing import Optional
from pydantic import BaseModel
# asset_dto.py

class AssetCreate(BaseModel):
    code: str
    name: str
    location: str
    description: Optional[str] = None
    exposition_level: str
    confidentiality_score: int
    integrity_score: int
    availability_score: int
    rto: float
    rpo: float
    assessment_id: int
    asset_type_id: int
    asset_owner_id: int

class AssetUpdate(BaseModel):
    id: str
    code: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    exposition_level: Optional[str] = None
    confidentiality_score: Optional[int] = None
    integrity_score: Optional[int] = None
    availability_score: Optional[int] = None
    rto: Optional[float] = None
    rpo: Optional[float] = None
    asset_type_id: Optional[int] = None
    asset_owner_id: Optional[int] = None
