# import gradio as gr 
# import sqlite3
# import pandas as pd

# DB_FILE = "receipts.db"

# # ---------------------- DB INIT ---------------------- #
# def init_report_db():
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute('''
#         CREATE TABLE IF NOT EXISTS reports (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             report_name TEXT,
#             receipt_ids TEXT,
#             status TEXT DEFAULT 'Not Started',
#             rejection_reason TEXT DEFAULT ''
#         )
#     ''')
#     conn.commit()
#     conn.close()

# # ---------------------- DB OPS ---------------------- #
# def fetch_receipt_ids():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, receipt_name FROM receipts ORDER BY id", conn)
#     conn.close()
#     return [f"{row['id']} - {row['receipt_name']}" for _, row in df.iterrows()]

# def save_new_report(report_name, selected_receipts):
#     if not report_name.strip() or not selected_receipts:
#         return "❌ Please enter a report name and select at least one receipt."
#     ids = [r.split(" - ")[0] for r in selected_receipts]
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute('''
#         INSERT INTO reports (report_name, receipt_ids, status)
#         VALUES (?, ?, ?)
#     ''', (report_name.strip(), ",".join(ids), "Not Started"))
#     conn.commit()
#     conn.close()
#     print("✅ Report saved to DB")
#     return "✅ Report created successfully!"

# def update_report_status(report_id, new_status, reason=""):
#     conn = sqlite3.connect(DB_FILE)
#     c = conn.cursor()
#     c.execute('''
#         UPDATE reports
#         SET status = ?, rejection_reason = ?
#         WHERE id = ?
#     ''', (new_status, reason, report_id))
#     conn.commit()
#     conn.close()
#     print(f"✅ DB Updated: Report {report_id} set to {new_status}")
#     return f"✅ Report {report_id} updated to '{new_status}'"

# def fetch_all_reports(status_filter="All"):
#     conn = sqlite3.connect(DB_FILE)
#     if status_filter == "All":
#         df = pd.read_sql_query("SELECT * FROM reports ORDER BY id", conn)
#     else:
#         df = pd.read_sql_query(
#             "SELECT * FROM reports WHERE LOWER(TRIM(status)) = LOWER(TRIM(?)) ORDER BY id",
#             conn,
#             params=(status_filter,)
#         )
#     conn.close()
#     return df

# # ---------------------- UI TAB ---------------------- #
# def report_tab():
#     init_report_db()

#     with gr.Blocks() as tab:
#         gr.Markdown("## 📋 Expense Reports")

#         # --- Report Creation --- #
#         with gr.Row():
#             report_name      = gr.Textbox(label="Report Name")
#             refresh_receipts = gr.Button("🔄 Refresh Receipts")
#             receipt_selector = gr.CheckboxGroup(label="Select Receipts to Include", choices=[])
        
#         submit_btn = gr.Button("📤 Create Report")
#         status     = gr.Textbox(label="Status", interactive=False)

#         # --- Submitted Reports Table --- #
#         gr.Markdown("### 📊 Submitted Reports")
#         with gr.Row():
#             status_filter   = gr.Dropdown(
#                 choices=["All", "Not Started", "In Progress", "Submitted", "Rejected", "Approved"],
#                 value="All",
#                 label="Filter by Status"
#             )
#             refresh_reports = gr.Button("🔄 Refresh Reports")

#         report_list = gr.Column()
#         report_msg  = gr.Textbox(label="Submission Status", interactive=False)

#         def load_and_reset_receipts():
#             return gr.update(choices=fetch_receipt_ids(), value=[])

#         def create_report(report_name, selected_receipts):
#             return save_new_report(report_name, selected_receipts)

#         def reload_reports(status_val):
#             df = fetch_all_reports(status_val)
#             components = []

#             if df.empty:
#                 components.append(gr.Markdown("🚫 No reports found."))
#             else:
#                 for _, row in df.iterrows():
#                     components.append(gr.Markdown(
#                         f"**📝 Report {row['id']} – {row['report_name']}**  \n"
#                         f"🧾 Receipts: {row['receipt_ids']}  \n"
#                         f"📌 Status: `{row['status']}`"
#                         + (f"  \n❗Reason: _{row['rejection_reason']}_" if row['status'].lower() == "rejected" else "")
#                     ))
#                     if row["status"].strip().lower() in ["not started", "in progress", "rejected"]:
#                         components.append(gr.Button(f"✅ Submit Report {row['id']}", elem_id=f"submit_{row['id']}"))

#             return components

#         # — Refresh Receipts — #
#         tab.load(fn=load_and_reset_receipts, inputs=[], outputs=[receipt_selector])
#         refresh_receipts.click(fn=load_and_reset_receipts, inputs=[], outputs=[receipt_selector])

#         # — Create Report — #
#         submit_btn.click(fn=create_report, inputs=[report_name, receipt_selector], outputs=[status]).then(
#             fn=reload_reports, inputs=[status_filter], outputs=[report_list]
#         )

#         # — Refresh Reports — #
#         refresh_reports.click(fn=reload_reports, inputs=[status_filter], outputs=[report_list])

#         # — Handle dynamic button clicks using JavaScript event delegation (Gradio limitation workaround) — #
#         def handle_submit(report_id):
#             return update_report_status(report_id, "Submitted", "")

#         # Register dynamic buttons for each report
#         for rid in range(1, 100):  # Assuming max 100 reports
#             btn = gr.Button(visible=False, elem_id=f"submit_{rid}")
#             btn.click(fn=handle_submit, inputs=[gr.State(rid)], outputs=[report_msg]).then(
#                 fn=reload_reports, inputs=[status_filter], outputs=[report_list]
#             )

#     return tab

# if __name__ == "__main__":
#     report_tab().launch()

import gradio as gr 
import sqlite3
import pandas as pd

DB_FILE = "receipts.db"

# ---------------------- DB INIT ---------------------- #
def init_report_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT,
            receipt_ids TEXT,
            status TEXT DEFAULT 'Not Started',
            rejection_reason TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()

# ---------------------- DB OPS ---------------------- #
def fetch_receipt_ids():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT id, receipt_name FROM receipts ORDER BY id", conn)
    conn.close()
    return [f"{row['id']} - {row['receipt_name']}" for _, row in df.iterrows()]

def save_new_report(report_name, selected_receipts):
    if not report_name.strip() or not selected_receipts:
        return "❌ Please enter a report name and select at least one receipt."
    ids = [r.split(" - ")[0] for r in selected_receipts]
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO reports (report_name, receipt_ids, status)
        VALUES (?, ?, ?)
    ''', (report_name.strip(), ",".join(ids), "Not Started"))
    conn.commit()
    conn.close()
    print("✅ Report saved to DB")
    return "✅ Report created successfully!"

def update_report_status(report_id, new_status, reason=""):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        UPDATE reports
        SET status = ?, rejection_reason = ?
        WHERE id = ?
    ''', (new_status, reason, report_id))
    conn.commit()
    conn.close()
    print(f"✅ DB Updated: Report {report_id} set to {new_status}")
    return f"✅ Report {report_id} updated to '{new_status}'"

def fetch_all_reports(status_filter="All"):
    conn = sqlite3.connect(DB_FILE)
    if status_filter == "All":
        df = pd.read_sql_query("SELECT * FROM reports ORDER BY id", conn)
    else:
        df = pd.read_sql_query(
            "SELECT * FROM reports WHERE LOWER(TRIM(status)) = LOWER(TRIM(?)) ORDER BY id",
            conn,
            params=(status_filter,)
        )
    conn.close()
    return df

# ------------------ Rejected Reports Logic ------------------ #
def get_reports_with_rejected_lines():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("""
        SELECT DISTINCT report_id
        FROM matched_reports
        WHERE LOWER(TRIM(review_status)) IN ('rejected', 'clarification required')
    """, conn)
    conn.close()
    return df["report_id"].astype(str).tolist()

def load_rejected_lines_for_report(report_id):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("""
        SELECT id AS line_id, receipt_name, matched_name AS supporting_doc, auditor_comment
        FROM matched_reports
        WHERE report_id = ? AND LOWER(TRIM(review_status)) IN ('rejected', 'clarification required')
    """, conn, params=(report_id,))
    conn.close()
    return df

def resubmit_rejected_report(report_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        UPDATE reports
        SET status = 'Re-submitted', rejection_reason = ''
        WHERE id = ?
    """, (report_id,))
    conn.commit()
    conn.close()
    return f"✅ Report {report_id} re-submitted to auditor."

# ---------------------- UI TAB ---------------------- #
def report_tab():
    init_report_db()

    with gr.Blocks() as tab:
        gr.Markdown("## 📋 Expense Reports")

        # --- Report Creation --- #
        with gr.Row():
            report_name      = gr.Textbox(label="Report Name")
            refresh_receipts = gr.Button("🔄 Refresh Receipts")
            receipt_selector = gr.CheckboxGroup(label="Select Receipts to Include", choices=[])
        
        submit_btn = gr.Button("📤 Create Report")
        status     = gr.Textbox(label="Status", interactive=False)

        # --- Submitted Reports Table --- #
        gr.Markdown("### 📊 Submitted Reports")
        with gr.Row():
            status_filter   = gr.Dropdown(
                choices=["All", "Not Started", "In Progress", "Submitted", "Rejected", "Approved"],
                value="All",
                label="Filter by Status"
            )
            refresh_reports = gr.Button("🔄 Refresh Reports")

        report_list = gr.Column()
        report_msg  = gr.Textbox(label="Submission Status", interactive=False)

        def load_and_reset_receipts():
            return gr.update(choices=fetch_receipt_ids(), value=[])

        def create_report(report_name, selected_receipts):
            return save_new_report(report_name, selected_receipts)

        def reload_reports(status_val):
            df = fetch_all_reports(status_val)
            components = []

            if df.empty:
                components.append(gr.Markdown("🚫 No reports found."))
            else:
                for _, row in df.iterrows():
                    components.append(gr.Markdown(
                        f"**📝 Report {row['id']} – {row['report_name']}**  \n"
                        f"🧾 Receipts: {row['receipt_ids']}  \n"
                        f"📌 Status: `{row['status']}`"
                        + (f"  \n❗Reason: _{row['rejection_reason']}_" if row['status'].lower() == "rejected" else "")
                    ))
                    if row["status"].strip().lower() in ["not started", "in progress", "rejected"]:
                        components.append(gr.Button(f"✅ Submit Report {row['id']}", elem_id=f"submit_{row['id']}"))

            return components

        tab.load(fn=load_and_reset_receipts, inputs=[], outputs=[receipt_selector])
        refresh_receipts.click(fn=load_and_reset_receipts, inputs=[], outputs=[receipt_selector])
        submit_btn.click(fn=create_report, inputs=[report_name, receipt_selector], outputs=[status]).then(
            fn=reload_reports, inputs=[status_filter], outputs=[report_list]
        )
        refresh_reports.click(fn=reload_reports, inputs=[status_filter], outputs=[report_list])

        def handle_submit(report_id):
            return update_report_status(report_id, "Submitted", "")

        for rid in range(1, 100):
            btn = gr.Button(visible=False, elem_id=f"submit_{rid}")
            btn.click(fn=handle_submit, inputs=[gr.State(rid)], outputs=[report_msg]).then(
                fn=reload_reports, inputs=[status_filter], outputs=[report_list]
            )

        # ---------------- Rejected Reports Section ---------------- #
        gr.Markdown("### 📤 Rejected Reports Review")
        with gr.Row():
            rejected_dropdown = gr.Dropdown(label="Select Rejected Report", choices=get_reports_with_rejected_lines())
            refresh_rejected_btn = gr.Button("🔄 Refresh List")
        
        rejected_table = gr.Dataframe(headers=["Line", "Receipt Link", "Supporting Doc", "Auditor Comment"], interactive=False)
        resubmit_btn   = gr.Button("📤 Resubmit to Auditor")
        resubmit_msg   = gr.Textbox(label="Status")

        def refresh_rejected_dropdown():
            return gr.update(choices=get_reports_with_rejected_lines())

        def load_table_from_report(report_id):
            df = load_rejected_lines_for_report(report_id)
            if df.empty:
                return [], "❌ No rejected lines found."
            return df.values.tolist(), ""

        refresh_rejected_btn.click(fn=refresh_rejected_dropdown, inputs=[], outputs=[rejected_dropdown])
        rejected_dropdown.change(fn=load_table_from_report, inputs=[rejected_dropdown], outputs=[rejected_table, resubmit_msg])
        resubmit_btn.click(fn=resubmit_rejected_report, inputs=[rejected_dropdown], outputs=[resubmit_msg])

    return tab

if __name__ == "__main__":
    report_tab().launch()