#!/usr/bin/env python3
import json

sample_request = {
    "patient_data": {
        "age": 43,
        "sex": "M",
        "symptoms": "persistent cough, night sweats, mild fever for 3 weeks",
        "lab_results": {"CRP": 12.5, "WBC": 9.8}
    },
    "query": "chronic cough fever differential diagnosis"
}

print("Sample request for testing:")
print(json.dumps(sample_request, indent=2))
print("\nTo test, run:")
print("curl -X POST http://localhost:5000/api/v1/assess \\")
print("  -H 'Content-Type: application/json' \\")
print(f"  -d '{json.dumps(sample_request)}'")
print("\nNote: Ensure DOBBY_API_URL and DOBBY_API_KEY are set in .env file")
