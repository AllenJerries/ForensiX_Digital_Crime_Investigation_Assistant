import json
import requests


def analyze_with_ollama(text, entities, crime_result, risk):
    if not text.strip():
        return fallback_ai_note(text, entities, crime_result, risk)

    prompt = f"""
You are an AI digital crime investigation assistant.
The input is OCR text from screenshots/chats. OCR may contain spelling errors and missing words.

Tasks:
1. Correct obvious OCR mistakes mentally.
2. Identify true human names and ignore UI words like Save, Today, Inbox, Send, Contact.
3. Identify emails if visible or likely from OCR fragments. Do not invent emails if not present.
4. Detect crime type: EXTORTION, PHISHING, FINANCIAL FRAUD, HARASSMENT, or UNDER INVESTIGATION.
5. Suggest missed suspicious keywords.
6. Add notes about missing/unclear evidence.

Return ONLY valid JSON with exactly these keys:
{{
  "clean_persons": [],
  "clean_emails": [],
  "possible_crime_type": "",
  "ai_confidence": "",
  "missed_keywords": [],
  "suspect_profile": "",
  "victim_risk_note": "",
  "investigation_notes": [],
  "ocr_quality_note": ""
}}

Evidence text:
{text[:6000]}

Regex entities:
{json.dumps(entities, indent=2)}

Rule crime:
{json.dumps(crime_result, indent=2)}

Risk:
{json.dumps(risk, indent=2)}
"""

    for model in ["qwen2.5:3b", "qwen2.5-coder:7b", "llama3.2:3b", "llama3.1:8b"]:
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=60
            )
            if response.status_code == 200:
                raw = response.json().get("response", "").strip()
                parsed = parse_ai_json(raw)
                if parsed:
                    return parsed
        except Exception:
            continue

    return fallback_ai_note(text, entities, crime_result, risk)


def parse_ai_json(raw):
    try:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start >= 0 and end > start:
            data = json.loads(raw[start:end])
            return normalize_ai_result(data)
    except Exception:
        return None
    return None


def normalize_ai_result(data):
    return {
        "clean_persons": ensure_list(data.get("clean_persons", [])),
        "clean_emails": ensure_list(data.get("clean_emails", [])),
        "possible_crime_type": str(data.get("possible_crime_type", "UNDER INVESTIGATION")),
        "ai_confidence": str(data.get("ai_confidence", "LOW")),
        "missed_keywords": ensure_list(data.get("missed_keywords", [])),
        "suspect_profile": str(data.get("suspect_profile", "Not enough information.")),
        "victim_risk_note": str(data.get("victim_risk_note", "Manual verification required.")),
        "investigation_notes": ensure_list(data.get("investigation_notes", [])),
        "ocr_quality_note": str(data.get("ocr_quality_note", "OCR quality requires manual review."))
    }


def ensure_list(value):
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    if value:
        return [str(value)]
    return []


def fallback_ai_note(text, entities, crime_result, risk):
    lower = text.lower()
    missed = []
    for word in ["blackmail", "extortion", "leak", "private", "payment", "warning", "ignore"]:
        if word in lower and word not in entities.get("suspicious_keywords", []):
            missed.append(word)

    return {
        "clean_persons": entities.get("persons", []),
        "clean_emails": entities.get("emails", []),
        "possible_crime_type": crime_result.get("crime_type", "UNDER INVESTIGATION"),
        "ai_confidence": crime_result.get("confidence", "LOW"),
        "missed_keywords": missed,
        "suspect_profile": "Unknown suspect. Available identifiers: " + ", ".join(entities.get("phones", []) + entities.get("emails", [])),
        "victim_risk_note": f"Risk level is {risk.get('level')} with score {risk.get('score')}/100.",
        "investigation_notes": [
            "Verify extracted phone numbers and payment references.",
            "Preserve the original screenshot as evidence.",
            "If email is missing, crop and re-upload the email section separately.",
            "OCR may miss small text, low-contrast text, or compressed screenshot regions."
        ],
        "ocr_quality_note": "Ollama unavailable or response failed. Fallback rule-based notes generated."
    }


def merge_ai_entities(entities, ai_result):
    merged = dict(entities)

    # AI cleans persons better than regex.
    if ai_result.get("clean_persons"):
        merged["persons"] = sorted(set(ai_result["clean_persons"]))

    # Use AI emails only if it returns something email-like.
    ai_emails = [
        e for e in ai_result.get("clean_emails", [])
        if "@" in e and "." in e
    ]
    if ai_emails:
        merged["emails"] = sorted(set(merged.get("emails", []) + ai_emails))

    # Add missed keywords.
    missed = ai_result.get("missed_keywords", [])
    merged["suspicious_keywords"] = sorted(
        set(merged.get("suspicious_keywords", []) + missed)
    )

    return merged
