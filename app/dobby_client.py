import os
import requests
from typing import List, Dict

DOBBY_API_URL = os.getenv("DOBBY_API_URL")
DOBBY_API_KEY = os.getenv("DOBBY_API_KEY")

class DobbyClient:
    def __init__(self, base_url=None, api_key=None):
        self.base_url = base_url or DOBBY_API_URL
        self.api_key = api_key or DOBBY_API_KEY
        if not self.base_url or not self.api_key:
            raise RuntimeError("DOBBY_API_URL and DOBBY_API_KEY must be set in environment")

    def chat(self, messages: List[Dict], max_tokens: int = 1024, temperature: float = 0.2):
        base = self.base_url or ""
        url = f"{base.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "accounts/sentientfoundation/models/dobby-unhinged-llama-3-3-70b-new",
            "messages": messages, 
            "max_tokens": max_tokens, 
            "temperature": temperature
        }
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        r.raise_for_status()
        j = r.json()
        if "choices" in j and len(j["choices"]) > 0:
            msg = j["choices"][0].get("message") or j["choices"][0].get("text")
            if isinstance(msg, dict):
                return msg.get("content", "")
            return msg
        return j.get("output_text") or str(j)
