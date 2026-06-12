def classify_crime(text, entities):
    lower = text.lower()

    has_money = bool(entities.get("money"))
    has_phone = bool(entities.get("phones"))
    has_url = bool(entities.get("urls"))

    extortion_signals = ["leak", "photos", "family", "friends", "blackmail", "warning", "private"]
    fraud_signals = ["account", "bank", "transfer", "amount", "money", "payment"]
    phishing_signals = ["otp", "password", "login", "verify", "link", "click"]
    harassment_signals = ["threat", "abuse", "kill", "harm", "harass"]

    extortion_score = sum(1 for word in extortion_signals if word in lower)
    fraud_score = sum(1 for word in fraud_signals if word in lower)
    phishing_score = sum(1 for word in phishing_signals if word in lower)
    harassment_score = sum(1 for word in harassment_signals if word in lower)

    if extortion_score >= 2 and has_money:
        return {
            "crime_type": "EXTORTION",
            "confidence": "HIGH",
            "explanation": "Money demand and threat/leak-related language were detected."
        }

    if phishing_score >= 2 or (has_url and ("password" in lower or "otp" in lower)):
        return {
            "crime_type": "PHISHING",
            "confidence": "HIGH",
            "explanation": "Credential/OTP/link-based suspicious language was detected."
        }

    if fraud_score >= 2 and (has_money or has_phone):
        return {
            "crime_type": "FINANCIAL FRAUD",
            "confidence": "MEDIUM",
            "explanation": "Financial transaction indicators were detected."
        }

    if harassment_score >= 1:
        return {
            "crime_type": "HARASSMENT / THREAT",
            "confidence": "MEDIUM",
            "explanation": "Threat or harassment-related language was detected."
        }

    return {
        "crime_type": "UNDER INVESTIGATION",
        "confidence": "LOW",
        "explanation": "No strong predefined crime pattern was confidently detected."
    }
