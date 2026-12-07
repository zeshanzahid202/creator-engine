"""
UniEraX Creator Engine — Base Job Handler
"""

from typing import Dict, Any, Callable, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ai import ProcessingJob

class BaseJobHandler:
    async def execute(
        self,
        job: ProcessingJob,
        payload: Dict[str, Any],
        db: AsyncSession,
        progress_callback: Optional[Callable[[int, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Execute the job task.
        Must return a dict to be stored in job.result_json.
        """
        raise NotImplementedError
