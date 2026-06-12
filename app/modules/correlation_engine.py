def run_correlation_analysis(evidence_results):
    """
    Analyzes list of evidence files to find shared entities (phones, emails, locations, dates, money, etc.)
    Returns a dictionary with:
      - 'correlations': list of dicts with keys: 'entity_type', 'value', 'files', 'strength'
      - 'correlation_score': int (0-100)
      - 'linked_evidence_count': int
      - 'strongest_link': str
    """
    if len(evidence_results) < 2:
        return {
            "correlations": [],
            "correlation_score": 0,
            "linked_evidence_count": 0,
            "strongest_link": "N/A (Requires at least 2 evidence files to correlate)"
        }

    # Map entity list keys to readable labels
    type_labels = {
        "phones": "Phone Number",
        "emails": "Email Address",
        "urls": "URL Link",
        "money": "Money Demand",
        "dates": "Date Indicator",
        "suspicious_keywords": "Threat/Suspicious Keyword",
        "locations": "Location",
        "persons": "Person Name",
        "organizations": "Organization"
    }

    # Gather all entity occurrences
    occurrences = {} # structure: { (entity_type, val_lower): { "display_val": val, "files": set() } }

    for result in evidence_results:
        filename = result.get("filename", "Unknown File")
        entities = result.get("entities", {})
        
        for entity_type, values in entities.items():
            if not isinstance(values, list):
                continue
            for val in values:
                if not val or not str(val).strip():
                    continue
                key = (entity_type, str(val).strip().lower())
                if key not in occurrences:
                    occurrences[key] = {
                        "display_val": str(val).strip(),
                        "files": set()
                    }
                occurrences[key]["files"].add(filename)

    # Filter out entities found in more than 1 file
    correlations = []
    for (entity_type, val_lower), info in occurrences.items():
        files_found = list(info["files"])
        if len(files_found) > 1:
            # Determine strength
            # High-value unique identifiers: phones, emails, usernames, bank accounts
            if entity_type in ["phones", "emails", "urls"]:
                strength = "HIGH" if len(files_found) >= 3 else "MEDIUM"
            elif entity_type in ["persons", "money", "locations"]:
                strength = "MEDIUM"
            else:
                strength = "LOW"

            correlations.append({
                "entity_type": type_labels.get(entity_type, entity_type.title()),
                "value": info["display_val"],
                "files": sorted(files_found),
                "strength": strength,
                "file_count": len(files_found)
            })

    # Sort correlations by file count (descending) and strength (HIGH -> MEDIUM -> LOW)
    strength_map = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
    correlations.sort(key=lambda x: (x["file_count"], strength_map.get(x["strength"], 0)), reverse=True)

    # Calculate global score
    score = 0
    high_count = sum(1 for c in correlations if c["strength"] == "HIGH")
    med_count = sum(1 for c in correlations if c["strength"] == "MEDIUM")
    low_count = sum(1 for c in correlations if c["strength"] == "LOW")

    score += high_count * 30
    score += med_count * 15
    score += low_count * 5
    score = min(score, 100)

    # Strongest link description
    if correlations:
        top = correlations[0]
        strongest_link = f"{top['entity_type']} '{top['value']}' found in {len(top['files'])} sources: {', '.join(top['files'])}"
    else:
        strongest_link = "No common parameters identified across evidence sources."

    return {
        "correlations": correlations,
        "correlation_score": score,
        "linked_evidence_count": len(correlations),
        "strongest_link": strongest_link
    }
