def run(evidence_data):
    verified = []
    for doc in evidence_data:
        txt = (doc.get("raw") or "").lower()
        score = 0
        if "guideline" in txt: score += 1
        if "world health organization" in txt or "who.int" in txt: score += 1
        verified.append({"id": doc.get("id"), "score": score, "raw": doc.get("raw")})
    verified = sorted(verified, key=lambda x: x["score"], reverse=True)
    return {"verified_context": verified[:5]}
