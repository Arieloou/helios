# features/asset/services/csv_asset_parser.py

# Dedicated CSV parser for asset data (Single Responsibility Principle)
# This class only handles parsing CSV content into AssetCreate DTOs

import csv
import io
from typing import List

from pydantic import ValidationError

from ..schemas.asset_dto import AssetCreate


class CsvRowError:
    """Represents a single row parsing failure with context."""
    def __init__(self, row_number: int, raw_data: dict, error_message: str):
        self.row_number = row_number
        self.raw_data = raw_data
        self.error_message = error_message

    def __repr__(self) -> str:
        return f"Row {self.row_number}: {self.error_message}"


class CsvParseResult:
    """Holds successfully parsed assets and any row-level errors."""
    def __init__(self):
        self.assets: List[AssetCreate] = []
        self.errors: List[CsvRowError] = []

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    @property
    def success_count(self) -> int:
        return len(self.assets)

    @property
    def error_count(self) -> int:
        return len(self.errors)


# Expected CSV column headers mapped to AssetCreate field names
EXPECTED_HEADERS = [
    "code", "name", "location", "description", "exposition_level",
    "confidentiality_score", "integrity_score", "availability_score",
    "rto", "rpo", "assessment_id", "asset_type_id", "asset_owner_id",
]


class CsvAssetParser:
    """Parses CSV byte content into a list of validated AssetCreate objects.

    Follows the Single Responsibility Principle: this class only
    converts raw CSV bytes into domain DTOs with validation.
    """

    def parse(self, file_content: bytes, encoding: str = "utf-8") -> CsvParseResult:
        """Parse CSV bytes and return a CsvParseResult with valid assets and errors.

        Args:
            file_content: Raw bytes read from the uploaded file.
            encoding: Character encoding of the CSV file.

        Returns:
            CsvParseResult containing parsed AssetCreate objects and row errors.

        Raises:
            ValueError: If the file is empty or has invalid/missing headers.
        """
        result = CsvParseResult()

        # Decode bytes into text
        try:
            text = file_content.decode(encoding)
        except UnicodeDecodeError:
            raise ValueError(f"The file could not be decoded with encoding '{encoding}'")

        # Strip BOM if present (common in Excel-exported CSVs)
        text = text.lstrip("\ufeff")

        if not text.strip():
            raise ValueError("The CSV file is empty")

        reader = csv.DictReader(io.StringIO(text))

        # Validate that headers exist
        if reader.fieldnames is None:
            raise ValueError("The CSV file has no headers")

        # Normalize headers: lowercase + strip whitespace
        normalized_headers = [h.strip().lower() for h in reader.fieldnames]
        missing = set(EXPECTED_HEADERS) - {"description"} - set(normalized_headers)
        if missing:
            raise ValueError(f"Missing required CSV columns: {', '.join(sorted(missing))}")

        # Parse each row with Pydantic validation
        for row_number, raw_row in enumerate(reader, start=2):  # Row 1 = headers
            # Normalize keys to match AssetCreate fields
            normalized_row = {k.strip().lower(): (v.strip() if v else None) for k, v in raw_row.items()}

            try:
                asset = AssetCreate(**normalized_row)
                result.assets.append(asset)
            except (ValidationError, ValueError, TypeError) as e:
                result.errors.append(CsvRowError(
                    row_number=row_number,
                    raw_data=normalized_row,
                    error_message=str(e),
                ))

        if result.success_count == 0 and result.has_errors:
            raise ValueError(
                f"No valid assets found. All {result.error_count} rows had errors."
            )

        return result
