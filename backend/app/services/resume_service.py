"""Resume service — orchestrates file storage, parsing execution, and status tracking."""
import asyncio
import os
import time
import uuid
from pathlib import Path
from typing import Optional
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.config.settings import settings
from app.schemas.resume import ParseJobResponse, BatchJobResponse
from app.services.candidate_store import store

logger = structlog.get_logger(__name__)


class ResumeService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def enqueue_parse(self, file: UploadFile, webhook_url: Optional[str] = None, priority: int = 5) -> ParseJobResponse:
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

            final_state = await pipeline.ainvoke(initial_state)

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

    async def get_job_status(self, job_id: uuid.UUID) -> Optional[ParseJobResponse]:
        job_data = store.get_job(job_id)
        if not job_data:
            return None

        cid = None
        if job_data.get("candidate_id"):
            try:
                cid = uuid.UUID(str(job_data["candidate_id"]))
            except Exception:
                cid = None

        parsed_data = job_data.get("parsed_data")
        validation = job_data.get("validation") or (parsed_data.get("validation") if isinstance(parsed_data, dict) else None)

        cand_name = job_data.get("candidate_name")
        if not cand_name and isinstance(parsed_data, dict):
            cand_name = parsed_data.get("name")

        return ParseJobResponse(
            job_id=job_id,
            status=job_data.get("status", "processing"),
            candidate_id=cid,
            candidate_name=cand_name,
            filename=job_data.get("filename"),
            file_type=job_data.get("file_type"),
            created_at=job_data.get("created_at"),
            processing_time_ms=job_data.get("processing_time_ms"),
            estimated_seconds=job_data.get("estimated_seconds"),
            error=job_data.get("error"),
            parsed_data=parsed_data,
            validation=validation,
        )

    async def enqueue_batch(self, files:list[UploadFile], webhook_url: Optional[str] = None) -> BatchJobResponse:
        batch_id = uuid.uuid4()
        for f in files:
            await self.enqueue_parse(f, webhook_url=webhook_url)
        return BatchJobResponse(batch_id=batch_id, file_count=len(files), status="queued")

    async def get_batch_status(self, batch_id: uuid.UUID) -> BatchJobResponse:
        return BatchJobResponse(batch_id=batch_id, file_count=0, status="completed")
