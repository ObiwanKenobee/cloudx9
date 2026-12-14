from fastapi import APIRouter, HTTPException
from app.models.schemas import TeamSummary, TeamProfile
from app.services.profiling import get_all_teams, get_team_profile

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("/", response_model=list[TeamSummary])
def list_teams():
    return get_all_teams()


@router.get("/{team_id}", response_model=TeamProfile)
def team_profile(team_id: str):
    profile = get_team_profile(team_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Team not found")
    return profile
