#!/usr/bin/env bash
export PYTHONUNBUFFERED=1
export USE_ROMA=true
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
