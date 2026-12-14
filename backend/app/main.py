from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import get_db
from app.api import teams, players, foresight, counter_plan, copilot, data_mgmt

app = FastAPI(
    title="ORACLE Tactical Intelligence",
    description="AI-powered esports intelligence platform for professional VALORANT coaching.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(teams.router)
app.include_router(players.router)
app.include_router(foresight.router)
app.include_router(counter_plan.router)
app.include_router(copilot.router)
app.include_router(data_mgmt.router)


@app.on_event("startup")
async def startup():
    get_db()  # Initialize schema


@app.get("/health")
def health():
    return {"status": "ok", "service": "ORACLE Tactical Intelligence"}
