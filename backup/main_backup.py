import os
import sys
import json
import pandas as pd
import streamlit as st
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.append(PROJECT_ROOT)

from app.modules.text_extractor import extract_text_from_file
from app.modules.entity_extractor import extract_entities
from app.modules.timeline_builder import build_timeline
from app.modules.crime_classifier import classify_crime
from app.modules.risk_score import calculate_risk_score
from app.modules.ai_investigator import analyze_with_ollama, merge_ai_entities
from app.modules.summarizer import generate_case_summary
from app.modules.graph_builder import build_network_html
from app.modules.report_generator import generate_pdf_report
from app.utils.helpers import save_uploaded_file, safe_join_text

st.set_page_config(
    page_title="ForensiX V2 Investigation Assistant",
    page_icon="🕵️",
    layout="wide"
)

st.title("🕵️ ForensiX V2 – AI-Powered Digital Crime Investigation Assistant")
st.caption("Screenshot evidence → OCR → entities → AI cleanup → crime classification → risk score → report")

with st.sidebar:
    st.header("Case Details")
    case_id = st.text_input("Case ID", value=f"CASE-{datetime.now().strftime('%Y%m%d-%H%M')}")
    officer_name = st.text_input("Investigator Name", value="Investigation Officer")
    case_type = st.selectbox(
        "Case Type",
        ["Cyber Fraud", "Blackmail", "Online Harassment", "Financial Scam", "Phishing", "Extortion", "General Investigation"]
    )
    use_ollama = st.checkbox("Use Ollama AI Analysis", value=True)
    st.markdown("---")
    st.info("For demo use only. Do not upload real sensitive evidence.")

uploaded_files = st.file_uploader(
    "Upload Evidence Files",
    type=["pdf", "txt", "csv", "png", "jpg", "jpeg"],
    accept_multiple_files=True
)

manual_notes = st.text_area(
    "Optional Manual Case Notes",
    height=120,
    placeholder="Paste complaint text, chat lines, OCR corrections, or investigation observations..."
)

if st.button("🔍 Analyze Evidence", type="primary"):
    if not uploaded_files and not manual_notes.strip():
        st.warning("Upload at least one evidence file or enter manual notes.")
        st.stop()

    evidence_results = []
    all_text_parts = []

    with st.spinner("Extracting evidence text..."):
        for file in uploaded_files:
            saved_path = save_uploaded_file(file, os.path.join(PROJECT_ROOT, "uploads"))
            extracted_text = extract_text_from_file(saved_path)
            evidence_results.append({
                "filename": file.name,
                "path": saved_path,
                "text": extracted_text
            })
            all_text_parts.append(f"\n--- Evidence File: {file.name} ---\n{extracted_text}")

        if manual_notes.strip():
            all_text_parts.append(f"\n--- Manual Notes ---\n{manual_notes.strip()}")

    combined_text = safe_join_text(all_text_parts)

    entities = extract_entities(combined_text)
    timeline = build_timeline(combined_text)
    crime_result = classify_crime(combined_text, entities)
    risk = calculate_risk_score(entities, crime_result)

    ai_result = None
    if use_ollama:
        with st.spinner("Running Ollama AI investigator..."):
            ai_result = analyze_with_ollama(combined_text, entities, crime_result, risk)
            entities = merge_ai_entities(entities, ai_result)
            crime_result = classify_crime(combined_text, entities)
            risk = calculate_risk_score(entities, crime_result)
    else:
        ai_result = analyze_with_ollama("", entities, crime_result, risk)

    summary = generate_case_summary(
        combined_text,
        entities,
        timeline,
        crime_result=crime_result,
        risk=risk,
        ai_result=ai_result
    )

    st.session_state["analysis"] = {
        "case_id": case_id,
        "officer_name": officer_name,
        "case_type": case_type,
        "evidence_results": evidence_results,
        "combined_text": combined_text,
        "entities": entities,
        "timeline": timeline,
        "crime_result": crime_result,
        "risk": risk,
        "ai_result": ai_result,
        "summary": summary
    }

if "analysis" in st.session_state:
    data = st.session_state["analysis"]
    entities = data["entities"]
    risk = data["risk"]
    crime = data["crime_result"]
    ai = data["ai_result"]

    st.success("Analysis completed.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Risk Score", f"{risk['score']}/100")
    c2.metric("Risk Level", risk["level"])
    c3.metric("Crime Pattern", crime["crime_type"])
    c4.metric("Confidence", crime["confidence"])

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "📄 Extracted Text",
        "🧠 Entities",
        "🕒 Timeline",
        "🕸️ Network Graph",
        "🚨 Risk Analysis",
        "🤖 AI Investigator",
        "📝 Case Summary",
        "📤 Report"
    ])

    with tab1:
        st.subheader("Extracted Evidence Text")
        st.text_area("Combined Text", data["combined_text"], height=500)
        st.warning("Note: OCR may miss small text such as email addresses. Crop and re-upload important sections if detection fails.")

    with tab2:
        st.subheader("Extracted Entities")
        col1, col2, col3 = st.columns(3)
        sections = [
            ("Phone Numbers", "phones"),
            ("Emails", "emails"),
            ("URLs", "urls"),
            ("Money Amounts", "money"),
            ("Dates", "dates"),
            ("Suspicious Keywords", "suspicious_keywords"),
            ("Names / Persons", "persons"),
            ("Locations", "locations"),
            ("Organizations", "organizations"),
        ]

        for i, (title, key) in enumerate(sections):
            with [col1, col2, col3][i % 3]:
                st.markdown(f"### {title}")
                values = entities.get(key, [])
                if values:
                    for item in values:
                        st.write(f"- {item}")
                else:
                    st.caption("No items found")

        st.download_button(
            "Download Entities JSON",
            data=json.dumps(entities, indent=2),
            file_name=f"{data['case_id']}_entities.json",
            mime="application/json"
        )

    with tab3:
        st.subheader("Generated Case Timeline")
        if data["timeline"]:
            st.dataframe(pd.DataFrame(data["timeline"]), use_container_width=True)
        else:
            st.info("No timeline events found. Try cropped chat screenshots or manual notes.")

    with tab4:
        st.subheader("Evidence Relationship Graph")
        html_path = build_network_html(
            entities,
            os.path.join(PROJECT_ROOT, "outputs"),
            data["case_id"],
            crime_result=crime
        )
        with open(html_path, "r", encoding="utf-8") as f:
            st.components.v1.html(f.read(), height=650, scrolling=True)

    with tab5:
        st.subheader("🚨 Risk Analysis")
        st.metric("Risk Score", f"{risk['score']}/100")
        st.metric("Risk Level", risk["level"])

        st.markdown("### Detection Reasons")
        for reason in risk["reasons"]:
            st.write(f"✅ {reason}")

        if risk.get("note"):
            st.warning(risk["note"])

        st.markdown("### Crime Classification")
        st.write(f"**Crime Type:** {crime['crime_type']}")
        st.write(f"**Confidence:** {crime['confidence']}")
        st.write(f"**Reason:** {crime['explanation']}")

    with tab6:
        st.subheader("🤖 AI Investigator")
        st.write(f"**Possible Crime Type:** {ai.get('possible_crime_type')}")
        st.write(f"**AI Confidence:** {ai.get('ai_confidence')}")
        st.write(f"**Suspect Profile:** {ai.get('suspect_profile')}")
        st.write(f"**Victim Risk Note:** {ai.get('victim_risk_note')}")
        st.write(f"**OCR Quality Note:** {ai.get('ocr_quality_note')}")

        st.markdown("### AI-Cleaned Entities")
        st.write(f"Persons: {', '.join(ai.get('clean_persons', [])) if ai.get('clean_persons') else 'None'}")
        st.write(f"Emails: {', '.join(ai.get('clean_emails', [])) if ai.get('clean_emails') else 'None'}")

        st.markdown("### Possible Missed Keywords")
        missed = ai.get("missed_keywords", [])
        if missed:
            for word in missed:
                st.write(f"- {word}")
        else:
            st.caption("No additional missed keywords suggested.")

        st.markdown("### Investigation Notes")
        for note in ai.get("investigation_notes", []):
            st.write(f"✅ {note}")

    with tab7:
        st.subheader("Investigation Summary")
        st.markdown(data["summary"])

    with tab8:
        st.subheader("Export Investigation Report")
        if st.button("Generate PDF Report"):
            report_path = generate_pdf_report(
                case_id=data["case_id"],
                officer_name=data["officer_name"],
                case_type=data["case_type"],
                summary=data["summary"],
                entities=entities,
                timeline=data["timeline"],
                risk=risk,
                crime_result=crime,
                output_dir=os.path.join(PROJECT_ROOT, "reports")
            )

            with open(report_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF Report",
                    data=f,
                    file_name=os.path.basename(report_path),
                    mime="application/pdf"
                )

            st.success(f"Report generated: {report_path}")

else:
    st.markdown("""
    ## What this system does
 
    1. Upload screenshots, images, PDFs, TXT chat exports, or CSV logs.
    2. Extract readable text using OCR/PDF parsing.
    3. Detect phone numbers, emails, money references, suspicious words, dates, locations, and persons.
    4. Use Ollama to clean noisy OCR output and add investigation notes.
    5. Classify the likely crime pattern.
    6. Generate a risk score and final PDF report.

    ### Best demo file
    Use `sample_evidence/sample_chat.txt` first, then test screenshots.
    """)
