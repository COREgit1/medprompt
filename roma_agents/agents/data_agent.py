import requests
from urllib.parse import quote

def run(query: str, patient_data: dict):
    q = quote(query)
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=8&term={q}"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    ids = r.json().get("esearchresult", {}).get("idlist", [])
    papers = []
    for pid in ids:
        fetch = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pid}&retmode=xml"
        fr = requests.get(fetch, timeout=15)
        if fr.ok:
            papers.append({"id": pid, "raw": fr.text})
    return {"evidence_data": papers}
