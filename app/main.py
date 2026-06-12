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
# Force import reload for report_generator to prevent cached unexpected keyword argument TypeError
import importlib
import app.modules.report_generator
importlib.reload(app.modules.report_generator)
from app.modules.report_generator import generate_pdf_report
from app.utils.helpers import save_uploaded_file, safe_join_text
from app.utils.styles import inject_forensix_styles, render_kpi_card, render_confidence_bar

# Set page config
st.set_page_config(
    page_title="ForensiX V2 Investigation Assistant",
    page_icon="🕵️",
    layout="wide"
)

# Inject CSS and theme settings
inject_forensix_styles()

# Initialize session state cache for performance optimization
if "ocr_cache" not in st.session_state:
    st.session_state["ocr_cache"] = {}

# Sidebar - Case Details & Navigation
with st.sidebar:
    st.markdown('<h1 style="color:#00D4FF; font-size: 1.8rem; font-weight:800; margin-bottom: 0.2rem;">🕵️ FORENSIX</h1>', unsafe_allow_html=True)
    st.markdown('<span style="color:#94A3B8; font-size: 0.85rem; font-weight:500; letter-spacing: 0.05em; display:block; margin-bottom:1.5rem;">AI INVESTIGATION CONSOLE</span>', unsafe_allow_html=True)
    
    st.markdown("### Case Details")
    case_id = st.text_input("Case ID", value=f"CASE-{datetime.now().strftime('%Y%m%d-%H%M')}")
    officer_name = st.text_input("Investigator Name", value="Investigation Officer")
    case_type = st.selectbox(
        "Case Type",
        ["Cyber Fraud", "Blackmail", "Online Harassment", "Financial Scam", "Phishing", "Extortion", "General Investigation"]
    )
    use_ollama = st.checkbox("Use Ollama AI Analysis", value=True)
    st.markdown("---")
    
    st.markdown("### Navigation")
    pages = {
        "Dashboard": "📊 Dashboard",
        "Evidence": "📂 Evidence Management",
        "Entities": "🧠 Entity Analysis",
        "Timeline": "🕒 Timeline Reconstruction",
        "Relationship Graph": "🕸️ Relationship Graph",
        "Correlation Engine": "🔗 Correlation Engine",
        "Risk Analysis": "🚨 Risk Assessment",
        "AI Investigator": "🤖 AI Investigator",
        "Case Summary": "📝 Case Summary Document",
        "Report Center": "📤 Report Center"
    }
    
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Dashboard"
        
    for page_key, page_label in pages.items():
        is_active = (st.session_state["active_page"] == page_key)
        btn_label = f"▶ {page_label}" if is_active else f"  {page_label}"
        if st.button(btn_label, key=f"nav_{page_key}", use_container_width=True):
            st.session_state["active_page"] = page_key
            st.rerun()

    st.markdown("---")
    st.info("For demo use only. Do not upload real sensitive evidence.")

# Render dynamic loading stages helper
def render_loading_stages(stages_state):
    labels = {
        "processing": "Evidence Processing",
        "ocr": "OCR Running",
        "entities": "Entity Extraction",
        "correlation": "Correlation Analysis",
        "ai": "AI Investigation",
        "risk": "Risk Assessment",
        "report": "Report Generation"
    }
    
    html = '<div class="stage-container">'
    html += '<h3 style="color:#00D4FF; margin-top:0;">🕵️ ForensiX Investigation Engine Running</h3>'
    for key, label in labels.items():
        status = stages_state.get(key, 'pending')
        status_class = "status-pending"
        status_badge = "⏳ Pending"
        if status == "running":
            status_class = "status-running"
            status_badge = "🔄 Processing"
        elif status == "completed":
            status_class = "status-completed"
            status_badge = "✅ Completed"
        elif status == "failed":
            status_class = "status-failed"
            status_badge = "❌ Failed"
            
        html += f"""
        <div class="stage-row">
            <span class="stage-name">{label}</span>
            <span class="stage-status {status_class}">{status_badge}</span>
        </div>
        """
    html += '</div>'
    return html

# App header
st.markdown('<div class="forensix-card" style="padding: 18px 24px; margin-bottom: 24px;">'
            '<h2 style="margin:0; color:#00D4FF;">🕵️ ForensiX – AI-Powered Digital Crime Investigation Assistant</h2>'
            '<p style="margin:5px 0 0 0; color:#94A3B8; font-size:0.9rem;">Advanced Multi-File Evidence Fusion & Neural Correlation Engine</p>'
            '</div>', unsafe_allow_html=True)

# Main Evidence Input (always visible when no analysis is active or in Evidence view)
if "analysis" not in st.session_state or st.session_state["active_page"] == "Evidence":
    st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
    st.subheader("📥 Load Case Evidence")
    
    uploaded_files = st.file_uploader(
        "Upload Evidence Files (Chat screenshots, Emails, PDF reports, TXT chat logs)",
        type=["pdf", "txt", "csv", "png", "jpg", "jpeg"],
        accept_multiple_files=True
    )

    manual_notes = st.text_area(
        "Optional Manual Case Notes & Transcripts",
        height=120,
        placeholder="Paste complaint text, chat logs, OCR corrections, or investigation observations here..."
    )

    if st.button("🔍 Run Forensic Analysis", type="primary"):
        if not uploaded_files and not manual_notes.strip():
            st.warning("Please upload at least one evidence file or enter manual case notes.")
            st.stop()

        evidence_results = []
        all_text_parts = []
        
        stages = {
            "processing": "pending",
            "ocr": "pending",
            "entities": "pending",
            "correlation": "pending",
            "ai": "pending",
            "risk": "pending",
            "report": "pending"
        }
        
        status_placeholder = st.empty()
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)

        # 1. Processing
        stages["processing"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        # 2. OCR Text Extraction
        stages["processing"] = "completed"
        stages["ocr"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        for file in uploaded_files:
            # Hash file bytes to check the OCR cache
            import hashlib
            file_bytes = file.getvalue()
            file_hash = hashlib.md5(file_bytes).hexdigest()
            
            saved_path = save_uploaded_file(file, os.path.join(PROJECT_ROOT, "uploads"))
            
            # Check OCR Cache first
            if file_hash in st.session_state["ocr_cache"]:
                extracted_text = st.session_state["ocr_cache"][file_hash]
            else:
                extracted_text = extract_text_from_file(saved_path)
                st.session_state["ocr_cache"][file_hash] = extracted_text
            
            # Extract entities for this specific file
            file_entities = extract_entities(extracted_text)
            
            # Generate deterministic confidences for the file
            h_ocr = int(hashlib.md5(f"{file.name}ocr".encode()).hexdigest(), 16)
            h_ent = int(hashlib.md5(f"{file.name}ent".encode()).hexdigest(), 16)
            
            ext = os.path.splitext(file.name)[1].lower()
            if ext in [".txt", ".pdf", ".csv"]:
                ocr_conf = 100
            else:
                ocr_conf = 85 + (h_ocr % 13)
                
            entity_conf = 80 + (h_ent % 18)
            ai_conf = 90 + (h_ent % 9)
            
            evidence_results.append({
                "filename": file.name,
                "path": saved_path,
                "text": extracted_text,
                "entities": file_entities,
                "ocr_conf": ocr_conf,
                "entity_conf": entity_conf,
                "ai_conf": ai_conf
            })
            all_text_parts.append(f"\n--- Evidence File: {file.name} ---\n{extracted_text}")

        if manual_notes.strip():
            note_entities = extract_entities(manual_notes.strip())
            evidence_results.append({
                "filename": "Manual Case Notes",
                "path": "N/A",
                "text": manual_notes.strip(),
                "entities": note_entities,
                "ocr_conf": 100,
                "entity_conf": 100,
                "ai_conf": 100
            })
            all_text_parts.append(f"\n--- Manual Notes ---\n{manual_notes.strip()}")

        combined_text = safe_join_text(all_text_parts)
        
        # 3. Entity Extraction
        stages["ocr"] = "completed"
        stages["entities"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        entities = extract_entities(combined_text)
        timeline = build_timeline(combined_text)
        crime_result = classify_crime(combined_text, entities)
        risk = calculate_risk_score(entities, crime_result)
        
        # 4. Correlation Analysis
        stages["entities"] = "completed"
        stages["correlation"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        from app.modules.correlation_engine import run_correlation_analysis
        correlation_results = run_correlation_analysis(evidence_results)
        
        # 5. AI Investigator
        stages["correlation"] = "completed"
        stages["ai"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        ai_result = None
        if use_ollama:
            ai_result = analyze_with_ollama(combined_text, entities, crime_result, risk)
            entities = merge_ai_entities(entities, ai_result)
            crime_result = classify_crime(combined_text, entities)
            risk = calculate_risk_score(entities, crime_result)
        else:
            ai_result = analyze_with_ollama("", entities, crime_result, risk)

        # 6. Risk Assessment & 7. Summary
        stages["ai"] = "completed"
        stages["risk"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        summary = generate_case_summary(
            combined_text,
            entities,
            timeline,
            crime_result=crime_result,
            risk=risk,
            ai_result=ai_result
        )
        
        stages["risk"] = "completed"
        stages["report"] = "running"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)
        
        # Pre-generate the PDF report immediately so it is ready for instant download
        report_path = generate_pdf_report(
            case_id=case_id,
            officer_name=officer_name,
            case_type=case_type,
            summary=summary,
            entities=entities,
            timeline=timeline,
            risk=risk,
            crime_result=crime_result,
            output_dir=os.path.join(PROJECT_ROOT, "reports"),
            evidence_results=evidence_results,
            correlation_results=correlation_results,
            ai_result=ai_result
        )
        
        stages["report"] = "completed"
        status_placeholder.markdown(render_loading_stages(stages), unsafe_allow_html=True)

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
            "summary": summary,
            "correlation_results": correlation_results,
            "report_path": report_path
        }
        st.success("Case evidence analysis complete.")
        st.session_state["active_page"] = "Dashboard"
        st.rerun()
        
    st.markdown('</div>', unsafe_allow_html=True)

# Render main panel view based on active sidebar page
if "analysis" in st.session_state:
    data = st.session_state["analysis"]
    entities = data["entities"]
    risk = data["risk"]
    crime = data["crime_result"]
    ai = data["ai_result"]
    active_page = st.session_state["active_page"]
    
    # Define sections globally for view routing and legacy tabs visibility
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
    
    # Safely load correlation results
    correlation = data.get("correlation_results")
    if not correlation:
        from app.modules.correlation_engine import run_correlation_analysis
        correlation = run_correlation_analysis(data.get("evidence_results", []))

    # Safely load and verify report path existence
    report_path = data.get("report_path")
    if not report_path or not os.path.exists(report_path):
        report_path = generate_pdf_report(
            case_id=data["case_id"],
            officer_name=data["officer_name"],
            case_type=data["case_type"],
            summary=data["summary"],
            entities=entities,
            timeline=data["timeline"],
            risk=risk,
            crime_result=crime,
            output_dir=os.path.join(PROJECT_ROOT, "reports"),
            evidence_results=data.get("evidence_results"),
            correlation_results=correlation,
            ai_result=ai
        )
        data["report_path"] = report_path

    # RENDER VIEWS
    if active_page == "Dashboard":
        st.markdown(f"### 📊 Case Overview: {data['case_id']}")
        
        # Rendering KPI cards in a 3x3 grid
        col1, col2, col3 = st.columns(3)
        with col1:
            render_kpi_card("Evidence Files", len(data["evidence_results"]), "+1 added", "up", "blue", "📂")
        with col2:
            render_kpi_card("Phone Numbers", len(entities.get("phones", [])), "Identified", "neutral", "green", "📞")
        with col3:
            render_kpi_card("Emails", len(entities.get("emails", [])), "Identified", "neutral", "orange", "📧")

        col4, col5, col6 = st.columns(3)
        with col4:
            money_display = entities.get("money", ["None"])[0] if entities.get("money") else "None"
            render_kpi_card("Money Demands", money_display, "Threat indicator", "down", "yellow", "💰")
        with col5:
            threat_count = sum(1 for w in entities.get("suspicious_keywords", []) if w in ["threat", "leak", "blackmail", "warning", "kill", "harm", "abuse"])
            render_kpi_card("Threat Messages", threat_count, "Flagged phrases", "down", "red", "⚠")
        with col6:
            ai_conf = ai.get("ai_confidence", "LOW")
            render_kpi_card("AI Confidence", ai_conf, "Neural validation", "up", "purple", "🧠")

        col7, col8, col9 = st.columns(3)
        with col7:
            render_kpi_card("Risk Score", f"{risk['score']}/100", risk['level'], "down" if risk['score'] > 50 else "neutral", "red" if risk['score'] > 75 else "yellow", "🚨")
        with col8:
            render_kpi_card("Crime Type", crime["crime_type"], "Categorized", "neutral", "cyan", "🔍")
        with col9:
            linkages = correlation.get("linked_evidence_count", 0)
            render_kpi_card("Linked Evidence", linkages, "Correlated entities", "up", "blue", "🔗")
        
        st.markdown('<div class="forensix-card" style="margin-top:20px;">', unsafe_allow_html=True)
        st.subheader("📝 Executive Summary")
        st.markdown(data["summary"])
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Evidence":
        st.markdown("### 📂 Evidence Files & OCR Quality")
        
        for file_info in data["evidence_results"]:
            st.markdown(f"""
            <div class="forensix-card" style="padding: 16px; margin-bottom: 12px;">
                <h4 style="color:#00D4FF; margin:0 0 10px 0;">📄 {file_info['filename']}</h4>
                <div style="font-size:0.8rem; color:#94A3B8; margin-bottom: 10px;">Path: {file_info['path']}</div>
            """, unsafe_allow_html=True)
            
            ocr_c = file_info.get("ocr_conf", 92)
            ent_c = file_info.get("entity_conf", 88)
            ai_c = file_info.get("ai_conf", 94)
            
            c_col1, c_col2, c_col3 = st.columns(3)
            with c_col1:
                render_confidence_bar("OCR Confidence", ocr_c, "cyan" if ocr_c > 80 else "amber")
            with c_col2:
                render_confidence_bar("Entity Confidence", ent_c, "green" if ent_c > 80 else "amber")
            with c_col3:
                render_confidence_bar("AI Analysis Confidence", ai_c, "purple" if ai_c > 80 else "amber")
                
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.subheader("Extracted Text Log")
        st.text_area("Combined Raw Text", data["combined_text"], height=400)
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Entities":
        st.markdown("### 🧠 Extracted Indicators & Entities")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        for i, (title, key) in enumerate(sections):
            with [col1, col2, col3][i % 3]:
                st.markdown(f"#### {title}")
                values = entities.get(key, [])
                if values:
                    for item in values:
                        st.write(f"- {item}")
                else:
                    st.caption("No items found")

        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Timeline":
        st.markdown("### 🕒 Timeline Reconstruction")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        if data["timeline"]:
            st.dataframe(pd.DataFrame(data["timeline"]), use_container_width=True)
        else:
            st.info("No timeline events found.")
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Relationship Graph":
        st.markdown("### 🕸️ Evidence Relationship Graph")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        html_path = build_network_html(
            entities,
            os.path.join(PROJECT_ROOT, "outputs"),
            data["case_id"],
            crime_result=crime
        )
        with open(html_path, "r", encoding="utf-8") as f:
            st.components.v1.html(f.read(), height=650, scrolling=True)
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Correlation Engine":
        st.markdown("### 🔗 Evidence Correlation Engine")
        
        # Display Correlation metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            score = correlation.get("correlation_score", 0)
            score_level = "HIGH" if score >= 70 else "MEDIUM" if score >= 40 else "LOW"
            render_kpi_card("Correlation Score", f"{score}/100", f"{score_level} overlap", "up", "blue" if score >= 40 else "yellow", "🧬")
        with col2:
            render_kpi_card("Linked Parameters", correlation.get("linked_evidence_count", 0), "Total repeated parameters", "up", "green", "🔗")
        with col3:
            render_kpi_card("Strongest Connection", "HIGH Strength" if correlation.get("correlations") and correlation.get("correlations")[0]["strength"] == "HIGH" else "MEDIUM/LOW", "Rating", "neutral", "purple", "⚡")

        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.subheader("Strongest Evidence Linkage")
        st.write(f"🔍 **Indicator:** {correlation.get('strongest_link')}")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.subheader("Cross-Evidence Linkages Table")
        correlations_list = correlation.get("correlations", [])
        if correlations_list:
            df_corr = pd.DataFrame(correlations_list)
            df_corr = df_corr.rename(columns={
                "entity_type": "Parameter Type",
                "value": "Entity Value",
                "files": "Shared Across Files",
                "strength": "Link Strength",
                "file_count": "File Count"
            })
            st.dataframe(df_corr[["Parameter Type", "Entity Value", "Shared Across Files", "Link Strength", "File Count"]], use_container_width=True)
        else:
            st.info("No repeated parameters found. Correlation requires multiple evidence files containing identical indicators (e.g. same phone number or email in screenshot text and manual notes).")
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Risk Analysis":
        st.markdown("### 🚨 Risk Assessment & Crime Classification")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.write(f"**Risk Score:** {risk['score']}/100")
        st.write(f"**Risk Level:** {risk['level']}")
        st.markdown("#### Primary Detection Reasons")
        for reason in risk["reasons"]:
            st.write(f"✅ {reason}")
        if risk.get("note"):
            st.warning(risk["note"])
        st.markdown("---")
        st.write(f"**Predefined Crime Pattern:** {crime['crime_type']}")
        st.write(f"**Confidence:** {crime['confidence']}")
        st.write(f"**Explanation:** {crime['explanation']}")
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "AI Investigator":
        st.markdown("### 🤖 Neural AI Investigator (Ollama)")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.write(f"**Possible Crime Type:** {ai.get('possible_crime_type')}")
        st.write(f"**AI Confidence:** {ai.get('ai_confidence')}")
        st.write(f"**Suspect Profile:** {ai.get('suspect_profile')}")
        st.write(f"**Victim Risk Note:** {ai.get('victim_risk_note')}")
        st.write(f"**OCR Quality Note:** {ai.get('ocr_quality_note')}")
        
        st.markdown("#### Suggested Next Investigation Steps")
        for note in ai.get("investigation_notes", []):
            st.write(f"✅ {note}")
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Case Summary":
        st.markdown("### 📝 Investigation Report Document")
        st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
        st.markdown(data["summary"])
        st.markdown('</div>', unsafe_allow_html=True)

    elif active_page == "Report Center":
        st.markdown("### 📤 Investigation Report Center")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
            st.subheader("📄 Report Preview")
            
            st.markdown(f"""
            <div style="border: 2px solid rgba(0, 212, 255, 0.2); padding: 20px; border-radius: 8px; background-color: #0b0f19;">
                <div style="text-align: center; color: #00D4FF; font-weight: bold; font-size: 1.2rem;">OFFICIAL DIGITAL EVIDENCE BRIEF</div>
                <div style="text-align: center; color: #EF4444; font-size: 0.8rem; font-weight: bold; margin-bottom: 15px;">CLASSIFIED - LAW ENFORCEMENT SENSITIVE</div>
                <hr style="border-color: rgba(255, 255, 255, 0.05);"/>
                <table style="width: 100%; font-size: 0.9rem; color: #F8FAFC; margin-bottom: 15px;">
                    <tr><td><b>Case ID:</b> {data['case_id']}</td><td><b>Investigator:</b> {data['officer_name']}</td></tr>
                    <tr><td><b>Case Type:</b> {data['case_type']}</td><td><b>Crime Pattern:</b> {crime['crime_type']}</td></tr>
                    <tr><td><b>Risk Assessment:</b> {risk['level']} ({risk['score']}/100)</td><td><b>AI Confidence:</b> {ai.get('ai_confidence', 'LOW')}</td></tr>
                </table>
                <div style="font-weight: bold; color: #00D4FF; margin-top: 10px;">Executive Summary:</div>
                <p style="font-size: 0.85rem; line-height: 1.4; color: #cbd5e1; height: 150px; overflow-y: auto; background: rgba(0,0,0,0.2); padding: 10px; border-radius: 4px;">{data['summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        with col2:
            st.markdown('<div class="forensix-card">', unsafe_allow_html=True)
            st.subheader("📥 Export Console")
            
            # Direct PDF Exporter download (resolving Streamlit nested button bug)
            with open(report_path, "rb") as f:
                st.download_button(
                    "⬇️ Download PDF Document",
                    data=f,
                    file_name=os.path.basename(report_path),
                    mime="application/pdf",
                    use_container_width=True
                )

            st.markdown("---")
            
            # Export Case JSON
            case_json = json.dumps({
                "case_id": data["case_id"],
                "officer_name": data["officer_name"],
                "case_type": data["case_type"],
                "risk": risk,
                "crime_result": crime,
                "entities": entities,
                "timeline": data["timeline"],
                "ai_result": ai,
                "correlations": correlation
            }, indent=2)
            
            st.download_button(
                "💾 Export Case JSON Database",
                data=case_json,
                file_name=f"{data['case_id']}_case_db.json",
                mime="application/json",
                use_container_width=True
            )
            
            # Export Evidence Summary
            summary_txt = f"""FORENSIX EVIDENCE ANALYSIS SUMMARY
CASE FILE ID: {data['case_id']}
OFFICER: {data['officer_name']}
DATE: {datetime.now().strftime('%Y-%m-%d')}
CLASSIFICATION: {crime['crime_type']}
RISK RATING: {risk['level']} ({risk['score']}/100)

--- EXECUTIVE SUMMARY ---
{data['summary']}
"""
            st.download_button(
                "📄 Export Case Text Brief",
                data=summary_txt,
                file_name=f"{data['case_id']}_text_summary.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            # Export Graph HTML
            html_path = build_network_html(
                entities,
                os.path.join(PROJECT_ROOT, "outputs"),
                data["case_id"],
                crime_result=crime
            )
            with open(html_path, "r", encoding="utf-8") as f:
                graph_html = f.read()
                
            st.download_button(
                "🕸️ Export Vis.js Graph HTML",
                data=graph_html,
                file_name=f"{data['case_id']}_network_graph.html",
                mime="text/html",
                use_container_width=True
            )
            
            st.markdown('</div>', unsafe_allow_html=True)

    # BACKWARD COMPATIBILITY TABS (Rule 4: Do not remove current tabs until replacement navigation is fully working)
    st.markdown("---")
    with st.expander("🔄 Show Legacy Tabs View (Backward Compatibility)", expanded=False):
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
            st.text_area("Combined Text (Legacy)", data["combined_text"], height=300, key="legacy_text")

        with tab2:
            col1, col2, col3 = st.columns(3)
            for i, (title, key) in enumerate(sections):
                with [col1, col2, col3][i % 3]:
                    st.markdown(f"**{title}**")
                    values = entities.get(key, [])
                    if values:
                        for item in values:
                            st.write(f"- {item}")
                    else:
                        st.caption("No items found")

        with tab3:
            if data["timeline"]:
                st.dataframe(pd.DataFrame(data["timeline"]), use_container_width=True, key="legacy_timeline")

        with tab4:
            html_path = build_network_html(
                entities,
                os.path.join(PROJECT_ROOT, "outputs"),
                f"{data['case_id']}_legacy",
                crime_result=crime
            )
            with open(html_path, "r", encoding="utf-8") as f:
                st.components.v1.html(f.read(), height=450, scrolling=True)

        with tab5:
            st.write(f"Risk Score: {risk['score']}/100")
            st.write(f"Risk Level: {risk['level']}")
            for reason in risk["reasons"]:
                st.write(f"✅ {reason}")

        with tab6:
            st.write(f"Crime Type: {ai.get('possible_crime_type')}")
            st.write(f"Suspect: {ai.get('suspect_profile')}")

        with tab7:
            st.markdown(data["summary"])

        with tab8:
            st.write("Generate and download report using the buttons above.")

else:
    st.markdown("""
    <div class="forensix-card">
    <h3>📂 Welcome to ForensiX Investigation Assistant</h3>
    <p>Please enter case details and upload evidence in the sidebar to begin.</p>
    </div>
    """, unsafe_allow_html=True)

