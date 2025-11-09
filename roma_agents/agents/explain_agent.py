from app.dobby_client import DobbyClient
import json

llm = DobbyClient()

def run(patient_data, verified_context):
    evidence_texts = []
    for v in verified_context:
        snippet = v.get("raw", "")[:1000]
        evidence_texts.append(f"ID:{v.get('id')} score:{v.get('score')}\n{snippet}")
    prompt = f"""
You are a medical reasoning assistant helping clinicians analyze patient cases. You will be given:
1) Patient data
2) Medical evidence snippets from PubMed, WHO, and clinical guidelines

Your task: Provide 3 possible differential diagnoses with confidence percentages, reasoning for each, recommended tests, and immediate management steps.

Generate a JSON object with these fields:
- diagnosis_suggestions: array of exactly 3 objects, each with:
  * name: specific diagnosis name
  * confidence_percent: your confidence level (0-100)
  * rationale: brief clinical reasoning (2-3 sentences, written for healthcare providers to understand easily)
- recommended_next_tests: array of specific diagnostic tests needed to confirm/rule out the differentials
- immediate_actions: array of immediate management steps or interventions
- citations: array of evidence reference IDs used
- reasoning_trace: array of numbered clinical reasoning steps explaining your differential diagnosis process

Patient Data:
{json.dumps(patient_data, indent=2)}

Medical Evidence:
{"".join(evidence_texts)}

IMPORTANT: Always provide exactly 3 differential diagnoses ranked by confidence. Write all text in clear, professional medical language that is easy to understand. Return only valid JSON.
"""
    messages = [
        {"role": "system", "content": "You are a medical AI that outputs ONLY valid JSON. No explanations, no markdown, no code blocks. Just pure JSON."},
        {"role": "user", "content": prompt}
    ]
    resp = llm.chat(messages, max_tokens=1500, temperature=0.15)
    
    resp_cleaned = resp.strip()
    if "```json" in resp_cleaned:
        resp_cleaned = resp_cleaned.split("```json")[1].split("```")[0].strip()
    elif "```" in resp_cleaned:
        resp_cleaned = resp_cleaned.split("```")[1].split("```")[0].strip()
    
    if "{" in resp_cleaned:
        resp_cleaned = resp_cleaned[resp_cleaned.index("{"):]
    
    try:
        parsed = json.loads(resp_cleaned)
    except Exception as e:
        parsed = {"raw": resp}
    return {"explanation": parsed}
