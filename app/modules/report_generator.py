from html import entities
import os
from fpdf import FPDF
from datetime import datetime

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.case_id_header = "N/A"

    def header(self):
        # Header is suppressed on page 1 (cover page) and page 2 (TOC)
        if self.page_no() > 2:
            self.set_font("Helvetica", "B", 8)
            self.set_text_color(148, 163, 184) # Slate gray
            self.cell(0, 8, f"FORENSIX DIGITAL INVESTIGATION UNIT  |  CASE ID: {self.case_id_header}", ln=True, align="R")
            self.set_draw_color(0, 212, 255) # Cyan divider line
            self.line(10, 18, 200, 18)
            self.ln(6)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font("Helvetica", "B", 8)
            self.set_text_color(148, 163, 184)
            # Center confidential note
            self.cell(0, 10, "CONFIDENTIAL  |  OFFICIAL DIGITAL CRIME INVESTIGATION REPORT  |  DO NOT DISTRIBUTE", align="L")
            self.set_x(180)
            self.cell(0, 10, f"Page {self.page_no()}", align="R")


def clean_text(text):
    text = str(text)
    replacements = {
        "₹": "Rs. ",
        "→": " -> ",
        "⚠": " [WARNING] ",
        "✅": " [YES] ",
        "❌": " [NO] ",
        "🕵️": "",
        "🤖": "AI: ",
        "🧠": "",
        "🕒": "",
        "🕸️": "",
        "🔗": "",
        "📝": "",
        "🚨": "",
        "📂": ""
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "ignore").decode("latin-1")


def generate_pdf_report(case_id, officer_name, case_type, summary, entities, timeline, risk, crime_result, output_dir, evidence_results=None, correlation_results=None, ai_result=None):
    os.makedirs(output_dir, exist_ok=True)

    pdf = PDF()
    pdf.case_id_header = clean_text(case_id)
    pdf.set_auto_page_break(auto=True, margin=20)

    # PAGE 1: COVER PAGE (Agency Style Design)
    pdf.add_page()
    
    # Border
    pdf.set_draw_color(15, 23, 42) # Slate dark border
    pdf.rect(5, 5, 200, 287, "D")
    
    # Agency Header Block
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(0, 212, 255) # Cyan primary
    pdf.cell(0, 12, "FORENSIX FORENSIC SUITE", ln=True, align="C")
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 6, "FEDERAL DIGITAL EVIDENCE LABS & CRIME INVESTIGATION CONSOLE", ln=True, align="C")
    
    pdf.ln(25)
    
    # Report Title block
    pdf.set_fill_color(17, 24, 39) # Dark grey background block
    pdf.rect(15, 70, 180, 50, "DF")
    
    pdf.set_y(78)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(248, 250, 252) # White
    pdf.cell(0, 10, "DIGITAL INVESTIGATION REPORT", ln=True, align="C")
    
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(239, 68, 68) # Red alert indicator
    pdf.cell(0, 8, "CLASSIFIED - LAW ENFORCEMENT SENSITIVE", ln=True, align="C")
    
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 8, "AI-Powered Threat Analysis, Entity Fusion & Multi-Source Correlation", ln=True, align="C")
    
    pdf.ln(50)
    
    # Metadata Box
    pdf.set_x(20)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(248, 250, 252)
    
    # Render neat key-value items for case info
    case_meta = [
        ("CASE FILE ID", case_id),
        ("ASSIGNED OFFICER", officer_name),
        ("INVESTIGATION TYPE", case_type),
        ("DATE GENERATED", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("REPORT STATUS", "FINALIZED EVIDENCE BRIEF")
    ]
    
    for key, val in case_meta:
        pdf.set_x(25)
        pdf.set_text_color(0, 212, 255)
        pdf.cell(50, 8, f"{key}:", ln=False)
        pdf.set_text_color(248, 250, 252)
        pdf.cell(100, 8, clean_text(val), ln=True)

    pdf.ln(25)
    
    # Confidentiality warning block
    pdf.set_x(20)
    pdf.set_fill_color(15, 23, 42)
    pdf.set_draw_color(239, 68, 68) # Red border for caution
    pdf.rect(20, 215, 170, 42, "DF")
    
    pdf.set_y(218)
    pdf.set_x(25)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(239, 68, 68)
    pdf.cell(0, 6, "CONFIDENTIALITY & PRESERVATION NOTICE", ln=True)
    
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(148, 163, 184)
    warning_text = (
        "The contents of this document constitute digital forensic findings processed through the "
        "ForensiX AI Analysis Suite. All extracted parameters, phone records, financial records, "
        "and AI-generated summaries are for investigative assistance only. Digital evidence chain of custody "
        "must be preserved separately in accordance with regional cyber laws."
    )
    pdf.set_x(25)
    pdf.multi_cell(160, 4, clean_text(warning_text))

    # PAGE 2: TABLE OF CONTENTS
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 10, "TABLE OF CONTENTS", ln=True)
    pdf.line(10, 35, 200, 35)
    pdf.ln(8)
    
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(248, 250, 252)
    
    toc_items = [
        ("1. Executive Case Summary", 3),
        ("2. Dashboard Statistics & Threat Assessment", 4),
        ("3. Extracted Entity Analysis", 5),
        ("4. Chronological Timeline Reconstruction", 6),
        ("5. Cross-Evidence Correlation Analysis", 7),
        ("6. Evidence Relationship Graph representation", 8),
        ("7. Neural AI Investigator Findings", 9),
        ("8. Recommendations & safety Action Plans", 10),
        ("9. Appendix: Raw Evidence Texts & OCR Source Logs", 11)
    ]
    
    for label, page in toc_items:
        # Create dot alignment
        dots_count = 80 - len(label)
        dots = "." * dots_count
        pdf.cell(120, 8, clean_text(label), ln=False)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(40, 8, dots, ln=False, align="R")
        pdf.set_text_color(0, 212, 255)
        pdf.cell(20, 8, f"Page {page}", ln=True, align="R")
        pdf.set_text_color(248, 250, 252)
        pdf.ln(2)

    # PAGE 3: EXECUTIVE CASE SUMMARY
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "1. Executive Case Summary", ln=True)
    pdf.ln(4)
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(50, 50, 50) # Fallback to standard black text for high contrast print
    # Wait, we want the body text to be black/dark grey for readability in printing. Let's set text color to (30,41,59)
    pdf.set_x(10)
    pdf.multi_cell(190, 6, clean_text(summary))
    
    # PAGE 4: DASHBOARD STATISTICS & THREAT ASSESSMENT
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "2. Dashboard Statistics & Threat Assessment", ln=True)
    pdf.ln(4)
    
    # Render dashboard metrics in a clean grid table
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(226, 232, 240)
    
    # Headers
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(85, 8, "Key Performance Indicator", 1, 0, "L", True)
    pdf.cell(85, 8, "Extracted Value / Severity Status", 1, 1, "C", True)
    
    pdf.set_font("Helvetica", "", 10)
    
    # Calculate stats values
    evidence_count = len(evidence_results) if evidence_results else 0
    phone_count = len(entities.get("phones", []))
    email_count = len(entities.get("emails", []))
    money_demands = ", ".join(entities.get("money", [])) if entities.get("money") else "None detected"
    risk_score = f"{risk.get('score', 0)} / 100"
    risk_level = risk.get("level", "LOW")
    crime_type = crime_result.get("crime_type", "UNDER INVESTIGATION")
    crime_confidence = crime_result.get("confidence", "LOW")
    
    stats = [
        ("Total Uploaded Evidence Files", f"{evidence_count} file(s)"),
        ("Identified Suspect Phone Numbers", f"{phone_count} number(s)"),
        ("Identified Suspect Email Addresses", f"{email_count} address(es)"),
        ("Demanded Money/Transfers", money_demands),
        ("Global Risk Assessment Score", risk_score),
        ("Risk Severity Rating Level", risk_level),
        ("Classified Crime Pattern Type", crime_type),
        ("Classification Engine Confidence", crime_confidence)
    ]
    
    for label, val in stats:
        pdf.cell(85, 8, clean_text(label), 1, 0, "L")
        pdf.cell(85, 8, clean_text(val), 1, 1, "C")
        
    pdf.ln(10)
    
    # Threat analysis remarks
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "Risk Assessment Reasoning:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    for reason in risk.get("reasons", []):
        pdf.set_x(10)
        pdf.multi_cell(190, 6, f"- {clean_text(reason)}")
    if risk.get("note"):
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(220, 38, 38) # Red note text
        pdf.set_x(10)
        pdf.multi_cell(190, 5, f"Warning Note: {clean_text(risk['note'])}")
        pdf.set_text_color(30, 41, 59)

    # PAGE 5: ENTITY ANALYSIS
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "3. Extracted Entity Analysis", ln=True)
    pdf.ln(4)
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(40, 8, "Entity Category", 1, 0, "L", True)
    pdf.cell(130, 8, "Extracted Value List", 1, 1, "L", True)
    
    pdf.set_font("Helvetica", "", 9)
    for cat, values in entities.items():
        cat_name = cat.replace("_", " ").title()
        val_str = ", ".join(values) if values else "None identified"
        
        # calculate row height dynamically for long text wraps
        x_before = pdf.get_x()
        y_before = pdf.get_y()
        
        pdf.cell(40, 8, clean_text(cat_name), 0, 0, "L")
        
        # Multi-cell for wrap
        pdf.multi_cell(130, 6, clean_text(val_str))
        y_after = pdf.get_y()
        
        # draw separator line
        pdf.line(10, y_after, 200, y_after)
        pdf.set_y(y_after)
        pdf.ln(1)

    # PAGE 6: CHRONOLOGICAL TIMELINE RECONSTRUCTION
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "4. Chronological Timeline Reconstruction", ln=True)
    pdf.ln(4)
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(40, 8, "Date / Time", 1, 0, "C", True)
    pdf.cell(130, 8, "Event Description / Context", 1, 1, "L", True)
    
    pdf.set_font("Helvetica", "", 9)
    if timeline:
        for item in timeline[:35]:
            # calculate row height dynamically
            date_label = item.get("date", "N/A")
            event_desc = item.get("event", "")
            
            y_before = pdf.get_y()
            pdf.set_x(10)
            pdf.cell(40, 8, clean_text(date_label), 0, 0, "C")
            pdf.multi_cell(130, 6, clean_text(event_desc))
            
            y_after = pdf.get_y()
            pdf.line(10, y_after, 200, y_after)
            pdf.set_y(y_after)
            pdf.ln(1)
    else:
        pdf.cell(170, 8, "No timeline parameters reconstructed.", 1, 1, "C")

    # PAGE 7: CROSS-EVIDENCE CORRELATION ANALYSIS
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "5. Cross-Evidence Correlation Analysis", ln=True)
    pdf.ln(4)
    
    if correlation_results and correlation_results.get("correlations"):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(241, 245, 249)
        pdf.cell(40, 8, "Parameter Type", 1, 0, "L", True)
        pdf.cell(40, 8, "Entity Value", 1, 0, "L", True)
        pdf.cell(70, 8, "Shared Across Evidence Sources", 1, 0, "L", True)
        pdf.cell(20, 8, "Strength", 1, 1, "C", True)
        
        pdf.set_font("Helvetica", "", 8)
        for c in correlation_results["correlations"]:
            y_before = pdf.get_y()
            pdf.set_x(10)
            pdf.cell(40, 8, clean_text(c["entity_type"]), 0, 0, "L")
            pdf.cell(40, 8, clean_text(c["value"]), 0, 0, "L")
            
            files_joined = ", ".join(c["files"])
            pdf.cell(70, 8, clean_text(files_joined), 0, 0, "L")
            pdf.cell(20, 8, clean_text(c["strength"]), 0, 1, "C")
            
            y_after = pdf.get_y()
            pdf.line(10, y_after, 200, y_after)
            pdf.set_y(y_after)
            pdf.ln(1)
    else:
        pdf.cell(170, 8, "No cross-evidence parameters matched. (Upload multiple files containing common items).", 1, 1, "C")

    # PAGE 8: RELATIONSHIP GRAPH REPRESENTATION
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "6. Evidence Relationship Graph representation", ln=True)
    pdf.ln(4)
    
    # Write structural visual tree of the graph chain path
    pdf.set_font("Helvetica", "", 10)
    pdf.set_x(10)
    pdf.multi_cell(190, 6, "Below is the structured relational linkage path reconstructed from the case indicators:")
    pdf.ln(5)
    
    # Draw a visually nice flow tree block
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(15, 23, 42)
    pdf.rect(20, 50, 170, 140, "DF")
    
    pdf.set_y(55)
    

    graph_entities = []

    if entities.get("persons"):
        graph_entities.append(("Victim", entities["persons"][0], "Blue Node"))

    if entities.get("phones"):
        graph_entities.append(("Phone", entities["phones"][0], "Green Node"))

    if entities.get("emails"):
        graph_entities.append(("Email", entities["emails"][0], "Orange Node"))

    if entities.get("money"):
        graph_entities.append(("Money", entities["money"][0], "Yellow Node"))

    if entities.get("locations"):
        graph_entities.append(("Location", entities["locations"][0], "Purple Node"))

    if not graph_entities:
        graph_entities.append(("Evidence", "No Entities Found", "Gray Node"))

    for idx, (label, value, node_type) in enumerate(graph_entities):

        pdf.set_x(25)

        pdf.set_font("Helvetica", "B", 10)

        pdf.set_text_color(0, 153, 188)

        pdf.cell(50, 6, f"{label}:", ln=False)

        pdf.set_font("Helvetica", "", 9)

        pdf.set_text_color(30, 41, 59)

        pdf.cell(75, 6, clean_text(value), ln=False)

        pdf.set_font("Helvetica", "I", 8)

        pdf.set_text_color(100, 100, 100)

        pdf.cell(30, 6, f"({node_type})", ln=True)

        if idx < len(graph_entities) - 1:

            pdf.set_x(25)

            pdf.set_font("Helvetica", "B", 11)

            pdf.set_text_color(239, 68, 68)

            pdf.cell(50, 8, "      |", ln=True)

            pdf.set_x(25)

            pdf.cell(50, 4, "      v", ln=True)

    # PAGE 9: NEURAL AI INVESTIGATOR FINDINGS
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "7. Neural AI Investigator Findings", ln=True)
    pdf.ln(4)
    
    pdf.set_font("Helvetica", "", 10)
    if ai_result:
        ai_data = [
            ("Possible Crime Type Classified", ai_result.get("possible_crime_type", "N/A")),
            ("AI Extraction Confidence", ai_result.get("ai_confidence", "N/A")),
            ("Suspect Behavior Profile", ai_result.get("suspect_profile", "N/A")),
            ("Victim Risk & Threat Notes", ai_result.get("victim_risk_note", "N/A")),
            ("OCR Transcription Quality Note", ai_result.get("ocr_quality_note", "N/A"))
        ]
        
        for k, v in ai_data:
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(60, 6, f"{k}:", ln=False)
            pdf.set_font("Helvetica", "", 10)
            pdf.set_x(70) # Align past key label
            pdf.multi_cell(130, 6, clean_text(v))
            pdf.ln(2)
            
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Suggested missed suspicious keywords:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        missed = ai_result.get("missed_keywords", [])
        if missed:
            pdf.set_x(10)
            pdf.multi_cell(190, 6, ", ".join(missed))
        else:
            pdf.cell(0, 6, "None suggested.", ln=True)
            
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Recommended Investigation Notes & Next Steps:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for note in ai_result.get("investigation_notes", []):
            pdf.set_x(10)
            pdf.multi_cell(190, 6, f"- {clean_text(note)}")
    else:
        pdf.cell(0, 8, "No AI Investigator analysis ran for this case.", ln=True)

    # PAGE 10: RECOMMENDATIONS & SAFETY ACTION PLANS
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "8. Recommendations & safety Action Plans", ln=True)
    pdf.ln(4)
    
    # Priority actions
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, "Immediate Security Recommendations:", ln=True)
    
    pdf.set_font("Helvetica", "", 10)
    rec_actions = [
        "IMMEDIATE Action: File a formal cybercrime complaint at the local National Cyber Crime Portal.",
        "Evidence Preservation Action: Secure all original screenshot images and metadata header logs.",
        "Communications Safety: Block suspicious accounts, restrict privacy settings on Instagram, and activate WhatsApp 2FA.",
        "Financial Protection: Alert bank branch and dispute unauthorized UPI transfers immediately.",
        "Risk Mitigation Action: Preserve full chat exports in raw text form to ensure admissibility in legal proceedings."
    ]
    
    for act in rec_actions:
        pdf.set_x(10)
        pdf.multi_cell(190, 6, f"- {clean_text(act)}")
        pdf.ln(1)

    # PAGE 11: APPENDIX - OCR SOURCE TEXT
    pdf.add_page()
    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 212, 255)
    pdf.cell(0, 8, "9. Appendix: Raw Evidence Texts & OCR Source Logs", ln=True)
    pdf.ln(4)
    
    # Draw OCR details
    if evidence_results:
        for f_res in evidence_results:
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 8, f"Source File: {clean_text(f_res['filename'])}", ln=True)
            pdf.set_font("Helvetica", "", 8.5)
            
            txt_crop = f_res.get("text", "")[:1500]
            if len(f_res.get("text", "")) > 1500:
                txt_crop += "\n... [TRUNCATED DUE TO PAGE LENGTH LIMITS] ..."
                
            pdf.set_x(10)
            pdf.multi_cell(190, 5, clean_text(txt_crop))
            pdf.ln(4)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(2)
    else:
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, "No uploaded files analyzed.", ln=True)

    # Save
    path = os.path.join(output_dir, f"{case_id}_forensix_report.pdf")
    pdf.output(path)
    return path
