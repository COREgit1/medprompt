import json
from datetime import datetime

def run(explanation):
    if isinstance(explanation, dict) and "raw" in explanation:
        report = {
            "summary": explanation["raw"],
            "timestamp": datetime.utcnow().isoformat(),
            "format": "text"
        }
    else:
        report = {
            "summary": explanation,
            "timestamp": datetime.utcnow().isoformat(),
            "format": "fhir-like"
        }
    return {"final_report": report}
