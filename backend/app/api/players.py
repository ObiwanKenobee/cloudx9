from fastapi import APIRouter, HTTPException
from app.models.schemas import PlayerProfile
from app.services.profiling import get_player_profile
from app.core.database import get_db

router = APIRouter(prefix="/players", tags=["players"])


@router.get("/{player_id}", response_model=PlayerProfile)
def player_profile(player_id: str):
    profile = get_player_profile(player_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Player not found")
    return profile


@router.get("/team/{team_id}")
def players_by_team(team_id: str):
    conn = get_db()
    rows = conn.execute(
        "SELECT player_id, ign, team_id, role FROM players WHERE team_id = ?", [team_id]
    ).fetchall()
    return [{"player_id": r[0], "ign": r[1], "team_id": r[2], "role": r[3]} for r in rows]
