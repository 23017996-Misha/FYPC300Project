# report_export_tools.py
from fpdf import FPDF
import os

def export_single_receipts_to_pdf(receipts, output_path):
    pdf = FPDF()
    for receipt in receipts:
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        for key, val in receipt.items():
            pdf.cell(200, 10, txt=f"{key}: {val}", ln=True)
    pdf.output(output_path)

def export_report_to_pdf(report_name, receipts, output_path):
    export_single_receipts_to_pdf(receipts, output_path)
