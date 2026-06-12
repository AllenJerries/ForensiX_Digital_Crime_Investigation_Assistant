import os
from fpdf import FPDF


class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "ForensiX V2 Investigation Report", ln=True, align="C")
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def clean_text(text):
    text = str(text)
    replacements = {"₹": "Rs.", "→": "->", "⚠": "Warning:", "✅": "", "❌": "", "🕵️": ""}
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "ignore").decode("latin-1")


def generate_pdf_report(case_id, officer_name, case_type, summary, entities, timeline, risk, crime_result, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    pdf = PDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Case ID: {clean_text(case_id)}", ln=True)
    pdf.cell(0, 8, f"Investigator: {clean_text(officer_name)}", ln=True)
    pdf.cell(0, 8, f"Case Type: {clean_text(case_type)}", ln=True)
    pdf.cell(0, 8, f"Crime Pattern: {clean_text(crime_result.get('crime_type'))}", ln=True)
    pdf.cell(0, 8, f"Risk Score: {risk.get('score')}/100 - {risk.get('level')}", ln=True)
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Extracted Entities", ln=True)
    pdf.set_font("Helvetica", "", 10)

    for key, values in entities.items():
        pdf.set_font("Helvetica", "B", 10)
        pdf.multi_cell(0, 6, clean_text(key.replace("_", " ").title()) + ":")
        pdf.set_font("Helvetica", "", 10)
        if values:
            for v in values[:30]:
                pdf.multi_cell(0, 6, "- " + clean_text(v))
        else:
            pdf.multi_cell(0, 6, "None")
        pdf.ln(1)

    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Timeline", ln=True)
    pdf.set_font("Helvetica", "", 10)

    if timeline:
        for item in timeline[:50]:
            pdf.multi_cell(0, 6, clean_text(f"{item['date']} - {item['event']}"))
    else:
        pdf.multi_cell(0, 6, "No timeline events extracted.")

    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Case Summary", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, clean_text(summary))

    path = os.path.join(output_dir, f"{case_id}_forensix_report.pdf")
    pdf.output(path)
    return path
