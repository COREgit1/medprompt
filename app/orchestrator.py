import os
import importlib.util
import json
from pathlib import Path

ROMA_AVAILABLE = False
try:
    from roma_dspy import RomaClient
    ROMA_AVAILABLE = True
except Exception:
    ROMA_AVAILABLE = False

AGENTS_DIR = Path(__file__).resolve().parents[1].joinpath("roma_agents", "agents")

def load_agent_module(name):
    path = AGENTS_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    raise ImportError(f"Could not load agent module: {name}")

def run_pipeline(patient_data: dict, query: str):
    use_roma = os.getenv("USE_ROMA", "false").lower() == "true"
    
    if use_roma and ROMA_AVAILABLE:
        return run_roma_pipeline(patient_data, query)
    else:
        return run_sequential_pipeline(patient_data, query)

def run_sequential_pipeline(patient_data: dict, query: str):
    """Traditional sequential agent execution"""
    data_agent = load_agent_module("data_agent")
    verify_agent = load_agent_module("verify_agent")
    explain_agent = load_agent_module("explain_agent")
    report_agent = load_agent_module("report_agent")

    ev = data_agent.run(query=query, patient_data=patient_data).get("evidence_data", [])
    verified = verify_agent.run(evidence_data=ev).get("verified_context", [])
    explanation = explain_agent.run(patient_data=patient_data, verified_context=verified).get("explanation")
    final = report_agent.run(explanation=explanation).get("final_report")
    return {
        "evidence_count": len(ev),
        "verified_count": len(verified),
        "explanation": explanation,
        "final_report": final
    }

def run_roma_pipeline(patient_data: dict, query: str):
    """ROMA-powered hierarchical task decomposition and execution"""
    from roma_dspy import RomaClient
    
    client = RomaClient()
    
    task_description = f"""
    Analyze the following patient case and provide a diagnostic assessment:
    
    Patient Data:
    {json.dumps(patient_data, indent=2)}
    
    Clinical Query: {query}
    
    Required Steps:
    1. Retrieve relevant medical evidence from PubMed
    2. Verify and score the evidence quality
    3. Generate medical reasoning and differential diagnoses using clinical guidelines
    4. Format a structured diagnostic report
    """
    
    result = client.solve(task_description)
    
    return {
        "evidence_count": "N/A (ROMA integrated)",
        "verified_count": "N/A (ROMA integrated)",
        "explanation": result.get("reasoning", "ROMA task execution completed"),
        "final_report": result.get("answer", str(result)),
        "roma_metadata": {
            "execution_id": result.get("execution_id"),
            "task_tree": result.get("task_tree")
        }
    }
