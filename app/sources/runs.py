"""
Run source.

This source handles pipeline runs and stage runs.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging_config import get_logger
from app.models.pipeline_run_schema import PipelineRun
from app.models.stage_run_schema import StageRun

logger = get_logger(__name__)


class RunSource:
    """
    Source for managing pipeline runs and stage runs.
    """

    def __init__(self, db):
        """
        Initialize the Run source.

        Args:
            db: Database session
        """
        self.db = db

    async def create(self) -> int:
        """
        Create a new pipeline run.

        Returns:
            The new run ID̥
        """
        try:
            run = PipelineRun(status="running")
            self.db.add(run)
            await self.db.flush()
            logger.info(f"Created pipeline run {run.id}")
            return run.id
        except Exception as e:
            logger.error(f"Failed to create pipeline run: {e}")
            raise

    async def get_latest(self) -> Optional[PipelineRun]:
        """Return the most recently created pipeline run, if one exists."""
        result = await self.db.execute(
            select(PipelineRun)
            .order_by(PipelineRun.created_at.desc(), PipelineRun.id.desc())
            .limit(1)
        )
        return result.scalars().first()

    async def start_stage(self, run_id: int, stage: str):
        """
        Start a stage for a run.

        Args:
            run_id: Pipeline run ID
            stage: Stage name
        """
        try:
            stage_run = StageRun(
                pipeline_run_id=run_id,
                stage=stage,
                status="running",
                started_at=datetime.now(timezone.utc)
            )
            self.db.add(stage_run)
            await self.db.flush()
            logger.info(f"Started stage {stage} for run {run_id}")
        except Exception as e:
            logger.error(f"Failed to start stage {stage} for run {run_id}: {e}")
            raise

    async def finish_stage(self, run_id: int, stage: str, status: str, row_count: int, error: Optional[str] = None):
        """
        Finish a stage for a run.

        Args:
            run_id: Pipeline run ID
            stage: Stage name
            status: Stage status (succeeded, failed, partial)
            row_count: Number of rows processed
            error: Error message if failed
        """
        try:
            stage_run = (await self.db.execute(
                select(StageRun).where(
                    StageRun.pipeline_run_id == run_id,
                    StageRun.stage == stage
                )
            )).scalar_one_or_none()

            if stage_run:
                stage_run.status = status
                stage_run.row_count = row_count
                stage_run.error = error
                stage_run.finished_at = datetime.now(timezone.utc)
            else:
                # Create a finished stage if it doesn't exist
                stage_run = StageRun(
                    pipeline_run_id=run_id,
                    stage=stage,
                    status=status,
                    row_count=row_count,
                    error=error,
                    started_at=datetime.now(timezone.utc),
                    finished_at=datetime.now(timezone.utc)
                )
                self.db.add(stage_run)

            await self.db.flush()
            logger.info(f"Finished stage {stage} for run {run_id} with status {status}")
        except Exception as e:
            logger.error(f"Failed to finish stage {stage} for run {run_id}: {e}")
            raise

    async def skip_stage(self, run_id: int, stage: str):
        """
        Skip a stage for a run.

        Args:
            run_id: Pipeline run ID
            stage: Stage name
        """
        try:
            stage_run = StageRun(
                pipeline_run_id=run_id,
                stage=stage,
                status="skipped",
                row_count=0,
                started_at=datetime.now(timezone.utc),
                finished_at=datetime.now(timezone.utc)
            )
            self.db.add(stage_run)
            await self.db.flush()
            logger.info(f"Skipped stage {stage} for run {run_id}")
        except Exception as e:
            logger.error(f"Failed to skip stage {stage} for run {run_id}: {e}")
            raise

    async def finish_run(self, run_id: int) -> str:
        """
        Finish a pipeline run and determine overall status.

        Args:
            run_id: Pipeline run ID

        Returns:
            Final run status (succeeded, partial, failed)
        """
        try:
            # Get all stages for this run
            stages = (await self.db.execute(
                select(StageRun).where(StageRun.pipeline_run_id == run_id)
            )).scalars().all()

            if not stages:
                status = "failed"
            else:
                # Determine overall status
                has_failed = any(s.status == "failed" for s in stages)
                has_succeeded = any(s.status == "succeeded" for s in stages)

                if has_failed and not has_succeeded:
                    status = "failed"
                elif has_failed:
                    status = "partial"
                else:
                    status = "succeeded"

            # Update the run
            run = (await self.db.execute(
                select(PipelineRun).where(PipelineRun.id == run_id)
            )).scalar_one_or_none()

            if run:
                run.status = status
                run.finished_at = datetime.now(timezone.utc)

            await self.db.flush()
            logger.info(f"Finished pipeline run {run_id} with status {status}")
            return status
        except Exception as e:
            logger.error(f"Failed to finish pipeline run {run_id}: {e}")
            raise

    async def get_stages(self, run_id: int) -> List[Dict[str, Any]]:
        """
        Get all stages for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of stage dictionaries
        """
        stages = (await self.db.execute(
            select(StageRun).where(StageRun.pipeline_run_id == run_id)
            .order_by(StageRun.started_at)
        )).scalars().all()

        return [
            {
                "stage": s.stage,
                "status": s.status,
                "row_count": s.row_count,
                "error": s.error,
                "started_at": s.started_at.isoformat() if s.started_at else None,
                "finished_at": s.finished_at.isoformat() if s.finished_at else None,
            }
            for s in stages
        ]
