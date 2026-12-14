from fastapi import APIRouter, HTTPException
from app.models.schemas import CounterPlan
from app.services.counter_strategy import generate_counter_plan

router = APIRouter(prefix="/counter-plan", tags=["counter-plan"])


@router.get("/{team_id}", response_model=CounterPlan)
def counter_plan(team_id: str, map: str | None = None, context: str = "both"):
    plan = generate_counter_plan(team_id, map, context)
    if not plan:
        raise HTTPException(status_code=404, detail="Team not found or insufficient data")
    return plan
