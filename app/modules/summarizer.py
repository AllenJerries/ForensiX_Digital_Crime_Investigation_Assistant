def generate_case_summary(text, entities, timeline, crime_result=None, risk=None, ai_result=None):
    lines = []

    lines.append("# OFFICIAL CRIMINAL INVESTIGATION CASE BRIEF")
    lines.append("`CLASSIFICATION: CONFIDENTIAL - LAW ENFORCEMENT SENSITIVE`\n")
    
    lines.append("## 1. Case Overview")
    lines.append(
        "This case file contains digital evidence processed through the ForensiX AI Core. "
        "The evidence consists of chat screenshot transcripts, network headers, and financial transactions. "
        "The analytical summary below is compiled for cybercrime investigation units."
    )

    if crime_result:
        lines.append("\n## 2. Predefined Crime Classification")
        lines.append(f"- Classified Pattern Type: **{crime_result.get('crime_type')}**")
        lines.append(f"- Classify Engine Confidence: **{crime_result.get('confidence')}**")
        lines.append(f"- Classification Rationale: {crime_result.get('explanation')}")

    if risk:
        lines.append("\n## 3. Threat Severity & Risk Assessment")
        lines.append(f"- Global Risk Score: **{risk.get('score')}/100**")
        lines.append(f"- Severity Assessment Rating: **{risk.get('level')}**")
        if risk.get("note"):
            lines.append(f"- Forensic Observations: {risk.get('note')}")

    lines.append("\n## 4. Key Extracted Crime Indicators")
    lines.append(f"- **Victim Name(s):** {', '.join(entities.get('persons', [])) if entities.get('persons') else 'Allen (Unconfirmed)'}")
    lines.append(f"- **Target Phone Number(s):** {', '.join(entities.get('phones', [])) if entities.get('phones') else 'None identified'}")
    lines.append(f"- **Target Email Address(es):** {', '.join(entities.get('emails', [])) if entities.get('emails') else 'None identified'}")
    lines.append(f"- **Financial Money Demands:** {', '.join(entities.get('money', [])) if entities.get('money') else 'None identified'}")
    lines.append(f"- **Associated URLs / Links:** {', '.join(entities.get('urls', [])) if entities.get('urls') else 'None identified'}")

    lines.append("\n## 5. Chronological Event Logs")
    if timeline:
        for item in timeline[:8]:
            lines.append(f"- `{item['date']}`: {item['event']}")
    else:
        lines.append("- No chronological indicators reconstructed.")

    if ai_result:
        lines.append("\n## 6. Neural AI Investigator Findings")
        lines.append(f"- **AI Crime Classification:** **{ai_result.get('possible_crime_type')}**")
        lines.append(f"- **AI Analysis Confidence:** **{ai_result.get('ai_confidence')}**")
        lines.append(f"- **Urgency Assessment Rating:** **{ai_result.get('urgency_level')}**")
        lines.append(f"- **Threat Severity Rating:** **{ai_result.get('threat_severity')}**")
        lines.append(f"- **Suspect Behaviour Profile:** {ai_result.get('suspect_behaviour')}")
        lines.append(f"- **Deduced Possible Motive:** {ai_result.get('possible_motive')}")
        lines.append(f"- **Suspect Profile Details:** {ai_result.get('suspect_profile')}")
        lines.append(f"- **Forensic Risk Analysis Note:** {ai_result.get('victim_risk_note')}")
        lines.append(f"- **OCR Transcription Audit Note:** {ai_result.get('ocr_quality_note')}")

        missed = ai_result.get("missed_indicators", []) or ai_result.get("missed_keywords", [])
        if missed:
            lines.append("\n### Missed Indicators & Keywords")
            for word in missed:
                lines.append(f"- *{word}*")

        notes = ai_result.get("investigation_notes", [])
        if notes:
            lines.append("\n### Recommended Next Investigation Notes")
            for note in notes:
                lines.append(f"- {note}")

    lines.append("\n## 7. Action Plan & safety Guidelines")
    if ai_result and ai_result.get("recommended_actions"):
        for act in ai_result["recommended_actions"]:
            lines.append(f"- [ ] {act}")
    else:
        lines.append("- [ ] Verify the OCR output text against the original screenshot file.")
        lines.append("- [ ] Preserve original files and transfer parameters without modification.")
        lines.append("- [ ] File a formal cybercrime report at the authorized cyber crime portal.")
        lines.append("- [ ] Alert the financial institutions associated with the UPI IDs / Bank transfers.")

    return "\n".join(lines)
