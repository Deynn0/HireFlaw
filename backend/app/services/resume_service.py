"""Resume service — orchestrates file storage, parsing execution, and status tracking."""
import asyncio
import time
import uuid
from pathlib import Path
from typing import Any

import structlog
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.schemas.resume import BatchJobResponse, ParseJobResponse
from app.services.candidate_store import store

logger = structlog.get_logger(__name__)


class ResumeService:
    def __init__(self, db: AsyncSession | None = None) -> None:
        self.db = db
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def enqueue_parse(self, file: UploadFile, webhook_url: str | None = None, priority: int = 5) -> ParseJobResponse:
        job_id = uuid.uuid4()
        original_name = file.filename or "resume.txt"
        ext = original_name.rsplit(".", 1)[-1].lower() if "." in original_name else "txt"
        if ext not in ["pdf", "docx", "txt"]:
            ext = "txt"

        safe_filename = f"{job_id}_{Path(original_name).name}"
        file_path = self.upload_dir / safe_filename

        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        store.set_job(job_id, {
            "job_id": str(job_id),
            "status": "queued",
            "filename": original_name,
            "file_path": str(file_path),
            "file_type": ext,
            "webhook_url": webhook_url,
            "estimated_seconds": 5,
        })

        # Launch async parsing in background
        asyncio.create_task(self._process_resume(job_id, str(file_path), ext))

        return ParseJobResponse(
            job_id=job_id,
            status="queued",
            estimated_seconds=5,
        )

    async def _process_resume(self, job_id: uuid.UUID, file_path: str, file_type: str) -> None:
        t0 = time.time()
        try:
            store.set_job(job_id, {"status": "processing"})
            from app.orchestration.graph import pipeline
            from app.orchestration.state import AgentState

            initial_state: AgentState = {
                "job_id": str(job_id),
                "file_path": file_path,
                "file_type": file_type,
                "raw_text": None,
                "parsed_resume": None,
                "normalised_skills": None,
                "emerging_skills": None,
                "candidate_embedding": None,
                "candidate_id": None,
                "error": None,
                "status": "processing",
            }

            final_state: dict[str, Any] = await pipeline.ainvoke(initial_state)

            elapsed_ms = int((time.time() - t0) * 1000)
            candidate_id = final_state.get("candidate_id")
            status = final_state.get("status", "completed")
            error_msg = final_state.get("error")
            parsed_resume = final_state.get("parsed_resume") or {}
            validation = parsed_resume.get("validation") or {}

            store.set_job(job_id, {
                "status": status,
                "candidate_id": candidate_id,
                "processing_time_ms": elapsed_ms,
                "error": error_msg,
                "parsed_data": parsed_resume,
                "validation": validation,
            })
            logger.info("resume_parsed_successfully", job_id=str(job_id), candidate_id=candidate_id)

        except Exception as exc:
            elapsed_ms = int((time.time() - t0) * 1000)
            logger.error("resume_parsing_error", job_id=str(job_id), error=str(exc))
            store.set_job(job_id, {
                "status": "failed",
                "error": str(exc),
                "processing_time_ms": elapsed_ms,
            })

    async def get_job_status(
        self,
        job_id: uuid.UUID | str | Any,
        *,
        request_user_id: str | None = None,
        is_admin: bool = False,
    ) -> ParseJobResponse | None:
        """Fetch and safely normalize the status and results of a parsing job.

        Edge cases handled:
        - Job ID validation & input type safety (UUID, str, unexpected types)
        - Thread-safe copy retrieval from candidate store
        - User authorization verification against job owner/user_id
        - Data integrity: sanitizes null, corrupted, or missing parsed data & metrics
        - Candidate name resolution from parsed_data or candidate profile store
        - Consistent ParseJobResponse schema validation without crashing
        """
        if job_id is None:
            return None

        try:
            # Handle str / uuid.UUID / unexpected types safely
            job_data = store.get_job(job_id)
        except Exception as exc:
            logger.warning("failed_to_get_job_from_store", job_id=str(job_id), error=str(exc))
            return None

        if not job_data or not isinstance(job_data, dict):
            return None

        # Authorization: If job is tagged with an owner/user_id, verify access permissions
        job_owner = job_data.get("user_id") or job_data.get("owner_id")
        if job_owner and request_user_id and not is_admin:
            if str(job_owner).strip().lower() != str(request_user_id).strip().lower():
                from fastapi import HTTPException, status
                logger.warning(
                    "unauthorized_job_access_attempt",
                    job_id=str(job_id),
                    requested_by=request_user_id,
                    job_owner=job_owner,
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to view this job.",
                )

        # 1. Candidate ID validation
        cid = None
        raw_cid = job_data.get("candidate_id")
        if raw_cid:
            try:
                cid = uuid.UUID(str(raw_cid).strip())
            except Exception:
                cid = None

        # 2. Parsed Data & Validation sanitization
        parsed_data = job_data.get("parsed_data")
        if not isinstance(parsed_data, dict):
            parsed_data = None

        validation = job_data.get("validation")
        if not isinstance(validation, dict):
            validation = parsed_data.get("validation") if parsed_data else None
        if not isinstance(validation, dict):
            validation = None

        # 3. Candidate name resolution (job record -> parsed_data -> candidate store)
        cand_name = job_data.get("candidate_name")
        if not cand_name and parsed_data:
            cand_name = parsed_data.get("name")
        if not cand_name and cid:
            try:
                cand = store.get_candidate(str(cid))
                if cand and isinstance(cand, dict):
                    cand_name = cand.get("name")
            except Exception:
                pass

        # 4. Safe timing metrics
        pt = job_data.get("processing_time_ms")
        pt_val = int(pt) if isinstance(pt, (int, float)) and not isinstance(pt, bool) and pt >= 0 else None

        es = job_data.get("estimated_seconds")
        es_val = int(es) if isinstance(es, (int, float)) and not isinstance(es, bool) and es >= 0 else None

        # 5. File details & file type inference
        filename = job_data.get("filename")
        file_type = job_data.get("file_type")
        if not file_type and filename and "." in str(filename):
            file_type = str(filename).rsplit(".", 1)[-1].lower()

        # 6. Status normalization
        raw_status = str(job_data.get("status") or "queued").lower().strip()
        if raw_status == "done":
            raw_status = "completed"
        elif raw_status == "running":
            raw_status = "processing"
        elif raw_status == "error":
            raw_status = "failed"
        if raw_status not in ("queued", "processing", "completed", "failed", "cancelled"):
            raw_status = "queued"

        # 7. Safe UUID normalization for job_id
        try:
            norm_job_id = uuid.UUID(str(job_data.get("job_id") or job_id))
        except Exception:
            norm_job_id = job_id if isinstance(job_id, uuid.UUID) else uuid.uuid4()

        return ParseJobResponse(
            job_id=norm_job_id,
            status=raw_status,
            candidate_id=cid,
            candidate_name=str(cand_name) if cand_name else None,
            filename=str(filename) if filename else None,
            file_type=str(file_type).lower() if file_type else None,
            created_at=str(job_data["created_at"]) if job_data.get("created_at") else None,
            processing_time_ms=pt_val,
            estimated_seconds=es_val,
            error=str(job_data["error"]) if job_data.get("error") else None,
            parsed_data=parsed_data,
            validation=validation,
        )

    get_job = get_job_status

    async def enqueue_batch(self, files:list[UploadFile], webhook_url: str | None = None) -> BatchJobResponse:
        batch_id = uuid.uuid4()
        for f in files:
            await self.enqueue_parse(f, webhook_url=webhook_url)
        return BatchJobResponse(batch_id=batch_id, file_count=len(files), status="queued")

    async def get_batch_status(self, batch_id: uuid.UUID) -> BatchJobResponse:
        return BatchJobResponse(batch_id=batch_id, file_count=0, status="completed")
