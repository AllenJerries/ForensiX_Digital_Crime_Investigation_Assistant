import json
import requests

def is_ollama_online():
    try:
        # Fast health check to prevent long timeout delays when offline
        res = requests.get("http://localhost:11434", timeout=1.5)
        return res.status_code == 200
    except Exception:
        return False

def analyze_with_ollama(text, entities, crime_result, risk):
    if not text.strip():
        return fallback_ai_note(text, entities, crime_result, risk)

    if not is_ollama_online():
        return fallback_ai_note(text, entities, crime_result, risk)

    prompt = f"""
You are an AI digital crime investigation assistant and cyber forensics analyst.
The input is OCR text from screenshots/chats. OCR may contain spelling errors and missing words.

Tasks:
1. Correct obvious OCR mistakes mentally.
2. Identify true human names and ignore UI words like Save, Today, Inbox, Send, Contact.
3. Identify emails if visible or likely from OCR fragments. Do not invent emails if not present.
4. Detect crime type: EXTORTION, PHISHING, FINANCIAL FRAUD, HARASSMENT, or UNDER INVESTIGATION.
5. Suggest missed suspicious keywords/indicators (e.g. blackmail, extortion, harassment, coercion, data exposure, psychological pressure).
6. Generate investigation observations, threat level, motive, suspect profile, and priority actions.

Return ONLY valid JSON with exactly these keys:
{{
  "clean_persons": [],
  "clean_emails": [],
  "possible_crime_type": "",
  "ai_confidence": "HIGH/MEDIUM/LOW",
  "victim_risk": "CRITICAL/HIGH/MEDIUM/LOW",
  "threat_severity": "CRITICAL/HIGH/MEDIUM/LOW",
  "suspect_behaviour": "",
  "possible_motive": "",
  "urgency_level": "IMMEDIATE/HIGH/MEDIUM/LOW",
  "missed_keywords": [],
  "ai_suggested_keywords": [],
  "missed_indicators": [],
  "suspect_profile": "",
  "victim_risk_note": "",
  "investigation_notes": [],
  "recommended_actions": [],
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
                timeout=12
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
        "victim_risk": str(data.get("victim_risk", "MEDIUM")),
        "threat_severity": str(data.get("threat_severity", "MEDIUM")),
        "suspect_behaviour": str(data.get("suspect_behaviour", "Hostile and demanding.")),
        "possible_motive": str(data.get("possible_motive", "Financial extortion.")),
        "urgency_level": str(data.get("urgency_level", "HIGH")),
        "missed_keywords": ensure_list(data.get("missed_keywords", [])),
        "ai_suggested_keywords": ensure_list(data.get("ai_suggested_keywords", [])),
        "missed_indicators": ensure_list(data.get("missed_indicators", [])),
        "suspect_profile": str(data.get("suspect_profile", "Not enough information.")),
        "victim_risk_note": str(data.get("victim_risk_note", "Manual verification required.")),
        "investigation_notes": ensure_list(data.get("investigation_notes", [])),
        "recommended_actions": ensure_list(data.get("recommended_actions", [])),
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
    
    # Keyword Discovery Engine logic (Rule 7)
    missed = []
    suggested_kw = []
    for word in ["blackmail", "extortion", "leak", "private", "payment", "warning", "ignore", "coercion", "harassment", "data exposure", "psychological pressure"]:
        if word in lower:
            if word not in entities.get("suspicious_keywords", []):
                missed.append(word)
            suggested_kw.append(word)
            
    # Default suggested keywords if none found
    if not suggested_kw:
        suggested_kw = ["blackmail", "extortion", "harassment", "coercion", "data exposure", "psychological pressure"]

    # Deduce severity / motives rule-based
    threat_level = risk.get("level", "LOW")
    urgency = "IMMEDIATE" if threat_level in ["CRITICAL", "HIGH"] else "HIGH" if threat_level == "MEDIUM" else "LOW"
    motive = "Financial extortion / cyber harassment" if "money" in lower or entities.get("money") else "Coercion / reputational threat"
    behaviour = "Hostile pressure tactics and threats of exposure" if "leak" in lower else "Demanding immediate actions"

    return {
        "clean_persons": entities.get("persons", []),
        "clean_emails": entities.get("emails", []),
        "possible_crime_type": crime_result.get("crime_type", "UNDER INVESTIGATION"),
        "ai_confidence": crime_result.get("confidence", "LOW"),
        "victim_risk": threat_level,
        "threat_severity": threat_level,
        "suspect_behaviour": behaviour,
        "possible_motive": motive,
        "urgency_level": urgency,
        "missed_keywords": missed,
        "ai_suggested_keywords": suggested_kw,
        "missed_indicators": missed,
        "suspect_profile": "Unknown suspect. Available identifiers: " + ", ".join(entities.get("phones", []) + entities.get("emails", [])),
        "victim_risk_note": f"Risk level is {risk.get('level')} with score {risk.get('score')}/100.",
        "investigation_notes": [
            "Verify extracted phone numbers and payment references.",
            "Preserve the original screenshot as digital evidence.",
            "If email is missing, crop and re-upload the email section separately.",
            "OCR may miss small text, low-contrast text, or compressed screenshot regions."
        ],
        "recommended_actions": [
            "Immediate Cyber Crime Portal Complaint",
            "Dispute UPI transfers with financial institution",
            "Preserve evidence file headers and source metadata",
            "Restrict social media profile privacy settings"
        ],
        "ocr_quality_note": "Ollama offline or response failed. Fallback rule-based forensic notes generated."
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
