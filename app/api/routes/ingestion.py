import logging
import os
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_settings
from app.core.config import Settings
from app.schemas.transaction import IngestionResult
from app.services.ingestion import ingest_csv

logger = logging.getLogger(__name__)

router = APIRouter(tags=["ingestion"])


@router.post("", response_model=IngestionResult, status_code=201, summary="Ingest transactions from CSV")
async def ingest_transactions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> IngestionResult:
    if file.content_type not in {"text/csv", "application/csv", "application/vnd.ms-excel", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Unsupported file type, expected CSV")

    suffix = Path(file.filename or "transactions.csv").suffix or ".csv"
    temp_file = NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        with temp_file as tmp:
            shutil.copyfileobj(file.file, tmp)
        result = ingest_csv(temp_file.name, db, chunk_size=settings.ingestion_chunk_size)
    except Exception as exc:  # pragma: no cover - defensive logging
        logger.exception("CSV ingestion failed")
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        file.file.close()
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)

    return result

