from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import json
from app.orchestrator import run_pipeline
from app.sqlite_store import init_db, save_case
import os

app = FastAPI(title="MedPrompt - ROMA+Dobby Demo")

init_db()

class NoCacheStaticFiles(StaticFiles):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

app.mount("/static", NoCacheStaticFiles(directory="static"), name="static")

class AssessRequest(BaseModel):
    patient_data: dict
    query: str

@app.get("/")
def root():
    from fastapi.responses import FileResponse
    return FileResponse(
        "static/index.html",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

@app.get("/health")
def health():
    return {"status": "ok", "use_roma": os.getenv("USE_ROMA", "false")}

@app.post("/api/v1/assess")
def assess(req: AssessRequest):
    try:
        out = run_pipeline(req.patient_data, req.query)
        save_case(req.query, json.dumps(req.patient_data), json.dumps(out["final_report"]))
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
