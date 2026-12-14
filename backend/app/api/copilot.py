from fastapi import APIRouter
from app.models.schemas import CopilotRequest, CopilotResponse
from app.services.copilot import run_copilot

router = APIRouter(prefix="/copilot", tags=["copilot"])


@router.post("/", response_model=CopilotResponse)
async def copilot(request: CopilotRequest):
    return await run_copilot(request)
