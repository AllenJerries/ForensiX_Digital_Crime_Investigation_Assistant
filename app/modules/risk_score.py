def calculate_risk_score(entities, crime_result=None):
    score = 0
    reasons = []

    if entities.get("phones"):
        score += 20
        reasons.append("Phone number detected")

    if entities.get("emails"):
        score += 10
        reasons.append("Email address detected")

    if entities.get("money"):
        score += 25
        reasons.append("Money demand or transaction amount detected")

    if entities.get("urls"):
        score += 10
        reasons.append("URL/link detected")

    keyword_count = len(entities.get("suspicious_keywords", []))
    if keyword_count > 0:
        added = min(keyword_count * 5, 35)
        score += added
        reasons.append(f"{keyword_count} suspicious keyword(s) detected")

    if crime_result and crime_result.get("crime_type") in ["EXTORTION", "PHISHING", "FINANCIAL FRAUD"]:
        score += 10
        reasons.append(f"Crime pattern detected: {crime_result.get('crime_type')}")

    score = min(score, 100)

    if score >= 80:
        level = "CRITICAL"
    elif score >= 60:
        level = "HIGH"
    elif score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    note_parts = []
    if not entities.get("emails"):
        note_parts.append("Email not detected. OCR may not have read the email text clearly; crop the email area and re-upload if needed.")
    if not entities.get("dates"):
        note_parts.append("Full date not detected. Chat screenshots often contain relative timestamps like Today/Yesterday.")

    return {
        "score": score,
        "level": level,
        "reasons": reasons,
        "note": " ".join(note_parts)
    }
