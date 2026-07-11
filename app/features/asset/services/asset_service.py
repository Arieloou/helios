# features/asset/services/asset_service.py

# Import shared types, schemas, and dependencies
from typing import List

# pyrefly: ignore [missing-import]
from fastapi import UploadFile

# Import feature-specific types, schemas, and models
from ..repositories import AssetRepository
from ..schemas import AssetCreate, AssetUpdate
from ..schemas.asset_dto import BulkImportResult, RowError
from ..models import Asset

# Import CSV parser (Single Responsibility)
from .csv_asset_parser import CsvAssetParser

from app.core.decorators.audit_decorator import audit

class AssetService:
    def __init__(self, asset_repository: AssetRepository):
        self.asset_repository = asset_repository
        # Inject parser following Dependency Inversion Principle
        self.csv_parser = CsvAssetParser()

    @audit("create_asset")
    async def create_asset(self, asset: AssetCreate, assessment_id: str):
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
            assessment_id=assessment_id,
            asset_owner_id=asset.asset_owner_id
        )

        return await self.asset_repository.save(asset)

    @audit("create_assets_from_csv")
    async def create_assets_from_csv(self, file: UploadFile, assessment_id: str) -> BulkImportResult:
        """Upload and process a CSV file to create multiple assets in bulk.

        Workflow:
          1. Validate the file is a CSV by checking its content type.
          2. Read and parse the file content using CsvAssetParser.
          3. Iterate over valid rows and attempt to create each asset.
          4. Collect per-row errors without aborting the entire batch.
          5. Return a BulkImportResult summarizing successes and failures.

        Args:
            file: The uploaded CSV file (FastAPI UploadFile).
            assessment_id: The assessment to associate all assets with.

        Returns:
            BulkImportResult with counts and error details.

        Raises:
            ValueError: If the file type is invalid or CSV structure is broken.
        """
        # Validate file content type
        if file.content_type not in ("text/csv", "application/vnd.ms-excel"):
            raise ValueError(
                f"Invalid file type '{file.content_type}'. Only CSV files are accepted."
            )

        # Read raw bytes from the uploaded file
        content = await file.read()

        # Parse CSV into validated AssetCreate DTOs
        parse_result = self.csv_parser.parse(content)

        # Collect parsing errors
        row_errors: List[RowError] = [
            RowError(row_number=e.row_number, error_message=e.error_message)
            for e in parse_result.errors
        ]

        # Attempt to persist each valid asset
        created_count = 0
        for asset_dto in parse_result.assets:
            try:
                await self.create_asset(asset_dto, assessment_id)
                created_count += 1
            except ValueError as e:
                # Capture creation-level errors (e.g., duplicate code)
                row_errors.append(RowError(
                    row_number=0,  # Row unknown at this stage
                    error_message=f"Asset '{asset_dto.code}': {str(e)}",
                ))

        total_rows = parse_result.success_count + parse_result.error_count
        return BulkImportResult(
            total_rows=total_rows,
            created_count=created_count,
            error_count=len(row_errors),
            errors=row_errors,
        )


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
                raise ValueError("El código único del activo ya existe")

        # Apply updated fields to the entity
        for field, value in update_data.items():
            setattr(asset_db, field, value)

        # Recalculate total_score only when a score field changed
        score_fields = {"confidentiality_score", "integrity_score", "availability_score"}
        if score_fields & update_data.keys():
            asset_db.total_score = self.get_total_score(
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