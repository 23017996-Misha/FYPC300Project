# import gradio as gr
# import pytesseract
# import sqlite3
# import re
# from PIL import Image
# import numpy as np
# import cv2
# from datetime import datetime
# import pandas as pd

# DB_FILE = "receipts.db"
# TABLE_NAME = "receipts"

# # ---------- BACKEND: Preprocessing ---------- #
# def preprocess_image(image):
#     img = np.array(image)
#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#     clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(gray)
#     blur = cv2.GaussianBlur(clahe, (3, 3), 0)
#     _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
#     denoised = cv2.fastNlMeansDenoising(thresh, h=30)
#     return denoised

# # ---------- BACKEND: Field Extraction ---------- #
# def extract_fields(text):
#     print("---------- RAW OCR TEXT ----------")
#     print(text)
#     print("---------- END OCR TEXT ----------")

#     text = text.replace('\n', ' ')
#     fields = {
#         "merchant_name": "",
#         "amount": "",
#         "date": "",
#         "time": "",
#         "currency": "",
#         "payment_method": "",
#         "receipt_name": "",
#     }

#     merchant_keywords = ["Macola", "OTPBANKA", "SLASTIČARNICA", "KONZUM", "SPAR", "LIDL", "MERCATOR", "PLIVA", "TESCO"]
#     lines = text.splitlines()
#     for line in lines:
#         for keyword in merchant_keywords:
#             if keyword.lower() in line.lower():
#                 cleaned_line = re.sub(r"[^a-zA-Z0-9\s.,&\-]", "", line).strip()
#                 merchant_clean = re.split(r"\s(?:fo|BE|\d{2,}|\d{1,3},|\d{1,3}\.|J\.|ulica|[A-Z]{2,}|,)", cleaned_line)[0].strip()
#                 fields["merchant_name"] = merchant_clean
#                 break
#         if fields["merchant_name"]:
#             break

#     amount_match = re.search(r"(?:Znos|Iznos|Amount|Ukupno)[^\d]*?(\d{1,3}[.,]\d{2})\s*(EUR|HRK|€)?", text, re.IGNORECASE)
#     if not amount_match:
#         amount_match = re.search(r"(\d{1,3}[.,]\d{2})\s*(EUR|HRK|€)", text)
#     if amount_match:
#         amount = amount_match.group(1).replace(",", ".")
#         currency = amount_match.group(2) or "EUR"
#         fields["amount"] = amount
#         fields["currency"] = currency.replace("€", "EUR").upper()

#     date_match = re.search(r"(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})", text)
#     if date_match:
#         raw_date = date_match.group(1).replace("/", "-").replace(".", "-")
#         try:
#             dt = datetime.strptime(raw_date, "%d-%m-%Y")
#         except:
#             try:
#                 dt = datetime.strptime(raw_date, "%d-%m-%y")
#             except:
#                 dt = None
#         if dt:
#             fields["date"] = dt.strftime("%d-%m-%Y")
#         else:
#             fields["date"] = raw_date

#     time_match = re.search(r"(\d{1,2}[:.]\d{2}[:.]\d{2})", text)
#     if time_match:
#         fields["time"] = time_match.group(1).replace(".", ":")

#     if "visa" in text.lower():
#         fields["payment_method"] = "Visa"
#     elif "mastercard" in text.lower():
#         fields["payment_method"] = "Mastercard"
#     elif "gotovina" in text.lower():
#         fields["payment_method"] = "Cash"
#     elif "diners" in text.lower():
#         fields["payment_method"] = "Diners"
#     elif "amex" in text.lower():
#         fields["payment_method"] = "AMEX"

#     return fields

# # ---------- BACKEND: Database ---------- #
# def init_db():
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute(f"""
#         CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             receipt_name TEXT,
#             merchant_name TEXT,
#             amount TEXT,
#             date TEXT,
#             time TEXT,
#             currency TEXT,
#             payment_method TEXT
#         )
#     """)
#     c.execute("""
#         CREATE TABLE IF NOT EXISTS reports (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             report_name TEXT,
#             receipt_ids TEXT,
#             status TEXT DEFAULT 'Not Started'
#         )
#     """)
#     conn.commit()
#     conn.close()

# def save_to_db(data_dict):
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute(f"""
#         INSERT INTO {TABLE_NAME} 
#         (receipt_name, merchant_name, amount, date, time, currency, payment_method)
#         VALUES (?, ?, ?, ?, ?, ?, ?)
#     """, (
#         data_dict["receipt_name"], data_dict["merchant_name"], data_dict["amount"],
#         data_dict["date"], data_dict["time"], data_dict["currency"], data_dict["payment_method"]
#     ))
#     conn.commit()
#     conn.close()

# def fetch_all():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query(f"SELECT * FROM {TABLE_NAME}", conn)
#     conn.close()
#     return df

# def delete_receipt(receipt_name):
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute(f"DELETE FROM {TABLE_NAME} WHERE receipt_name = ?", (receipt_name,))
#     conn.commit()
#     conn.close()

# def submit_to_report(report_name, selected_ids):
#     if not report_name.strip():
#         return "⚠️ Please enter a report name."
#     if not selected_ids:
#         return "⚠️ Please select at least one receipt ID."

#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute("INSERT INTO reports (report_name, receipt_ids, status) VALUES (?, ?, ?)", 
#               (report_name, ",".join(map(str, selected_ids)), "Not Started"))
#     conn.commit()
#     conn.close()
#     return f"✅ Report '{report_name}' created with receipts: {selected_ids}"

# def fetch_report_names():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name FROM reports WHERE status = 'Not Started'", conn)
#     conn.close()
#     return [f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()]

# def submit_report_to_accountant(report_entry):
#     if not report_entry:
#         return "⚠️ Please select a report to submit."
#     report_id = report_entry.split(" - ")[0]
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("UPDATE reports SET status = 'Submitted' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()
#     return f"✅ Report {report_entry} submitted to accountant."

# # ---------- BACKEND: Button Handlers ---------- #
# def process_image(image, receipt_name_input):
#     if not receipt_name_input.strip():
#         return "Please enter receipt name.", None, None, None, None, None, None, None, None

#     preprocessed = preprocess_image(image)
#     ocr_text = pytesseract.image_to_string(preprocessed)
#     fields = extract_fields(ocr_text)
#     fields["receipt_name"] = receipt_name_input

#     return "", fields["receipt_name"], fields["merchant_name"], fields["amount"], fields["date"], fields["time"], fields["currency"], fields["payment_method"], preprocessed

# def save_fields(name, merchant, amount, date, time, currency, payment_method):
#     data = {
#         "receipt_name": name,
#         "merchant_name": merchant,
#         "amount": amount,
#         "date": date,
#         "time": time,
#         "currency": currency,
#         "payment_method": payment_method
#     }
#     save_to_db(data)
#     return f"✅ Receipt '{name}' saved to database."

# def refresh_table():
#     return gr.update(value=fetch_all())

# def delete_selected(name):
#     delete_receipt(name)
#     return f"🗑️ Deleted receipt: {name}", fetch_all()

# def get_receipt_ids():
#     df = fetch_all()
#     return [str(row["id"]) for _, row in df.iterrows()]

# def refresh_report_dropdown():
#     return gr.update(choices=fetch_report_names(), value=None)

# # -------------------- FRONTEND (UI) -------------------- #
# def ocr_tab():
#     init_db()
#     with gr.Tab("📸 Upload Receipts / Create Reports") as tab:
#         gr.Markdown("## 📥 Upload Receipt Image and Extract Fields")

#         with gr.Row():
#             with gr.Column(scale=2):
#                 img_input = gr.Image(type="pil", label="Upload Receipt Image")
#                 receipt_name_input = gr.Textbox(label="Receipt Name", placeholder="e.g. macola_23jun")
#                 extract_btn = gr.Button("🔍 Extract Fields")
#                 status = gr.Textbox(label="Status", interactive=False)

#             with gr.Column(scale=3):
#                 preprocessed_display = gr.Image(label="🖼️ Preprocessed Image Preview", interactive=False)

#         gr.Markdown("### ✏️ Extracted Fields (Editable)")
#         with gr.Row():
#             receipt_name = gr.Textbox(label="Receipt Name")
#             merchant = gr.Textbox(label="Merchant Name")
#             amount = gr.Textbox(label="Amount")
#         with gr.Row():
#             date = gr.Textbox(label="Date")
#             time = gr.Textbox(label="Time")
#             currency = gr.Textbox(label="Currency")
#             payment = gr.Textbox(label="Payment Method")

#         save_btn = gr.Button("💾 Save to DB")

#         with gr.Accordion("📋 View Saved Receipts", open=False):
#             db_table = gr.Dataframe(
#                 value=pd.DataFrame(columns=["id", "receipt_name", "merchant_name", "amount", "date", "time", "currency", "payment_method"]),
#                 interactive=False, label="Saved Receipts"
#             )
#             with gr.Row():
#                 del_input = gr.Textbox(label="Enter Receipt Name to Delete")
#                 del_btn = gr.Button("❌ Delete Selected")
#                 refresh_btn = gr.Button("🔄 Refresh Table")
#             del_status = gr.Textbox(label="Delete Status")

#         gr.Markdown("## 📦 Group Receipts into Report")
#         report_name_input = gr.Textbox(label="New Report Name", placeholder="e.g. Europe_TaxJune")
#         receipt_ids_dropdown = gr.CheckboxGroup(choices=[], label="Select Receipt IDs")
#         submit_report_btn = gr.Button("📨 Create Report")
#         submit_status = gr.Textbox(label="Report Status", interactive=False)

#         gr.Markdown("## 📤 Submit Report to Accountant")
#         report_submit_dropdown = gr.Dropdown(label="Select Report to Submit", choices=[], interactive=True)
#         submit_to_accountant_btn = gr.Button("✅ Submit Report")
#         submit_update_status = gr.Textbox(label="Submission Status", interactive=False)

#         # ---------- BUTTON LOGIC ---------- #
#         extract_btn.click(
#             fn=process_image,
#             inputs=[img_input, receipt_name_input],
#             outputs=[status, receipt_name, merchant, amount, date, time, currency, payment, preprocessed_display]
#         )
#         save_btn.click(fn=save_fields, inputs=[receipt_name, merchant, amount, date, time, currency, payment], outputs=status)
#         refresh_btn.click(fn=refresh_table, outputs=db_table)
#         del_btn.click(fn=delete_selected, inputs=del_input, outputs=[del_status, db_table])

#         refresh_btn.click(fn=lambda: gr.update(choices=get_receipt_ids(), value=[]), outputs=receipt_ids_dropdown)
#         submit_report_btn.click(fn=submit_to_report, inputs=[report_name_input, receipt_ids_dropdown], outputs=submit_status)\
#                          .then(fn=refresh_report_dropdown, outputs=report_submit_dropdown)
#         refresh_btn.click(fn=refresh_report_dropdown, outputs=report_submit_dropdown)
#         submit_to_accountant_btn.click(fn=submit_report_to_accountant, inputs=report_submit_dropdown, outputs=submit_update_status)

#     return tab

import gradio as gr
import pytesseract
import sqlite3
import re
from PIL import Image
import numpy as np
import cv2
from datetime import datetime
import pandas as pd

DB_FILE = "receipts.db"
TABLE_NAME = "receipts"

# ---------- BACKEND: Preprocessing ---------- #
def preprocess_image(image):
    img = np.array(image)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(gray)
    blur = cv2.GaussianBlur(clahe, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    denoised = cv2.fastNlMeansDenoising(thresh, h=30)
    return denoised

# ---------- BACKEND: Field Extraction ---------- #
def extract_fields(text):
    print("---------- RAW OCR TEXT ----------")
    print(text)
    print("---------- END OCR TEXT ----------")

    text = text.replace('\n', ' ')
    fields = {
        "merchant_name": "",
        "amount": "",
        "date": "",
        "time": "",
        "currency": "",
        "payment_method": "",
        "receipt_name": "",
    }

    merchant_keywords = ["Macola", "OTPBANKA", "SLASTIČARNICA", "KONZUM", "SPAR", "LIDL", "MERCATOR", "PLIVA", "TESCO"]
    lines = text.splitlines()
    for line in lines:
        for keyword in merchant_keywords:
            if keyword.lower() in line.lower():
                cleaned_line = re.sub(r"[^a-zA-Z0-9\s.,&\-]", "", line).strip()
                merchant_clean = re.split(r"\s(?:fo|BE|\d{2,}|\d{1,3},|\d{1,3}\.|J\.|ulica|[A-Z]{2,}|,)", cleaned_line)[0].strip()
                fields["merchant_name"] = merchant_clean
                break
        if fields["merchant_name"]:
            break

    amount_match = re.search(r"(?:Znos|Iznos|Amount|Ukupno)[^\d]*?(\d{1,3}[.,]\d{2})\s*(EUR|HRK|€)?", text, re.IGNORECASE)
    if not amount_match:
        amount_match = re.search(r"(\d{1,3}[.,]\d{2})\s*(EUR|HRK|€)", text)
    if amount_match:
        amount = amount_match.group(1).replace(",", ".")
        currency = amount_match.group(2) or "EUR"
        fields["amount"] = amount
        fields["currency"] = currency.replace("€", "EUR").upper()

    date_match = re.search(r"(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})", text)
    if date_match:
        raw_date = date_match.group(1).replace("/", "-").replace(".", "-")
        try:
            dt = datetime.strptime(raw_date, "%d-%m-%Y")
        except:
            try:
                dt = datetime.strptime(raw_date, "%d-%m-%y")
            except:
                dt = None
        if dt:
            fields["date"] = dt.strftime("%d-%m-%Y")
        else:
            fields["date"] = raw_date

    time_match = re.search(r"(\d{1,2}[:.]\d{2}[:.]\d{2})", text)
    if time_match:
        fields["time"] = time_match.group(1).replace(".", ":")

    if "visa" in text.lower():
        fields["payment_method"] = "Visa"
    elif "mastercard" in text.lower():
        fields["payment_method"] = "Mastercard"
    elif "gotovina" in text.lower():
        fields["payment_method"] = "Cash"
    elif "diners" in text.lower():
        fields["payment_method"] = "Diners"
    elif "amex" in text.lower():
        fields["payment_method"] = "AMEX"

    return fields

# ---------- BACKEND: Database ---------- #
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_name TEXT,
            merchant_name TEXT,
            amount TEXT,
            date TEXT,
            time TEXT,
            currency TEXT,
            payment_method TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT,
            receipt_ids TEXT,
            status TEXT DEFAULT 'Not Started'
        )
    """)
    conn.commit()
    conn.close()

def save_to_db(data_dict):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(f"""
        INSERT INTO {TABLE_NAME} 
        (receipt_name, merchant_name, amount, date, time, currency, payment_method)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data_dict["receipt_name"], data_dict["merchant_name"], data_dict["amount"],
        data_dict["date"], data_dict["time"], data_dict["currency"], data_dict["payment_method"]
    ))
    conn.commit()
    conn.close()

def fetch_all():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(f"SELECT * FROM {TABLE_NAME}", conn)
    conn.close()
    return df

def delete_receipt(receipt_name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(f"DELETE FROM {TABLE_NAME} WHERE receipt_name = ?", (receipt_name,))
    conn.commit()
    conn.close()

def submit_to_report(report_name, selected_ids):
    if not report_name.strip():
        return "⚠️ Please enter a report name."
    if not selected_ids:
        return "⚠️ Please select at least one receipt ID."

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO reports (report_name, receipt_ids, status) VALUES (?, ?, ?)", 
              (report_name, ",".join(map(str, selected_ids)), "Not Started"))
    conn.commit()
    conn.close()
    return f"✅ Report '{report_name}' created with receipts: {selected_ids}"

def fetch_report_names():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT id, report_name FROM reports WHERE status = 'Not Started'", conn)
    conn.close()
    return [f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()]

def submit_report_to_accountant(report_entry):
    if not report_entry:
        return "⚠️ Please select a report to submit."
    report_id = report_entry.split(" - ")[0]
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE reports SET status = 'Submitted' WHERE id = ?", (report_id,))
    conn.commit()
    conn.close()
    return f"✅ Report {report_entry} submitted to accountant."

# ---------- BACKEND: Button Handlers ---------- #
def process_image(image, receipt_name_input):
    if not receipt_name_input.strip():
        return "Please enter receipt name.", None, None, None, None, None, None, None, None

    preprocessed = preprocess_image(image)
    ocr_text = pytesseract.image_to_string(preprocessed)
    fields = extract_fields(ocr_text)
    fields["receipt_name"] = receipt_name_input

    # ✅ Save preprocessed image to ./receipts/ folder
    import os
    os.makedirs("receipts", exist_ok=True)
    save_path = f"receipts/{receipt_name_input}.png"
    cv2.imwrite(save_path, preprocessed)

    return "", fields["receipt_name"], fields["merchant_name"], fields["amount"], fields["date"], fields["time"], fields["currency"], fields["payment_method"], preprocessed

def save_fields(name, merchant, amount, date, time, currency, payment_method):
    data = {
        "receipt_name": name,
        "merchant_name": merchant,
        "amount": amount,
        "date": date,
        "time": time,
        "currency": currency,
        "payment_method": payment_method
    }
    save_to_db(data)
    return f"✅ Receipt '{name}' saved to database."

def refresh_table():
    return gr.update(value=fetch_all())

def delete_selected(name):
    delete_receipt(name)
    return f"🗑️ Deleted receipt: {name}", fetch_all()

def get_receipt_ids():
    df = fetch_all()
    return [str(row["id"]) for _, row in df.iterrows()]

def refresh_report_dropdown():
    return gr.update(choices=fetch_report_names(), value=None)

# -------------------- FRONTEND (UI) -------------------- #
def ocr_tab():
    init_db()
    with gr.Tab("📸 Upload Receipts / Create Reports") as tab:
        gr.Markdown("## 📥 Upload Receipt Image and Extract Fields")

        with gr.Row():
            with gr.Column(scale=2):
                img_input = gr.Image(type="pil", label="Upload Receipt Image")
                receipt_name_input = gr.Textbox(label="Receipt Name", placeholder="e.g. macola_23jun")
                extract_btn = gr.Button("🔍 Extract Fields")
                status = gr.Textbox(label="Status", interactive=False)

            with gr.Column(scale=3):
                preprocessed_display = gr.Image(label="🖼️ Preprocessed Image Preview", interactive=False)

        gr.Markdown("### ✏️ Extracted Fields (Editable)")
        with gr.Row():
            receipt_name = gr.Textbox(label="Receipt Name")
            merchant = gr.Textbox(label="Merchant Name")
            amount = gr.Textbox(label="Amount")
        with gr.Row():
            date = gr.Textbox(label="Date")
            time = gr.Textbox(label="Time")
            currency = gr.Textbox(label="Currency")
            payment = gr.Textbox(label="Payment Method")

        save_btn = gr.Button("💾 Save to DB")

        with gr.Accordion("📋 View Saved Receipts", open=False):
            db_table = gr.Dataframe(
                value=pd.DataFrame(columns=["id", "receipt_name", "merchant_name", "amount", "date", "time", "currency", "payment_method"]),
                interactive=False, label="Saved Receipts"
            )
            with gr.Row():
                del_input = gr.Textbox(label="Enter Receipt Name to Delete")
                del_btn = gr.Button("❌ Delete Selected")
                refresh_btn = gr.Button("🔄 Refresh Table")
            del_status = gr.Textbox(label="Delete Status")

        gr.Markdown("## 📦 Group Receipts into Report")
        report_name_input = gr.Textbox(label="New Report Name", placeholder="e.g. Europe_TaxJune")
        receipt_ids_dropdown = gr.CheckboxGroup(choices=[], label="Select Receipt IDs")
        submit_report_btn = gr.Button("📨 Create Report")
        submit_status = gr.Textbox(label="Report Status", interactive=False)

        gr.Markdown("## 📤 Submit Report to Accountant")
        report_submit_dropdown = gr.Dropdown(label="Select Report to Submit", choices=[], interactive=True)
        submit_to_accountant_btn = gr.Button("✅ Submit Report")
        submit_update_status = gr.Textbox(label="Submission Status", interactive=False)

        # ---------- BUTTON LOGIC ---------- #
        extract_btn.click(
            fn=process_image,
            inputs=[img_input, receipt_name_input],
            outputs=[status, receipt_name, merchant, amount, date, time, currency, payment, preprocessed_display]
        )
        save_btn.click(fn=save_fields, inputs=[receipt_name, merchant, amount, date, time, currency, payment], outputs=status)
        refresh_btn.click(fn=refresh_table, outputs=db_table)
        del_btn.click(fn=delete_selected, inputs=del_input, outputs=[del_status, db_table])

        refresh_btn.click(fn=lambda: gr.update(choices=get_receipt_ids(), value=[]), outputs=receipt_ids_dropdown)
        submit_report_btn.click(fn=submit_to_report, inputs=[report_name_input, receipt_ids_dropdown], outputs=submit_status)\
                         .then(fn=refresh_report_dropdown, outputs=report_submit_dropdown)
        refresh_btn.click(fn=refresh_report_dropdown, outputs=report_submit_dropdown)
        submit_to_accountant_btn.click(fn=submit_report_to_accountant, inputs=report_submit_dropdown, outputs=submit_update_status)

    return tab