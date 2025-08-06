# import gradio as gr
# from user_auth import register_user, verify_login
# from ocr_interface import ocr_tab
# from accountant_interface import accountant_tab
# from auditor_interface import auditor_tab

# # ---------------------- Session ---------------------- #
# session_data = {"username": None, "role": None}

# # --------------------- Auth Logic ---------------------- #
# def login_user(username, password):
#     success, role_or_msg = verify_login(username, password)
#     if success:
#         session_data["username"] = username
#         session_data["role"] = role_or_msg
#         greeting = f"👋 Welcome, {username} ({role_or_msg})"
#         return "", gr.update(visible=False), gr.update(value=greeting, visible=True), gr.update(visible=True), get_tab_index(role_or_msg)
#     else:
#         return "❌ Incorrect username or password", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def logout_user():
#     session_data["username"] = None
#     session_data["role"] = None
#     return "", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def register(username, password, role):
#     success, msg = register_user(username, password, role)
#     return msg

# def get_tab_index(role):
#     return {"Customer": 1, "Accountant": 2, "Auditor": 3}.get(role, 0)

# def get_visible_blocks():
#     role = session_data.get("role")
#     return (
#         gr.update(visible=(role == "Customer")),
#         gr.update(visible=(role == "Accountant")),
#         gr.update(visible=(role == "Auditor"))
#     )

# # ---------------------- UI Layout ---------------------- #
# with gr.Blocks(theme=gr.themes.Base(), css="""
#     .gr-button { font-size: 16px !important; padding: 12px 18px !important; }
#     .gr-textbox, .gr-dropdown { font-size: 16px !important; }
#     .gr-markdown h2, .gr-markdown h3, .gr-markdown p {
#         font-size: 20px !important;
#         font-weight: bold;
#     }
#     #login-status {
#         color: red;
#         font-weight: bold;
#         font-size: 16px;
#     }
# """) as app:

#     selected_tab = gr.State(0)

#     # 🔐 Login + Greeting
#     greeting_box = gr.Textbox(label="👤 Session Info", interactive=False, visible=False)
#     logout_btn = gr.Button("🚪 Logout", visible=False, variant="stop")

#     with gr.Column(visible=True) as login_section:
#         gr.Markdown("## 🔐 Login to Auditing SaaS Platform")
#         username_input = gr.Textbox(label="Username", placeholder="Enter your username")
#         password_input = gr.Textbox(label="Password", type="password", placeholder="Enter your password")
#         login_btn = gr.Button("🔓 Login", elem_id="login-btn", variant="primary")
#         login_status = gr.Textbox(label="Login Status", interactive=False, visible=True, elem_id="login-status")
#         gr.Markdown("---")
#         gr.Markdown("### 📝 New User? Register Below")
#         reg_username = gr.Textbox(label="New Username", placeholder="Enter new username")
#         reg_password = gr.Textbox(label="New Password", type="password", placeholder="Enter new password")
#         reg_role = gr.Dropdown(choices=["Customer", "Accountant", "Auditor"], label="Role")
#         reg_btn = gr.Button("🆕 Register", variant="secondary")
#         reg_status = gr.Textbox(label="Registration Status", interactive=False)

#     # 📊 Main Role Tabs
#     with gr.Tabs(selected=selected_tab) as tabs:

#         # 👤 Customer Dashboard
#         with gr.TabItem("👤 Customer Dashboard"):
#             with gr.Column(visible=False) as customer_block:
#                 ocr_tab() # <-- This now renders the full receipt upload UI

#         # 🧾 Accountant Dashboard
#         with gr.TabItem("🧾 Accountant Dashboard"):
#             with gr.Column(visible=False) as accountant_block:
#                 accountant_tab()

#         # ✅ Auditor Dashboard
#         with gr.TabItem("✅ Auditor Dashboard"):
#             with gr.Column(visible=False) as auditor_block:
#                 auditor_tab()

#     # 🔓 Login Logic
#     login_btn.click(
#         fn=login_user,
#         inputs=[username_input, password_input],
#         outputs=[
#             login_status,      # show error or clear
#             login_section,     # hide login form on success
#             greeting_box,      # show greeting
#             logout_btn,        # show logout
#             selected_tab       # go to role dashboard
#         ]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )

#     # 🚪 Logout Logic
#     logout_btn.click(
#         fn=logout_user,
#         inputs=[],
#         outputs=[greeting_box, login_section, logout_btn, greeting_box, selected_tab]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )
#         # 🆕 Register Logic
#     reg_btn.click(
#         fn=register,
#         inputs=[reg_username, reg_password, reg_role],
#         outputs=[reg_status]
#     )

# if __name__ == "__main__":
#     app.launch()

# import gradio as gr
# from user_auth import register_user, verify_login
# from ocr_interface import ocr_tab
# from accountant_interface import accountant_tab
# from auditor_interface import auditor_tab
# from report_interface import report_tab

# # ---------------------- Session ---------------------- #
# session_data = {"username": None, "role": None}

# # --------------------- Auth Logic ---------------------- #
# def login_user(username, password):
#     success, role_or_msg = verify_login(username, password)
#     if success:
#         session_data["username"] = username
#         session_data["role"] = role_or_msg
#         greeting = f"👋 Welcome, {username} ({role_or_msg})"
#         return "", gr.update(visible=False), gr.update(value=greeting, visible=True), gr.update(visible=True), get_tab_index(role_or_msg)
#     else:
#         return "❌ Incorrect username or password", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def logout_user():
#     session_data["username"] = None
#     session_data["role"] = None
#     return "", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def register(username, password, role):
#     success, msg = register_user(username, password, role)
#     return msg

# def get_tab_index(role):
#     return {"Customer": 1, "Accountant": 2, "Auditor": 3}.get(role, 0)

# def get_visible_blocks():
#     role = session_data.get("role")
#     return (
#         gr.update(visible=(role == "Customer")),
#         gr.update(visible=(role == "Accountant")),
#         gr.update(visible=(role == "Auditor"))
#     )

# # ---------------------- UI Layout ---------------------- #
# with gr.Blocks(theme=gr.themes.Base(), css="""
#     .gr-button { font-size: 16px !important; padding: 12px 18px !important; }
#     .gr-textbox, .gr-dropdown { font-size: 16px !important; }
#     .gr-markdown h2, .gr-markdown h3, .gr-markdown p {
#         font-size: 20px !important;
#         font-weight: bold;
#     }
#     #login-status {
#         color: red;
#         font-weight: bold;
#         font-size: 16px;
#     }
# """) as app:

#     selected_tab = gr.State(0)

#     # 🔐 Login + Greeting
#     greeting_box = gr.Textbox(label="👤 Session Info", interactive=False, visible=False)
#     logout_btn = gr.Button("🚪 Logout", visible=False, variant="stop")

#     with gr.Column(visible=True) as login_section:
#         with gr.Tabs():
#             with gr.TabItem("🔐 Login"):
#                 username_input = gr.Textbox(label="Username")
#                 password_input = gr.Textbox(label="Password", type="password")
#                 login_btn = gr.Button("🔓 Login")
#             with gr.TabItem("📝 Register"):
#                 reg_username = gr.Textbox(label="New Username")
#                 reg_password = gr.Textbox(label="New Password", type="password")
#                 reg_role = gr.Dropdown(label="Role", choices=["Customer", "Accountant", "Auditor"])
#                 register_btn = gr.Button("📝 Register")
#         login_status = gr.Textbox(label="Status", interactive=False, visible=True)

#         register_btn.click(
#             fn=register,
#             inputs=[reg_username, reg_password, reg_role],
#             outputs=[login_status]
#         )

#     # 📊 Main Role Tabs
#     with gr.Tabs(selected=selected_tab) as tabs:
#         # 👤 Customer Dashboard
#         with gr.TabItem("👤 Customer Dashboard"):
#             with gr.Column(visible=False) as customer_block:
#                 with gr.Tabs():
#                     with gr.TabItem("📥 Receipt Upload & OCR"):
#                         ocr_tab()
#                     with gr.TabItem("📋 Expense Reports"):
#                         report_tab()

#         # 🧾 Accountant Dashboard
#         with gr.TabItem("🧾 Accountant Dashboard"):
#             with gr.Column(visible=False) as accountant_block:
#                 accountant_tab()

#         # ✅ Auditor Dashboard
#         with gr.TabItem("✅ Auditor Dashboard"):
#             with gr.Column(visible=False) as auditor_block:
#                 auditor_tab(session_data)


#     # 🔓 Login Logic
#     login_btn.click(
#         fn=login_user,
#         inputs=[username_input, password_input],
#         outputs=[login_status, login_section, greeting_box, logout_btn, selected_tab]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )

#     # 🔐 Logout Logic
#     logout_btn.click(
#         fn=logout_user,
#         inputs=[],
#         outputs=[greeting_box, login_section, logout_btn, greeting_box, selected_tab]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )

# if __name__ == "__main__":
#     app.launch()

# import gradio as gr
# from user_auth import register_user, verify_login
# from ocr_interface import ocr_tab
# from accountant_interface import accountant_tab
# from auditor_interface import auditor_tab
# from fastapi import FastAPI
# from fastapi.staticfiles import StaticFiles

# # ---------------------- Session ---------------------- #
# session_data = {"username": None, "role": None}

# # --------------------- Auth Logic ---------------------- #
# def login_user(username, password):
#     success, role_or_msg = verify_login(username, password)
#     if success:
#         session_data["username"] = username
#         session_data["role"] = role_or_msg
#         greeting = f"👋 Welcome, {username} ({role_or_msg})"
#         return "", gr.update(visible=False), gr.update(value=greeting, visible=True), gr.update(visible=True), get_tab_index(role_or_msg)
#     else:
#         return "❌ Incorrect username or password", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def logout_user():
#     session_data["username"] = None
#     session_data["role"] = None
#     return "", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

# def register(username, password, role):
#     success, msg = register_user(username, password, role)
#     return msg

# def get_tab_index(role):
#     return {"Customer": 1, "Accountant": 2, "Auditor": 3}.get(role, 0)

# def get_visible_blocks():
#     role = session_data.get("role")
#     return (
#         gr.update(visible=(role == "Customer")),
#         gr.update(visible=(role == "Accountant")),
#         gr.update(visible=(role == "Auditor"))
#     )

# # ---------------------- UI Layout ---------------------- #
# with gr.Blocks(theme=gr.themes.Base(), css="""
#     .gr-button { font-size: 16px !important; padding: 12px 18px !important; }
#     .gr-textbox, .gr-dropdown { font-size: 16px !important; }
#     .gr-markdown h2, .gr-markdown h3, .gr-markdown p {
#         font-size: 20px !important;
#         font-weight: bold;
#     }
#     #login-status {
#         color: red;
#         font-weight: bold;
#         font-size: 16px;
#     }
# """) as app:

#     selected_tab = gr.State(0)

#     # 🔐 Login + Greeting
#     greeting_box = gr.Textbox(label="👤 Session Info", interactive=False, visible=False)
#     logout_btn = gr.Button("🚪 Logout", visible=False, variant="stop")

#     # 🔑 Login Section
#     with gr.Column(visible=True) as login_section:
#         gr.Markdown("## 🔐 Login to Auditing SaaS Platform")
#         username_input = gr.Textbox(label="Username", placeholder="Enter your username")
#         password_input = gr.Textbox(label="Password", type="password", placeholder="Enter your password")
#         login_btn = gr.Button("🔓 Login", elem_id="login-btn", variant="primary")
#         login_status = gr.Textbox(label="Login Status", interactive=False, visible=True, elem_id="login-status")
#         show_register_btn = gr.Button("🆕 Register New Account", variant="secondary")

#     # 📝 Register Section (Initially Hidden)
#     with gr.Column(visible=False) as register_section:
#         gr.Markdown("### 📝 New User? Register Below")
#         reg_username = gr.Textbox(label="New Username", placeholder="Enter new username")
#         reg_password = gr.Textbox(label="New Password", type="password", placeholder="Enter new password")
#         reg_role = gr.Dropdown(choices=["Customer", "Accountant", "Auditor"], label="Role")
#         reg_btn = gr.Button("✅ Submit Registration", variant="primary")
#         reg_status = gr.Textbox(label="Registration Status", interactive=False)
#         back_to_login_btn = gr.Button("🔙 Back to Login", variant="secondary")

#     # 📊 Main Role Tabs
#     with gr.Tabs(selected=selected_tab) as tabs:

#         # 👤 Customer Dashboard
#         with gr.TabItem("👤 Customer Dashboard"):
#             with gr.Column(visible=False) as customer_block:
#                 ocr_tab()

#         # 🧾 Accountant Dashboard
#         with gr.TabItem("🧾 Accountant Dashboard"):
#             with gr.Column(visible=False) as accountant_block:
#                 accountant_tab()

#         # ✅ Auditor Dashboard
#         with gr.TabItem("✅ Auditor Dashboard"):
#             with gr.Column(visible=False) as auditor_block:
#                 auditor_tab()

#     # 🔓 Login Logic
#     login_btn.click(
#         fn=login_user,
#         inputs=[username_input, password_input],
#         outputs=[login_status, login_section, greeting_box, logout_btn, selected_tab]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )

#     # 🚪 Logout Logic
#     logout_btn.click(
#         fn=logout_user,
#         inputs=[],
#         outputs=[greeting_box, login_section, logout_btn, greeting_box, selected_tab]
#     ).then(
#         fn=get_visible_blocks,
#         inputs=[],
#         outputs=[customer_block, accountant_block, auditor_block]
#     )

#     # 🆕 Register Button → Show Register Section
#     show_register_btn.click(
#         fn=lambda: (gr.update(visible=False), gr.update(visible=True)),
#         outputs=[login_section, register_section]
#     )

#     # 🔙 Back to Login → Hide Register Section
#     back_to_login_btn.click(
#         fn=lambda: (gr.update(visible=True), gr.update(visible=False)),
#         outputs=[login_section, register_section]
#     )

#     # ✅ Submit Registration
#     reg_btn.click(
#         fn=register,
#         inputs=[reg_username, reg_password, reg_role],
#         outputs=[reg_status]
#     )

# if __name__ == "__main__":
#     app.launch()

import gradio as gr
from user_auth import register_user, verify_login
from ocr_interface import ocr_tab
from accountant_interface import accountant_tab
from auditor_interface import auditor_tab

# ---------------------- Session ---------------------- #
session_data = {"username": None, "role": None}

# --------------------- Auth Logic ---------------------- #
def login_user(username, password):
    success, role_or_msg = verify_login(username, password)
    if success:
        session_data["username"] = username
        session_data["role"] = role_or_msg
        greeting = f"👋 Welcome, {username} ({role_or_msg})"
        return "", gr.update(visible=False), gr.update(value=greeting, visible=True), gr.update(visible=True), get_tab_index(role_or_msg)
    else:
        return "❌ Incorrect username or password", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

def logout_user():
    session_data["username"] = None
    session_data["role"] = None
    return "", gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), 0

def register(username, password, role):
    success, msg = register_user(username, password, role)
    return msg

def get_tab_index(role):
    return {"Customer": 1, "Accountant": 2, "Auditor": 3}.get(role, 0)

def get_visible_blocks():
    role = session_data.get("role")
    return (
        gr.update(visible=(role == "Customer")),
        gr.update(visible=(role == "Accountant")),
        gr.update(visible=(role == "Auditor"))
    )

# ---------------------- UI Layout ---------------------- #
with gr.Blocks(theme=gr.themes.Base(), css="""
    .gr-button { font-size: 16px !important; padding: 12px 18px !important; }
    .gr-textbox, .gr-dropdown { font-size: 16px !important; }
    .gr-markdown h2, .gr-markdown h3, .gr-markdown p {
        font-size: 20px !important;
        font-weight: bold;
    }
    #login-status {
        color: red;
        font-weight: bold;
        font-size: 16px;
    }
""") as app:

    selected_tab = gr.State(0)

    # 🔐 Login + Greeting
    greeting_box = gr.Textbox(label="👤 Session Info", interactive=False, visible=False)
    logout_btn = gr.Button("🚪 Logout", visible=False, variant="stop")

    # 🔑 Login Section
    with gr.Column(visible=True) as login_section:
        gr.Markdown("## 🔐 Login to Auditing SaaS Platform")
        username_input = gr.Textbox(label="Username", placeholder="Enter your username")
        password_input = gr.Textbox(label="Password", type="password", placeholder="Enter your password")
        login_btn = gr.Button("🔓 Login", elem_id="login-btn", variant="primary")
        login_status = gr.Textbox(label="Login Status", interactive=False, visible=True, elem_id="login-status")
        show_register_btn = gr.Button("🆕 Register New Account", variant="secondary")

    # 📝 Register Section (Initially Hidden)
    with gr.Column(visible=False) as register_section:
        gr.Markdown("### 📝 New User? Register Below")
        reg_username = gr.Textbox(label="New Username", placeholder="Enter new username")
        reg_password = gr.Textbox(label="New Password", type="password", placeholder="Enter new password")
        reg_role = gr.Dropdown(choices=["Customer", "Accountant", "Auditor"], label="Role")
        reg_btn = gr.Button("✅ Submit Registration", variant="primary")
        reg_status = gr.Textbox(label="Registration Status", interactive=False)
        back_to_login_btn = gr.Button("🔙 Back to Login", variant="secondary")

    # 📊 Main Role Tabs
    with gr.Tabs(selected=selected_tab) as tabs:

        # 👤 Customer Dashboard
        with gr.TabItem("👤 Customer Dashboard"):
            with gr.Column(visible=False) as customer_block:
                ocr_tab()

        # 🧾 Accountant Dashboard
        with gr.TabItem("🧾 Accountant Dashboard"):
            with gr.Column(visible=False) as accountant_block:
                accountant_tab()

        # ✅ Auditor Dashboard
        with gr.TabItem("✅ Auditor Dashboard"):
            with gr.Column(visible=False) as auditor_block:
                auditor_tab()

    # 🔓 Login Logic
    login_btn.click(
        fn=login_user,
        inputs=[username_input, password_input],
        outputs=[login_status, login_section, greeting_box, logout_btn, selected_tab]
    ).then(
        fn=get_visible_blocks,
        inputs=[],
        outputs=[customer_block, accountant_block, auditor_block]
    )

    # 🚪 Logout Logic
    logout_btn.click(
        fn=logout_user,
        inputs=[],
        outputs=[greeting_box, login_section, logout_btn, greeting_box, selected_tab]
    ).then(
        fn=get_visible_blocks,
        inputs=[],
        outputs=[customer_block, accountant_block, auditor_block]
    )

    # 🆕 Register Button → Show Register Section
    show_register_btn.click(
        fn=lambda: (gr.update(visible=False), gr.update(visible=True)),
        outputs=[login_section, register_section]
    )

    # 🔙 Back to Login → Hide Register Section
    back_to_login_btn.click(
        fn=lambda: (gr.update(visible=True), gr.update(visible=False)),
        outputs=[login_section, register_section]
    )

    # ✅ Submit Registration
    reg_btn.click(
        fn=register,
        inputs=[reg_username, reg_password, reg_role],
        outputs=[reg_status]
    )

if __name__ == "__main__":
    app.launch()