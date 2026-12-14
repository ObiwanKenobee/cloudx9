from fastapi import APIRouter, HTTPException
from app.models.schemas import TendencyPrediction
from app.services.foresight import get_team_tendencies
from app.core.database import get_db

router = APIRouter(prefix="/foresight", tags=["foresight"])


@router.get("/{team_id}", response_model=list[TendencyPrediction])
def team_tendencies(team_id: str, map: str | None = None, context: str = "both"):
    conn = get_db()
    team = conn.execute("SELECT team_id FROM teams WHERE team_id = ?", [team_id]).fetchone()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return get_team_tendencies(team_id, map, context)
