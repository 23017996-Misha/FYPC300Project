# import gradio as gr
# import sqlite3
# import pandas as pd
# import re

# DB_FILE = "receipts.db"

# def load_submitted_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT reports.id AS report_id, report_name, status
#         FROM reports
#         WHERE LOWER(status) = 'submitted for audit'
#     """, conn)
#     conn.close()
#     return df

# def load_matched_lines(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, matched_name, bank_date, bank_amount, currency,
#                payment_method, merchant_name, receipt_date,
#                receipt_amount, receipt_name, review_status, auditor_comment
#         FROM matched_reports
#         WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()
#     return df

# def update_line_review(line_id, decision, comment):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         UPDATE matched_reports
#         SET review_status = ?, auditor_comment = ?
#         WHERE id = ?
#     """, (decision, comment, line_id))
#     conn.commit()
#     conn.close()

# def finalize_report_if_all_approved(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT review_status FROM matched_reports WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()
#     statuses = df["review_status"].dropna().str.lower().tolist()
#     if statuses and all(s == "approved" for s in statuses):
#         conn = sqlite3.connect(DB_FILE)
#         cursor = conn.cursor()
#         cursor.execute("""
#             UPDATE reports SET status = 'Ready for Tax Filing' WHERE id = ?
#         """, (report_id,))
#         conn.commit()
#         conn.close()
#         return "✅ All items approved. Status updated to 'Ready for Tax Filing'."
#     return "⚠️ Not all items approved. Status unchanged."

# def match_status(field, bank_val, receipt_val):
#     if not bank_val or not receipt_val:
#         return "⚠️ Missing"

#     bank_val = str(bank_val).strip().lower()
#     receipt_val = str(receipt_val).strip().lower()

#     if field == "Amount":
#         try:
#             bank_amt = round(float(bank_val.replace(",", ".")), 2)
#             receipt_amt = round(float(receipt_val.replace(",", ".")), 2)
#             return "✅" if bank_amt == receipt_amt else "❌"
#         except:
#             return "❌"
#     elif field == "Date":
#         return "✅" if re.sub(r"[^\d]", "", bank_val)[-6:] in re.sub(r"[^\d]", "", receipt_val) else "❌"
#     elif field == "Merchant":
#         return "✅" if bank_val == receipt_val else "⚠️ Slight mismatch" if bank_val in receipt_val or receipt_val in bank_val else "❌"
#     else:
#         return "✅" if bank_val == receipt_val else "❌"

# def get_comparison_row(field, bank_val, receipt_val):
#     status = match_status(field, bank_val, receipt_val)
#     return [field, bank_val, receipt_val, status]

# def auditor_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧩 Auditor Review Dashboard")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="🔍 Select Submitted Report", choices=[])
#             load_btn = gr.Button("🔄 Load Reports")

#         audit_table = gr.Dataframe(
#             headers=[
#                 "Line ID", "Bank Date", "Bank Amount", "Merchant", "Receipt Name",
#                 "Receipt Date", "Receipt Amount", "Review Status", "Auditor Comment"
#             ],
#             interactive=False
#         )

#         gr.Markdown("### 📊 Best Matched Field Comparison (Auto-fills based on Line ID)")
#         comparison_table = gr.Dataframe(
#             value=pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"]),
#             headers=["Field", "Bank Value", "Receipt Value", "Match"],
#             interactive=False,
#             row_count=6,
#             col_count=(4, "fixed")
#         )

#         gr.Markdown("### 🗂️ Review Selected Line Item")
#         with gr.Row():
#             line_id = gr.Number(label="Line ID (auto-filled)", interactive=False)
#             decision = gr.Radio(["Approved", "Clarification Required", "Rejected"], label="Decision")
#         comment_box = gr.Textbox(label="Optional Comment (for Clarification/Rejected)")

#         review_btn = gr.Button("✅ Submit Line Decision")
#         review_msg = gr.Textbox(label="Review Update", interactive=False)

#         finalize_btn = gr.Button("📤 Finalize Report Review")
#         finalize_msg = gr.Textbox(label="Final Status Update", interactive=False)

#         matched_cache = {}

#         def refresh_dropdown():
#             df = load_submitted_reports()
#             return gr.update(choices=[f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def load_selected_report(report_label):
#             if not report_label:
#                 return []
#             report_id = int(report_label.split(" - ")[0])
#             df = load_matched_lines(report_id)
#             matched_cache["df"] = df
#             matched_cache["report_id"] = report_id
#             rows = []
#             for _, row in df.iterrows():
#                 rows.append([
#                     row["id"],
#                     row["bank_date"],
#                     row["bank_amount"],
#                     row["merchant_name"],
#                     row["receipt_name"],
#                     row["receipt_date"],
#                     row["receipt_amount"],
#                     row.get("review_status", ""),
#                     row.get("auditor_comment", "")
#                 ])
#             return rows

#         def handle_row_click(evt: gr.SelectData):
#             df = matched_cache.get("df", pd.DataFrame())
#             if df.empty:
#                 return None, pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"])

#             idx = evt.index[0]
#             row = df.iloc[idx]
#             line_id_val = int(row["id"])

#             rows = [
#                 get_comparison_row("Merchant", row["merchant_name"], row["receipt_name"]),
#                 get_comparison_row("Amount", row["bank_amount"], row["receipt_amount"]),
#                 get_comparison_row("Date", row["bank_date"], row["receipt_date"]),
#                 get_comparison_row("Currency", row["currency"], row["currency"]),
#                 get_comparison_row("Payment Method", row["payment_method"], row["payment_method"]),
#             ]
#             df_out = pd.DataFrame(rows, columns=["Field", "Bank Value", "Receipt Value", "Match"])
#             return line_id_val, df_out

#         def handle_line_review(report_label, line_id_val, decision_val, comment_val):
#             if not line_id_val or not decision_val:
#                 return "❌ Please select Line ID and a Decision."
#             update_line_review(int(line_id_val), decision_val, comment_val or "")
#             return f"✅ Line {int(line_id_val)} updated with decision: {decision_val}"

#         def handle_finalize(report_label):
#             if not report_label:
#                 return "❌ Select a report first."
#             report_id = int(report_label.split(" - ")[0])
#             return finalize_report_if_all_approved(report_id)

#         # Events
#         load_btn.click(fn=refresh_dropdown, outputs=report_dropdown)
#         report_dropdown.change(fn=load_selected_report, inputs=report_dropdown, outputs=audit_table)
#         audit_table.select(fn=handle_row_click, inputs=[], outputs=[line_id, comparison_table])
#         review_btn.click(fn=handle_line_review,
#                          inputs=[report_dropdown, line_id, decision, comment_box],
#                          outputs=review_msg)
#         finalize_btn.click(fn=handle_finalize,
#                            inputs=report_dropdown,
#                            outputs=finalize_msg)

#     return tab

# if __name__ == "__main__":
#     auditor_tab().launch()

# import sqlite3
# import pandas as pd
# import matplotlib.pyplot as plt
# import gradio as gr

# DB_FILE = "receipts.db"

# # ---------- INIT DB ---------- #
# def init_matched_reports_table():
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute('''
#         CREATE TABLE IF NOT EXISTS matched_reports (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             matched_name TEXT,
#             report_id INTEGER,
#             status TEXT DEFAULT 'Not Started',
#             assigned_to TEXT,
#             review_status TEXT,
#             auditor_comment TEXT,
#             final_status TEXT,
#             receipt_name TEXT,
#             bank_date TEXT,
#             bank_amount REAL,
#             bank_merchant TEXT,
#             receipt_date TEXT,
#             receipt_amount REAL,
#             receipt_merchant TEXT,
#             currency TEXT,
#             payment_method TEXT
#         )
#     ''')
#     conn.commit()
#     conn.close()

# # ---------- FETCHERS ---------- #
# def fetch_tasks():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT matched_name AS Customer, DATE('now') AS Date, status AS Completion
#         FROM matched_reports
#         WHERE status IN ('Submitted for Audit', 'Approved', 'Change Requested')
#     """, conn)
#     conn.close()
#     return df

# def fetch_auditor_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT DISTINCT report_id, matched_name
#         FROM matched_reports
#         WHERE status IN ('Submitted for Audit', 'Approved', 'Change Requested')
#     """, conn)
#     conn.close()
#     return [f"{row['report_id']} - {row['matched_name']}" for _, row in df.iterrows()]

# def fetch_receipts_in_report(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT DISTINCT receipt_name FROM matched_reports WHERE report_id = ?", conn, params=(report_id,))
#     conn.close()
#     return [r for r in df['receipt_name'].tolist()]

# def fetch_field_comparison(report_id, receipt_name):
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute("""
#         SELECT bank_date, receipt_date, 
#                bank_amount, receipt_amount,
#                bank_merchant, receipt_merchant,
#                currency, payment_method
#         FROM matched_reports
#         WHERE report_id = ? AND receipt_name = ?
#         LIMIT 1
#     """, (report_id, receipt_name))
#     row = c.fetchone()
#     conn.close()

#     if not row:
#         return pd.DataFrame()

#     bank_date, receipt_date, bank_amt, receipt_amt, bank_merch, receipt_merch, currency, pay_method = row

#     def match(a, b):
#         return "✅" if str(a).strip().lower() == str(b).strip().lower() else "❌"

#     df = pd.DataFrame([
#         ["Date", bank_date, receipt_date, match(bank_date, receipt_date)],
#         ["Amount", bank_amt, receipt_amt, match(bank_amt, receipt_amt)],
#         ["Merchant", bank_merch, receipt_merch, match(bank_merch, receipt_merch)],
#         ["Currency", currency, currency, "✅"],
#         ["Payment Method", pay_method, pay_method, "✅"]
#     ], columns=["Field", "Bank", "Receipt", "Match"])
#     return df

# def save_decision(report_id, receipt_name, decision, comment):
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute("""
#         UPDATE matched_reports
#         SET review_status = ?, auditor_comment = ?
#         WHERE report_id = ? AND receipt_name = ?
#     """, (decision, comment, report_id, receipt_name))
#     conn.commit()
#     conn.close()
#     return f"✅ Saved: {receipt_name} as {decision}"

# def finalize_review(report_str):
#     if not report_str:
#         return "❌ Please select a report."
#     report_id = int(report_str.split(" - ")[0])
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()

#     c.execute("SELECT review_status FROM matched_reports WHERE report_id = ?", (report_id,))
#     statuses = [r[0].lower() for r in c.fetchall()]
#     if not statuses:
#         return "❌ No line items reviewed."

#     if any(s in ['rejected with clarification'] for s in statuses):
#         c.execute("UPDATE matched_reports SET status = 'Change Requested', assigned_to = NULL WHERE report_id = ?", (report_id,))
#         conn.commit()
#         return "⚠️ Some rejected. Sent back to Accountant."
#     else:
#         c.execute("UPDATE matched_reports SET status = 'Approved', final_status = 'Ready for Tax Filing' WHERE report_id = ?", (report_id,))
#         conn.commit()
#         return "✅ Approved! Ready for Tax Filing."

# def engagement_chart():
#     statuses = ['Not Started', 'In Progress', 'Submitted', 'Approved', 'Change Requested']
#     counts = []
#     conn = sqlite3.connect(DB_FILE)
#     for status in statuses:
#         c = conn.cursor()
#         c.execute("SELECT COUNT(*) FROM matched_reports WHERE status = ? OR final_status = ?", (status, status))
#         counts.append(c.fetchone()[0])
#     conn.close()
#     fig, ax = plt.subplots()
#     ax.bar(statuses, counts, color='slategray')
#     ax.set_ylabel("Count")
#     ax.set_title("Audit Engagement Status")
#     return fig

# # ---------- UI ---------- #
# def auditor_tab(session_data):
#     init_matched_reports_table()

#     with gr.Blocks() as tab:
#         gr.Markdown("## 👨‍⚖️ Auditor Dashboard")

#         gr.Markdown("### 🌟 Tasks Assigned to Me")
#         my_tasks = gr.Dataframe(interactive=False)

#         gr.Markdown("### 🧑‍🤝‍🧑 Team Tasks")
#         team_tasks = gr.Dataframe(interactive=False)

#         chart = gr.Plot()
#         refresh_btn = gr.Button("🔄 Refresh")

#         gr.Markdown("### 🧾 Review & Decision")
#         with gr.Row():
#             report_dd = gr.Dropdown(label="Select Matched Report", choices=[], interactive=True)
#             receipt_dd = gr.Dropdown(label="Select Receipt", choices=[], interactive=True)

#         field_table = gr.Dataframe(label="🧮 Field-by-Field Comparison", interactive=False)

#         decision_dd = gr.Dropdown(choices=["Approved", "Rejected with Clarification"], label="Decision")
#         comment = gr.Textbox(label="Comment (if any)")

#         save_btn = gr.Button("💾 Save")
#         status_out = gr.Textbox(label="Status", interactive=False)

#         gr.Markdown("### 📊 Summary Table")
#         summary_table = gr.Dataframe(interactive=False)

#         submit_btn = gr.Button("✅ Submit Final Review")

#         # ---------- Logic ---------- #
#         def refresh():
#             return fetch_tasks(), fetch_tasks(), engagement_chart(), gr.update(choices=fetch_auditor_reports()), pd.DataFrame()

#         def update_receipts_and_summary(report_str):
#             if not report_str:
#                 return gr.update(choices=[]), pd.DataFrame()
#             report_id = int(report_str.split(" - ")[0])
#             receipt_list = fetch_receipts_in_report(report_id)

#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT id AS RowID, receipt_name AS Line_Item,
#                        COALESCE(review_status, '') AS Decision,
#                        COALESCE(auditor_comment, '') AS Comment
#                 FROM matched_reports
#                 WHERE report_id = ?
#             """, conn, params=(report_id,))
#             conn.close()
#             return gr.update(choices=receipt_list), df

#         def show_comparison(report_str, receipt_name):
#             if not report_str or not receipt_name:
#                 return pd.DataFrame()
#             report_id = int(report_str.split(" - ")[0])
#             return fetch_field_comparison(report_id, receipt_name)

#         def save_action(report_str, receipt_name, decision, comment):
#             if not report_str or not receipt_name:
#                 return "❌ Please select both report and receipt.", gr.update()
#             report_id = int(report_str.split(" - ")[0])
#             msg = save_decision(report_id, receipt_name, decision, comment)

#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT id AS RowID, receipt_name AS Line_Item,
#                        COALESCE(review_status, '') AS Decision,
#                        COALESCE(auditor_comment, '') AS Comment
#                 FROM matched_reports
#                 WHERE report_id = ?
#             """, conn, params=(report_id,))
#             conn.close()
#             return msg, df

#         def finalize(report_str):
#             msg = finalize_review(report_str)
#             if report_str:
#                 report_id = int(report_str.split(" - ")[0])
#                 conn = sqlite3.connect(DB_FILE)
#                 df = pd.read_sql_query("""
#                     SELECT id AS RowID, receipt_name AS Line_Item,
#                            COALESCE(review_status, '') AS Decision,
#                            COALESCE(auditor_comment, '') AS Comment
#                     FROM matched_reports
#                     WHERE report_id = ?
#                 """, conn, params=(report_id,))
#                 conn.close()
#                 return msg, df
#             return msg, pd.DataFrame()

#         # ---------- Bindings ---------- #
#         refresh_btn.click(fn=refresh, outputs=[my_tasks, team_tasks, chart, report_dd, summary_table])
#         report_dd.change(fn=update_receipts_and_summary, inputs=report_dd, outputs=[receipt_dd, summary_table])
#         receipt_dd.change(fn=show_comparison, inputs=[report_dd, receipt_dd], outputs=field_table)
#         save_btn.click(fn=save_action, inputs=[report_dd, receipt_dd, decision_dd, comment], outputs=[status_out, summary_table])
#         submit_btn.click(fn=finalize, inputs=report_dd, outputs=[status_out, summary_table])

#     return tab

# import gradio as gr
# import sqlite3
# import pandas as pd
# import re

# DB_FILE = "receipts.db"

# # ---------------- Fetch Auditor Tasks ---------------- #
# def fetch_auditor_tasks():
#     conn = sqlite3.connect(DB_FILE)
#     submitted = pd.read_sql_query("""
#         SELECT matched_name, bank_date, bank_amount, status
#         FROM matched_reports
#         WHERE status = 'Submitted for Audit'
#     """, conn)
#     team = pd.read_sql_query("""
#         SELECT matched_name, bank_date, bank_amount, status
#         FROM matched_reports
#         WHERE status != 'Submitted for Audit'
#     """, conn)
#     conn.close()
#     return submitted, team

# # ---------------- Core DB Functions ---------------- #
# def load_submitted_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT reports.id AS report_id, report_name, status
#         FROM reports
#         WHERE LOWER(status) = 'submitted for audit'
#     """, conn)
#     conn.close()
#     return df

# def load_matched_lines(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, matched_name, bank_date, bank_amount, currency,
#                payment_method, merchant_name, receipt_date,
#                receipt_amount, receipt_name, review_status, auditor_comment
#         FROM matched_reports
#         WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()
#     return df

# def update_line_review(line_id, decision, comment):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         UPDATE matched_reports
#         SET review_status = ?, auditor_comment = ?
#         WHERE id = ?
#     """, (decision, comment, line_id))
#     conn.commit()
#     conn.close()

# def finalize_report_if_all_approved(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, review_status FROM matched_reports WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()

#     statuses = df["review_status"].dropna().str.lower().tolist()

#     if not statuses:
#         return "⚠️ No reviewed items. Status unchanged."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     if all(s == "approved" for s in statuses):
#         cursor.execute("UPDATE reports SET status = 'Ready for Tax Filing' WHERE id = ?", (report_id,))
#         cursor.execute("UPDATE matched_reports SET status = 'Approved' WHERE report_id = ?", (report_id,))
#         msg = "✅ All items approved. Status updated to 'Ready for Tax Filing'."
#     else:
#         cursor.execute("UPDATE reports SET status = 'Change Requested' WHERE id = ?", (report_id,))
#         cursor.execute("UPDATE matched_reports SET status = 'Change Requested' WHERE report_id = ?", (report_id,))
#         msg = "🔁 Some items need clarification or were rejected. Sent back to Accountant."

#     conn.commit()
#     conn.close()
#     return msg

# # ---------------- Matching Logic ---------------- #
# def match_status(field, bank_val, receipt_val):
#     if not bank_val or not receipt_val:
#         return "⚠️ Missing"

#     bank_val = str(bank_val).strip().lower()
#     receipt_val = str(receipt_val).strip().lower()

#     if field == "Amount":
#         try:
#             bank_amt = round(float(bank_val.replace(",", ".")), 2)
#             receipt_amt = round(float(receipt_val.replace(",", ".")), 2)
#             return "✅" if bank_amt == receipt_amt else "❌"
#         except:
#             return "❌"
#     elif field == "Date":
#         try:
#             bank_date = pd.to_datetime(bank_val, dayfirst=True)
#             receipt_date = pd.to_datetime(receipt_val, dayfirst=True)
#             return "✅" if bank_date == receipt_date else "❌"
#         except:
#             return "⚠️"
#     elif field == "Merchant":
#         return "✅" if bank_val == receipt_val else "⚠️" if bank_val in receipt_val or receipt_val in bank_val else "❌"
#     else:
#         return "✅" if bank_val == receipt_val else "❌"

# def get_comparison_rows(row):
#     return [
#         ["Merchant", row["merchant_name"], row["receipt_name"], match_status("Merchant", row["merchant_name"], row["receipt_name"])],
#         ["Amount", row["bank_amount"], row["receipt_amount"], match_status("Amount", row["bank_amount"], row["receipt_amount"])],
#         ["Date", row["bank_date"], row["receipt_date"], match_status("Date", row["bank_date"], row["receipt_date"])],
#         ["Currency", row["currency"], row["currency"], "✅"],
#         ["Payment Method", row["payment_method"], row["payment_method"], "✅"]
#     ]

# # ---------------- Gradio UI ---------------- #
# def auditor_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧩 Auditor Review Dashboard")

#         gr.Markdown("### 🧑‍💼 Tasks Assigned to Me")
#         tasks_me = gr.Dataframe(headers=["Matched Name", "Bank Date", "Amount", "Status"], interactive=False)

#         gr.Markdown("### 👥 Tasks Assigned to My Team")
#         tasks_team = gr.Dataframe(headers=["Matched Name", "Bank Date", "Amount", "Status"], interactive=False)

#         refresh_tasks = gr.Button("🔄 Refresh Task Tables")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="🔍 Select Submitted Report", choices=[], interactive=True)
#             load_btn = gr.Button("🔄 Load Reports")

#         audit_table = gr.Dataframe(
#             headers=[
#                 "Line ID", "Bank Date", "Bank Amount", "Merchant", "Receipt Name",
#                 "Receipt Date", "Receipt Amount", "Review Status", "Auditor Comment"
#             ],
#             interactive=False,
#             label="📋 Matched Lines"
#         )

#         gr.Markdown("### 📊 Field-by-Field Comparison")
#         comparison_table = gr.Dataframe(
#             value=pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"]),
#             headers=["Field", "Bank Value", "Receipt Value", "Match"],
#             interactive=False,
#             row_count=6,
#             col_count=(4, "fixed")
#         )

#         gr.Markdown("### 🗂️ Review This Line Item")
#         with gr.Row():
#             line_id = gr.Number(label="Line ID (auto-filled)", interactive=False)
#             decision = gr.Radio(["Approved", "Clarification Required", "Rejected"], label="Decision")
#         comment_box = gr.Textbox(label="Optional Comment")

#         review_btn = gr.Button("✅ Submit Line Decision")
#         review_msg = gr.Textbox(label="Review Update", interactive=False)

#         finalize_btn = gr.Button("📤 Finalize Report Review")
#         finalize_msg = gr.Textbox(label="Final Status Update", interactive=False)

#         matched_cache = {}

#         def refresh_dropdown():
#             df = load_submitted_reports()
#             choices = [f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()]
#             return gr.update(choices=choices)

#         def load_selected_report(report_label):
#             if not report_label:
#                 return []
#             report_id = int(report_label.split(" - ")[0])
#             df = load_matched_lines(report_id)
#             matched_cache["df"] = df
#             matched_cache["report_id"] = report_id
#             return [
#                 [
#                     row["id"],
#                     row["bank_date"],
#                     row["bank_amount"],
#                     row["merchant_name"],
#                     row["receipt_name"],
#                     row["receipt_date"],
#                     row["receipt_amount"],
#                     row.get("review_status", ""),
#                     row.get("auditor_comment", "")
#                 ]
#                 for _, row in df.iterrows()
#             ]

#         def handle_row_click(evt: gr.SelectData):
#             df = matched_cache.get("df", pd.DataFrame())
#             if df.empty:
#                 return None, pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"])

#             idx = evt.index[0]
#             row = df.iloc[idx]
#             matched_cache["selected_index"] = idx
#             return int(row["id"]), pd.DataFrame(get_comparison_rows(row), columns=["Field", "Bank Value", "Receipt Value", "Match"])

#         def handle_line_review(report_label, line_id_val, decision_val, comment_val):
#             if not line_id_val or not decision_val:
#                 return "❌ Please select Line ID and a Decision."
#             update_line_review(int(line_id_val), decision_val, comment_val or "")
#             return f"✅ Line {int(line_id_val)} updated with decision: {decision_val}"

#         def handle_finalize(report_label):
#             if not report_label:
#                 return "❌ Select a report first."
#             report_id = int(report_label.split(" - ")[0])
#             return finalize_report_if_all_approved(report_id)

#         # Bind events
#         refresh_tasks.click(fn=fetch_auditor_tasks, outputs=[tasks_me, tasks_team])
#         load_btn.click(fn=refresh_dropdown, outputs=report_dropdown)
#         report_dropdown.change(fn=load_selected_report, inputs=report_dropdown, outputs=audit_table)
#         audit_table.select(fn=handle_row_click, inputs=[], outputs=[line_id, comparison_table])
#         review_btn.click(fn=handle_line_review, inputs=[report_dropdown, line_id, decision, comment_box], outputs=review_msg)
#         finalize_btn.click(fn=handle_finalize, inputs=report_dropdown, outputs=finalize_msg)

#     return tab

# if __name__ == "__main__":
#     auditor_tab().launch()

# import gradio as gr
# import sqlite3
# import pandas as pd

# DB_FILE = "receipts.db"

# # ------------------- Helpers ------------------- #
# def fetch_auditor_tasks():
#     conn = sqlite3.connect(DB_FILE)

#     assigned_me = pd.read_sql_query("""
#         SELECT matched_name, bank_date, bank_amount, review_status
#         FROM matched_reports
#         WHERE review_status IS NULL OR TRIM(review_status) = ''
#     """, conn)

#     assigned_team = pd.read_sql_query("""
#         SELECT matched_name, bank_date, bank_amount, review_status
#         FROM matched_reports
#         WHERE TRIM(review_status) != ''
#     """, conn)

#     conn.close()
#     return assigned_me, assigned_team

# def load_submitted_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT reports.id AS report_id, report_name, status
#         FROM reports
#         WHERE LOWER(status) = 'submitted for audit'
#     """, conn)
#     conn.close()
#     return df

# def load_matched_lines(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, matched_name, bank_date, bank_amount, currency,
#                payment_method, merchant_name, receipt_date,
#                receipt_amount, receipt_name, review_status, auditor_comment
#         FROM matched_reports
#         WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()
#     return df

# def update_line_review(line_id, decision, comment):
#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         UPDATE matched_reports
#         SET review_status = ?, auditor_comment = ?
#         WHERE id = ?
#     """, (decision, comment, line_id))
#     conn.commit()
#     conn.close()

# def finalize_report_if_all_approved(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, review_status FROM matched_reports WHERE report_id = ?
#     """, conn, params=(report_id,))
#     conn.close()

#     statuses = df["review_status"].dropna().str.lower().tolist()

#     if not statuses:
#         return "⚠️ No reviewed items. Status unchanged."

#     if all(s == "approved" for s in statuses):
#         conn = sqlite3.connect(DB_FILE)
#         cursor = conn.cursor()
#         cursor.execute("UPDATE reports SET status = 'Ready for Tax Filing' WHERE id = ?", (report_id,))
#         cursor.execute("UPDATE matched_reports SET status = 'Approved' WHERE report_id = ?", (report_id,))
#         conn.commit()
#         conn.close()
#         return "✅ All items approved. Status updated to 'Ready for Tax Filing'."
#     else:
#         conn = sqlite3.connect(DB_FILE)
#         cursor = conn.cursor()
#         cursor.execute("UPDATE reports SET status = 'Change Requested' WHERE id = ?", (report_id,))
#         cursor.execute("UPDATE matched_reports SET status = 'Change Requested' WHERE report_id = ?", (report_id,))
#         conn.commit()
#         conn.close()
#         return "🔁 Some items need clarification or were rejected. Sent back to Accountant."

# # ------------------- Matching ------------------- #
# def match_status(field, bank_val, receipt_val):
#     if not bank_val or not receipt_val:
#         return "⚠️ Missing"
#     bank_val = str(bank_val).strip().lower()
#     receipt_val = str(receipt_val).strip().lower()

#     if field == "Amount":
#         try:
#             return "✅" if round(float(bank_val.replace(",", ".")), 2) == round(float(receipt_val.replace(",", ".")), 2) else "❌"
#         except:
#             return "❌"
#     elif field == "Date":
#         try:
#             return "✅" if pd.to_datetime(bank_val, dayfirst=True) == pd.to_datetime(receipt_val, dayfirst=True) else "❌"
#         except:
#             return "⚠️"
#     elif field == "Merchant":
#         return "✅" if bank_val == receipt_val else "⚠️" if bank_val in receipt_val or receipt_val in bank_val else "❌"
#     else:
#         return "✅" if bank_val == receipt_val else "❌"

# def get_comparison_rows(row):
#     return [
#         ["Merchant", row["merchant_name"], row["receipt_name"], match_status("Merchant", row["merchant_name"], row["receipt_name"])],
#         ["Amount", row["bank_amount"], row["receipt_amount"], match_status("Amount", row["bank_amount"], row["receipt_amount"])],
#         ["Date", row["bank_date"], row["receipt_date"], match_status("Date", row["bank_date"], row["receipt_date"])],
#         ["Currency", row["currency"], row["currency"], "✅"],
#         ["Payment Method", row["payment_method"], row["payment_method"], "✅"]
#     ]

# # ------------------- Gradio UI ------------------- #
# def auditor_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧩 Auditor Review Dashboard")

#         tasks_me = gr.Dataframe(headers=["matched_name", "bank_date", "bank_amount", "status"], interactive=False, label="🧑‍💼 Tasks Assigned to Me")
#         tasks_team = gr.Dataframe(headers=["matched_name", "bank_date", "bank_amount", "status"], interactive=False, label="👥 Tasks Assigned to My Team")
#         refresh_tasks = gr.Button("🔄 Refresh Task Tables")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="🔍 Select Submitted Report", choices=[], interactive=True)
#             load_btn = gr.Button("🔄 Load Reports")

#         audit_table = gr.Dataframe(
#             headers=[
#                 "Line ID", "Bank Date", "Bank Amount", "Merchant", "Receipt Name",
#                 "Receipt Date", "Receipt Amount", "Review Status", "Auditor Comment"
#             ],
#             interactive=False,
#             label="📋 Matched Lines"
#         )

#         gr.Markdown("### 📊 Field-by-Field Comparison")
#         comparison_table = gr.Dataframe(
#             value=pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"]),
#             headers=["Field", "Bank Value", "Receipt Value", "Match"],
#             interactive=False,
#             row_count=6,
#             col_count=(4, "fixed")
#         )

#         gr.Markdown("### 🗂️ Review This Line Item")
#         with gr.Row():
#             line_id = gr.Number(label="Line ID (auto-filled)", interactive=False)
#             decision = gr.Radio(["Approved", "Clarification Required", "Rejected"], label="Decision")
#         comment_box = gr.Textbox(label="Optional Comment")
#         review_btn = gr.Button("✅ Submit Line Decision")
#         review_msg = gr.Textbox(label="Review Update", interactive=False)

#         finalize_btn = gr.Button("📤 Finalize Report Review")
#         finalize_msg = gr.Textbox(label="Final Status Update", interactive=False)

#         matched_cache = {}

#         def refresh_dropdown():
#             df = load_submitted_reports()
#             choices = [f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()]
#             return gr.update(choices=choices)

#         def load_selected_report(report_label):
#             if not report_label:
#                 return []
#             report_id = int(report_label.split(" - ")[0])
#             df = load_matched_lines(report_id)
#             matched_cache["df"] = df
#             matched_cache["report_id"] = report_id
#             return [
#                 [
#                     row["id"], row["bank_date"], row["bank_amount"], row["merchant_name"],
#                     row["receipt_name"], row["receipt_date"], row["receipt_amount"],
#                     row.get("review_status", ""), row.get("auditor_comment", "")
#                 ]
#                 for _, row in df.iterrows()
#             ]

#         def handle_row_click(evt: gr.SelectData):
#             df = matched_cache.get("df", pd.DataFrame())
#             if df.empty:
#                 return None, pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"])
#             idx = evt.index[0]
#             row = df.iloc[idx]
#             matched_cache["selected_index"] = idx
#             return int(row["id"]), pd.DataFrame(get_comparison_rows(row), columns=["Field", "Bank Value", "Receipt Value", "Match"])

#         def handle_line_review(report_label, line_id_val, decision_val, comment_val):
#             if not line_id_val or not decision_val:
#                 return "❌ Please select Line ID and a Decision."
#             update_line_review(int(line_id_val), decision_val, comment_val or "")
#             conn = sqlite3.connect(DB_FILE)
#             cursor = conn.cursor()
#             cursor.execute("""
#                 UPDATE matched_reports
#                 SET status = ?
#                 WHERE id = ?
#             """, (decision_val, int(line_id_val)))
#             conn.commit()
#             conn.close()

#             # Refresh the cached DataFrame
#             report_id = int(report_label.split(" - ")[0])
#             df = load_matched_lines(report_id)
#             matched_cache["df"] = df
#             return (
#                 f"✅ Line {int(line_id_val)} updated with decision: {decision_val}",
#                 [
#                     [
#                         row["id"], row["bank_date"], row["bank_amount"], row["merchant_name"],
#                         row["receipt_name"], row["receipt_date"], row["receipt_amount"],
#                         row.get("review_status", ""), row.get("auditor_comment", "")
#                     ]
#                     for _, row in df.iterrows()
#                 ]
#             )

#         def handle_finalize(report_label):
#             if not report_label:
#                 return "❌ Select a report first."
#             report_id = int(report_label.split(" - ")[0])
#             return finalize_report_if_all_approved(report_id)

#         # Event Bindings
#         refresh_tasks.click(fn=fetch_auditor_tasks, outputs=[tasks_me, tasks_team])
#         load_btn.click(fn=refresh_dropdown, outputs=report_dropdown)
#         report_dropdown.change(fn=load_selected_report, inputs=report_dropdown, outputs=audit_table)
#         audit_table.select(fn=handle_row_click, inputs=[], outputs=[line_id, comparison_table])
#         review_btn.click(
#             fn=handle_line_review,
#             inputs=[report_dropdown, line_id, decision, comment_box],
#             outputs=[review_msg, audit_table]  # <- returns both message and updated table
#         )
#         finalize_btn.click(fn=handle_finalize, inputs=report_dropdown, outputs=finalize_msg)

#     return tab

import gradio as gr
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_FILE = "receipts.db"

# ------------------- Helpers ------------------- #
def fetch_auditor_tasks():
    conn = sqlite3.connect(DB_FILE)

    assigned_me = pd.read_sql_query("""
        SELECT matched_name, bank_date, bank_amount, 
        COALESCE(review_status, 'Pending') AS review_status
        FROM matched_reports
        WHERE TRIM(status) IN ('Submitted for Audit', 'Re-submitted')
    """, conn)

    assigned_team = pd.read_sql_query("""
        SELECT matched_name, bank_date, bank_amount, review_status
        FROM matched_reports
        WHERE TRIM(review_status) != ''
    """, conn)

    conn.close()
    return assigned_me, assigned_team

def load_submitted_reports():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("""
        SELECT reports.id AS report_id, report_name, status
        FROM reports
        WHERE LOWER(status) IN ('submitted for audit', 're-submitted')
    """, conn)
    conn.close()
    return df

def load_matched_lines(report_id):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("""
        SELECT id, matched_name, bank_date, bank_amount, currency,
               payment_method, merchant_name, receipt_date,
               receipt_amount, receipt_name, review_status, auditor_comment
        FROM matched_reports
        WHERE report_id = ?
    """, conn, params=(report_id,))
    conn.close()
    return df

def update_line_review(line_id, decision, comment):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE matched_reports
        SET review_status = ?, auditor_comment = ?
        WHERE id = ?
    """, (decision, comment, line_id))
    conn.commit()
    conn.close()

def finalize_report_if_all_approved(report_id):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("""
        SELECT id, review_status FROM matched_reports WHERE report_id = ?
    """, conn, params=(report_id,))
    conn.close()

    statuses = df["review_status"].dropna().str.lower().tolist()

    if not statuses:
        return "⚠️ No reviewed items. Status unchanged."

    if all(s == "approved" for s in statuses):
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("UPDATE reports SET status = 'Ready for Tax Filing' WHERE id = ?", (report_id,))
        cursor.execute("UPDATE matched_reports SET status = 'Approved' WHERE report_id = ?", (report_id,))
        conn.commit()
        conn.close()
        return "✅ All items approved. Status updated to 'Ready for Tax Filing'."
    else:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("UPDATE reports SET status = 'Change Requested' WHERE id = ?", (report_id,))
        cursor.execute("UPDATE matched_reports SET status = 'Change Requested' WHERE report_id = ?", (report_id,))
        conn.commit()
        conn.close()
        return "🔁 Some items need clarification or were rejected. Sent back to Accountant."

# ------------------- Engagement Chart ------------------- #
def generate_engagement_chart():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT review_status FROM matched_reports", conn)
    conn.close()

    status_counts = df["review_status"].fillna("Pending").str.strip().value_counts()

    fig, ax = plt.subplots(figsize=(5, 3))
    colors = ["#4CAF50", "#FFC107", "#2196F3"]
    ax.pie(status_counts.values, labels=status_counts.index, autopct="%1.1f%%", startangle=140, colors=colors)
    ax.set_title("📊 Engagement Status Overview")
    return fig

# ------------------- Matching ------------------- #
def match_status(field, bank_val, receipt_val):
    if not bank_val or not receipt_val:
        return "⚠️ Missing"
    bank_val = str(bank_val).strip().lower()
    receipt_val = str(receipt_val).strip().lower()

    if field == "Amount":
        try:
            return "✅" if round(float(bank_val.replace(",", ".")), 2) == round(float(receipt_val.replace(",", ".")), 2) else "❌"
        except:
            return "❌"
    elif field == "Date":
        try:
            return "✅" if pd.to_datetime(bank_val, dayfirst=True) == pd.to_datetime(receipt_val, dayfirst=True) else "❌"
        except:
            return "⚠️"
    elif field == "Merchant":
        return "✅" if bank_val == receipt_val else "⚠️" if bank_val in receipt_val or receipt_val in bank_val else "❌"
    else:
        return "✅" if bank_val == receipt_val else "❌"

def get_comparison_rows(row):
    return [
        ["Merchant", row["merchant_name"], row["receipt_name"], match_status("Merchant", row["merchant_name"], row["receipt_name"])],
        ["Amount", row["bank_amount"], row["receipt_amount"], match_status("Amount", row["bank_amount"], row["receipt_amount"])],
        ["Date", row["bank_date"], row["receipt_date"], match_status("Date", row["bank_date"], row["receipt_date"])],
        ["Currency", row["currency"], row["currency"], "✅"],
        ["Payment Method", row["payment_method"], row["payment_method"], "✅"]
    ]

# ------------------- Gradio UI ------------------- #
def auditor_tab():
    with gr.Blocks() as tab:
        gr.Markdown("## 🧩 Auditor Review Dashboard")

        engagement_chart = gr.Plot(label="Engagement Overview")
        chart_btn = gr.Button("🔄 Refresh Chart")

        tasks_me = gr.Dataframe(headers=["matched_name", "bank_date", "bank_amount", "status"], interactive=False, label="🧑‍💼 Tasks Assigned to Me")
        tasks_team = gr.Dataframe(headers=["matched_name", "bank_date", "bank_amount", "status"], interactive=False, label="👥 Tasks Assigned to My Team")
        refresh_tasks = gr.Button("🔄 Refresh Task Tables")

        with gr.Row():
            report_dropdown = gr.Dropdown(label="🔍 Select Submitted Report", choices=[], interactive=True)
            load_btn = gr.Button("🔄 Load Reports")

        audit_table = gr.Dataframe(
            headers=[
                "Line ID", "Bank Date", "Bank Amount", "Merchant", "Receipt Name",
                "Receipt Date", "Receipt Amount", "Review Status", "Auditor Comment"
            ],
            interactive=False,
            label="📋 Matched Lines"
        )

        gr.Markdown("### 📊 Field-by-Field Comparison")
        comparison_table = gr.Dataframe(
            value=pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"]),
            headers=["Field", "Bank Value", "Receipt Value", "Match"],
            interactive=False,
            row_count=6,
            col_count=(4, "fixed")
        )

        gr.Markdown("### 🗂️ Review This Line Item")
        with gr.Row():
            line_id = gr.Number(label="Line ID (auto-filled)", interactive=False)
            decision = gr.Radio(["Approved", "Clarification Required", "Rejected"], label="Decision")
        comment_box = gr.Textbox(label="Optional Comment")
        review_btn = gr.Button("✅ Submit Line Decision")
        review_msg = gr.Textbox(label="Review Update", interactive=False)

        finalize_btn = gr.Button("📤 Finalize Report Review")
        finalize_msg = gr.Textbox(label="Final Status Update", interactive=False)

        matched_cache = {}

        def refresh_dropdown():
            df = load_submitted_reports()
            choices = [f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()]
            return gr.update(choices=choices)

        def load_selected_report(report_label):
            if not report_label:
                return []
            report_id = int(report_label.split(" - ")[0])
            df = load_matched_lines(report_id)
            matched_cache["df"] = df
            matched_cache["report_id"] = report_id
            return [
                [
                    row["id"], row["bank_date"], row["bank_amount"], row["merchant_name"],
                    row["receipt_name"], row["receipt_date"], row["receipt_amount"],
                    row.get("review_status", ""), row.get("auditor_comment", "")
                ]
                for _, row in df.iterrows()
            ]

        def handle_row_click(evt: gr.SelectData):
            df = matched_cache.get("df", pd.DataFrame())
            if df.empty:
                return None, pd.DataFrame(columns=["Field", "Bank Value", "Receipt Value", "Match"])
            idx = evt.index[0]
            row = df.iloc[idx]
            matched_cache["selected_index"] = idx
            return int(row["id"]), pd.DataFrame(get_comparison_rows(row), columns=["Field", "Bank Value", "Receipt Value", "Match"])

        def handle_line_review(report_label, line_id_val, decision_val, comment_val):
            if not line_id_val or not decision_val:
                return "❌ Please select Line ID and a Decision."
            update_line_review(int(line_id_val), decision_val, comment_val or "")
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE matched_reports
                SET status = ?
                WHERE id = ?
            """, (decision_val, int(line_id_val)))
            conn.commit()
            conn.close()
            
            # Refresh the cached DataFrame
            report_id = int(report_label.split(" - ")[0])
            df = load_matched_lines(report_id)
            matched_cache["df"] = df
            return (
                f"✅ Line {int(line_id_val)} updated with decision: {decision_val}",
                [
                    [
                        row["id"], row["bank_date"], row["bank_amount"], row["merchant_name"],
                        row["receipt_name"], row["receipt_date"], row["receipt_amount"],
                        row.get("review_status", ""), row.get("auditor_comment", "")
                    ]
                    for _, row in df.iterrows()
                ]
            )

        def handle_finalize(report_label):
            if not report_label:
                return "❌ Select a report first."
            report_id = int(report_label.split(" - ")[0])
            return finalize_report_if_all_approved(report_id)

        chart_btn.click(fn=generate_engagement_chart, outputs=engagement_chart)
        refresh_tasks.click(fn=fetch_auditor_tasks, outputs=[tasks_me, tasks_team])
        load_btn.click(fn=refresh_dropdown, outputs=report_dropdown)
        report_dropdown.change(fn=load_selected_report, inputs=report_dropdown, outputs=audit_table)
        audit_table.select(fn=handle_row_click, inputs=[], outputs=[line_id, comparison_table])
        review_btn.click(
            fn=handle_line_review,
            inputs=[report_dropdown, line_id, decision, comment_box],
            outputs=[review_msg, audit_table]
        )
        finalize_btn.click(fn=handle_finalize, inputs=report_dropdown, outputs=finalize_msg)

    return tab