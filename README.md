# MedPrompt — ROMA + Dobby-70B Medical Reasoning Demo

A medical diagnostic assistant using ROMA meta-agent framework, Dobby-70B LLM, and PubMed evidence to generate clinical reports through recursive task decomposition.

## Features

- **Four specialized medical agents**:
  - **DataAgent**: Fetches clinical evidence from PubMed
  - **VerifyAgent**: Filters and scores evidence based on guideline quality
  - **ExplainAgent**: Uses Dobby-70B for medical reasoning
  - **ReportAgent**: Formats output into FHIR-like diagnostic reports

- **ROMA Integration**: Configurable orchestrator with fallback support
- **SQLite Database**: Stores case history for auditing
- **REST API**: FastAPI endpoints for clinical assessments

## Setup

1. Copy `.env.example` to `.env` and configure:
   ```bash
   DOBBY_API_URL=https://api.your-dobby-endpoint/v1
   DOBBY_API_KEY=your_api_key_here
   DB_PATH=./medprompt.db
   PORT=5000
   USE_ROMA=false
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 5000
   ```

## API Endpoints

### Health Check
```bash
GET /health
```

### Assess Patient
```bash
POST /api/v1/assess
Content-Type: application/json

{
  "patient_data": {
    "age": 43,
    "sex": "M",
    "symptoms": "persistent cough, night sweats, mild fever for 3 weeks",
    "lab_results": {"CRP": 12.5, "WBC": 9.8}
  },
  "query": "chronic cough fever differential diagnosis"
}
```

## Sample Usage

See `sample/sample_patient.json` for an example patient case.

## Architecture

```
DataAgent (PubMed Search)
    ↓
 VerifyAgent (Evidence Scoring)
    ↓
ExplainAgent (Dobby-70B Reasoning)
    ↓
ReportAgent (FHIR-like Output)
```

## Notes

- This is a demo/research tool - **DO NOT use in production without human clinical oversight**
- All patient data is ephemeral and stored locally in SQLite
- Uses public PubMed API and your Dobby-70B endpoint
- No OpenAI or external proprietary LLMs required

## Project Structure

```
├── app/
│   ├── main.py               # FastAPI application
│   ├── dobby_client.py       # Dobby-70B API client
│   ├── orchestrator.py       # Agent orchestration
│   └── sqlite_store.py       # Database operations
├── roma_agents/
│   ├── agents/               # Agent implementations
│   └── configs/              # ROMA YAML configurations
├── sample/                   # Sample patient data
├── static/                   # Web interface
├── requirements.txt          # Python dependencies
└── test_pipeline.py          # Test script
```

