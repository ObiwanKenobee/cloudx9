from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import tempfile

from app.models.schemas import IngestionResult
from app.data.ingest import ingest_directory, ingest_file
from app.data.sample_generator import generate_sample_dataset
from app.core.config import settings

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/ingest/directory", response_model=IngestionResult)
def ingest_from_directory(source_dir: str | None = None):
    directory = source_dir or settings.raw_data_dir
    return ingest_directory(directory)


@router.post("/ingest/sample", response_model=IngestionResult)
def ingest_sample_data(num_matches: int = 30):
    """Generate and ingest sample data for demo purposes."""
    sample_dir = settings.sample_data_dir
    generate_sample_dataset(sample_dir, num_matches)
    return ingest_directory(sample_dir)


@router.post("/ingest/upload", response_model=IngestionResult)
async def ingest_uploaded_file(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".json"):
        raise HTTPException(status_code=400, detail="Only JSON files are supported")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    return ingest_file(tmp_path)


@router.get("/status")
def data_status():
    from app.core.database import get_db
    conn = get_db()
    return {
        "teams": conn.execute("SELECT COUNT(*) FROM teams").fetchone()[0],
        "players": conn.execute("SELECT COUNT(*) FROM players").fetchone()[0],
        "matches": conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0],
        "maps": conn.execute("SELECT COUNT(*) FROM maps").fetchone()[0],
        "rounds": conn.execute("SELECT COUNT(*) FROM rounds").fetchone()[0],
        "player_round_stats": conn.execute("SELECT COUNT(*) FROM player_round_stats").fetchone()[0],
        "ability_events": conn.execute("SELECT COUNT(*) FROM ability_events").fetchone()[0],
    }
