# features/assessment/services/assessment_service.py

# Import shared types, schemas, and dependencies
from datetime import datetime, timezone

# Import feature-specific types, schemas, and models
from ..repositories import AssessmentRepository
from ..schemas import AssessmentStatus, AssessmentCreate
from ..models import Assessment

from app.core.decorators.audit_decorator import audit

class AssessmentService:
    def __init__(self, assessment_repository: AssessmentRepository):
        self.assessment_repository = assessment_repository

    @audit("create_assessment")
    async def create_assessment(self, assessment: AssessmentCreate, current_user_id: str):
        if await self.assessment_repository.get_by_name(assessment.name):
            raise ValueError("La evaluación ya existe")
                
        assessment = Assessment(
            name=assessment.name,
            description=assessment.description,
            period=assessment.period,
            status=AssessmentStatus.ACTIVE.value,
            created_by=current_user_id
        )
        return await self.assessment_repository.save(assessment)

    # Update assessment details
    @audit("update_assessment")
    async def update_assessment(self, assessment: AssessmentCreate, current_user_id: str):
        assessment_db = await self.assessment_repository.get_by_id(assessment.id)

        if not assessment_db:
            raise ValueError("Evaluación no encontrada")

        update_data = assessment.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(assessment_db, field, value)
        
        assessment_db.modified_by = current_user_id

        return await self.assessment_repository.save(assessment_db)

    @audit("close_assessment")  
    async def close_assessment(self, assessment_id: str, current_user_id: str):
        assessment_db = await self.assessment_repository.get_by_id(assessment_id)
        
        if not assessment_db:
            raise ValueError(f"No se encontró la evaluación con id {assessment_id}")

        assessment_db.status = AssessmentStatus.CLOSED.value
        assessment_db.closed_at = datetime.now(timezone.utc)
        assessment_db.closed_by = current_user_id
        
        return await self.assessment_repository.save(assessment_db)

    @audit("archive_assessment")
    async def archive_assessment(self, assessment_id: str, current_user_id: str):
        assessment_db = await self.assessment_repository.get_by_id(assessment_id)

        if not assessment_db:
            raise ValueError("Evaluación no encontrada")

        assessment_db.status = AssessmentStatus.ARCHIVED.value
        assessment_db.archived_at = datetime.now(timezone.utc) 
        assessment_db.archived_by = current_user_id
        
        return await self.assessment_repository.save(assessment_db)

    @audit("reopen_assessment")
    async def reopen_assessment(self, assessment_id: str, current_user_id: str):
        assessment_db = await self.assessment_repository.get_by_id(assessment_id)

        if not assessment_db:
            raise ValueError("Evaluación no encontrada")

        assessment_db.status = AssessmentStatus.ACTIVE.value
        assessment_db.closed_at = None
        assessment_db.archived_at = None
        assessment_db.modified_by = current_user_id
        
        return await self.assessment_repository.save(assessment_db)
    
    # It includes all assessment types (active, closed, archived)
    async def get_all_assessments(self):
        return await self.assessment_repository.get_all()

    async def get_all_closed_assessments(self):
        return await self.assessment_repository.get_closed()

    async def get_all_archived_assessments(self):
        return await self.assessment_repository.get_archived()

    async def get_all_active_assessments(self):
        return await self.assessment_repository.get_active()