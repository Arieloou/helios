# features/asset/services/asset_service.py

# Import shared types, schemas, and dependencies
from typing import List

# Import feature-specific types, schemas, and models
from ..repositories import AssetRepository
from ..schemas import AssetCreate, AssetUpdate
from ..models import Asset

from app.core.decorators.audit_decorator import audit

class AssetService:
    def __init__(self, asset_repository: AssetRepository):
        self.asset_repository = asset_repository

    @audit("create_asset")
    async def create_asset(self, asset: AssetCreate):
        if await self.asset_repository.get_by_code(asset.code):
            raise ValueError("El código del activo ya existe")
        
        # Calculate total score
        total_score = self.get_total_score(asset.confidentiality_score, asset.integrity_score, asset.availability_score)

        asset = Asset(
            code=asset.code,
            name=asset.name,
            location=asset.location,
            description=asset.description,
            exposition_level=asset.exposition_level,
            confidentiality_score=asset.confidentiality_score,
            integrity_score=asset.integrity_score,
            availability_score=asset.availability_score,
            total_score=total_score,            
            rto=asset.rto,
            rpo=asset.rpo,
            asset_type_id=asset.asset_type_id,
            assessment_id=asset.assessment_id,
            asset_owner_id=asset.asset_owner_id
        )
        return await self.asset_repository.save(asset)

    def get_total_score(self, confidentiality_score: int, integrity_score: int, availability_score: int) -> int:
        if not confidentiality_score or not integrity_score or not availability_score:
            raise ValueError("Puntuaciones no encontradas")
        return confidentiality_score + integrity_score + availability_score

    # Update asset details
    @audit("update_asset")
    async def update_asset(self, asset: AssetUpdate):
        asset_db = await self.asset_repository.get_by_id(asset.id)
        if not asset_db:
            raise ValueError("Activo no encontrado")

        update_data = asset.model_dump(exclude_unset=True)

        # Validate code uniqueness only when the code actually changes
        if "code" in update_data and update_data["code"] != asset_db.code:
            if await self.asset_repository.get_by_code(update_data["code"]):
                raise ValueError("El código del activo ya existe")

        # Apply updated fields to the entity
        for field, value in update_data.items():
            setattr(asset_db, field, value)

        # Recalculate total_score only when a score field changed
        score_fields = {"confidentiality_score", "integrity_score", "availability_score"}
        if score_fields & update_data.keys():
            asset_db.total_score = self._calculate_total_score(
                asset_db.confidentiality_score,
                asset_db.integrity_score,
                asset_db.availability_score,
            )

        return await self.asset_repository.save(asset_db)


    @audit("delete_asset")
    async def delete_asset(self, asset_id: str):
        asset_db = await self.asset_repository.get_by_id(asset_id)

        if not asset_db:
            raise ValueError("Activo no encontrado")

        await self.asset_repository.delete(asset_db)

    async def get_all_assets(self) -> List[Asset]:
        return await self.asset_repository.get_all()

    async def get_assets_by_assessment_id(self, assessment_id: str) -> List[Asset]:
        return await self.asset_repository.get_all_by_assessment_id(assessment_id)