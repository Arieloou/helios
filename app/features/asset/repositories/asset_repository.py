# features/asset/repositories/asset_repository.py

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List

from ..models import Asset

class AssetRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_name(self, name: str) -> Optional[Asset]:
        stmt = select(Asset).where(Asset.name == name)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, id: str) -> Optional[Asset]:
        stmt = select(Asset).where(Asset.id == id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_all_by_assessment_id(self, assessment_id: str) -> List[Asset]:
        stmt = select(Asset).where(Asset.assessment_id == assessment_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
    
    async def get_all(self) -> List[Asset]:
        stmt = select(Asset)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def save(self, asset: Asset) -> Asset:
        self.db.add(asset)
        await self.db.commit()
        await self.db.refresh(asset)
        return asset

    async def delete(self, asset: Asset) -> Asset:
        await self.db.delete(asset)
        await self.db.commit()
        return asset