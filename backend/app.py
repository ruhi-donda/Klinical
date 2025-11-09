import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dedalus_runner import match_trials_freeform  # see below

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MatchRequest(BaseModel):
    query: str

@app.post("/match")
async def match_endpoint(req: MatchRequest):
    raw = await match_trials_freeform(req.query)

    # Expecting valid JSON from the agent; if not, fail gracefully
    try:
        data = json.loads(raw)
    except Exception:
        data = {"trials": []}

    if "trials" not in data or not isinstance(data["trials"], list):
        data = {"trials": []}

    return data
