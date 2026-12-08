"""
auth.py — TraceLock Module 1
Officer and Administrator login page.
"""

import customtkinter as ctk
from tkinter import messagebox


def show_login_page(app):
    app.clear_window()
    C = app.colors

    root_frame = ctk.CTkFrame(app.root, fg_color=C["bg_dark"])
    root_frame.pack(fill="both", expand=True)

    # ══════════════════════════════════════════════
    # LEFT — Branding panel
    # ══════════════════════════════════════════════
    left = ctk.CTkFrame(root_frame, fg_color=C["bg_medium"], corner_radius=0)
    left.place(relx=0, rely=0, relwidth=0.40, relheight=1)

    lc = ctk.CTkFrame(left, fg_color="transparent")
    lc.place(relx=0.5, rely=0.5, anchor="center")

    # Logo
    logo_ring = ctk.CTkFrame(lc, fg_color=C["primary"], corner_radius=60,
                              width=110, height=110)
    logo_ring.pack(pady=(0, 22))
    logo_ring.pack_propagate(False)
    ctk.CTkLabel(logo_ring, text="🔐",
                 font=ctk.CTkFont(size=54)).place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(lc, text="TraceLock",
                 font=ctk.CTkFont(family="Segoe UI", size=46, weight="bold"),
                 text_color=C["text"]).pack(pady=(0, 6))

    ctk.CTkLabel(lc, text="Evidence Integrity System",
                 font=ctk.CTkFont(family="Segoe UI", size=15),
                 text_color=C["text_secondary"]).pack(pady=(0, 40))

    # Role badges
    

    # Divider
    div = ctk.CTkFrame(lc, fg_color=C["bg_light"], height=1, width=220)
    div.pack(pady=30)

    

    # ══════════════════════════════════════════════
    # RIGHT — Login form
    # ══════════════════════════════════════════════
    right = ctk.CTkFrame(root_frame, fg_color=C["bg_dark"], corner_radius=0)
    right.place(relx=0.40, rely=0, relwidth=0.60, relheight=1)

    fc_wrap = ctk.CTkFrame(right, fg_color="transparent", width=520, height=600)
    fc_wrap.place(relx=0.5, rely=0.5, anchor="center")
    fc_wrap.pack_propagate(False)
    fc = ctk.CTkFrame(fc_wrap, fg_color="transparent")
    fc.pack(fill="both", expand=True)

    ctk.CTkLabel(fc, text="Welcome Back",
                 font=ctk.CTkFont(family="Segoe UI", size=36, weight="bold"),
                 text_color=C["text"]).pack(pady=(0, 6))
    ctk.CTkLabel(fc, text="Sign in to continue",
                 font=ctk.CTkFont(family="Segoe UI", size=14),
                 text_color=C["text_secondary"]).pack(pady=(0, 28))

    # Role toggle
    app._login_mode = ctk.StringVar(value="officer")
    toggle = ctk.CTkFrame(fc, fg_color=C["bg_light"], corner_radius=14, height=52)
    toggle.pack(fill="x", pady=(0, 22))
    toggle.pack_propagate(False)

    def set_tab(mode):
        app._login_mode.set(mode)
        if mode == "officer":
            off_btn.configure(fg_color=C["accent"],       text_color="white")
            adm_btn.configure(fg_color="transparent",     text_color=C["text_secondary"])
            id_lbl.configure(text="Officer ID")
            id_ent.configure(placeholder_text="e.g. OFF001")

        else:
            adm_btn.configure(fg_color=C["admin_accent"], text_color="white")
            off_btn.configure(fg_color="transparent",     text_color=C["text_secondary"])
            id_lbl.configure(text="Admin ID")
            id_ent.configure(placeholder_text="e.g. ADMIN001")


    off_btn = ctk.CTkButton(
        toggle, text="👤  Officer",
        font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
        fg_color=C["accent"], text_color="white",
        corner_radius=12, height=48,
        command=lambda: set_tab("officer")
    )
    off_btn.pack(side="left", fill="both", expand=True, padx=3, pady=2)

    adm_btn = ctk.CTkButton(
        toggle, text="🛡  Administrator",
        font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
        fg_color="transparent", text_color=C["text_secondary"],
        corner_radius=12, height=48,
        command=lambda: set_tab("admin")
    )
    adm_btn.pack(side="left", fill="both", expand=True, padx=3, pady=2)

    # Card
    card = ctk.CTkFrame(fc, fg_color=C["bg_medium"], corner_radius=22)
    card.pack(fill="x", padx=0)

    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.pack(fill="both", padx=44, pady=36)

    id_lbl = ctk.CTkLabel(inner, text="Officer ID",
                          font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                          text_color=C["text"], anchor="w")
    id_lbl.pack(anchor="w", pady=(0, 7))

    id_ent = ctk.CTkEntry(inner, placeholder_text="e.g. OFF001",
                          height=50, font=ctk.CTkFont(family="Segoe UI", size=13),
                          fg_color=C["bg_light"], border_width=0,
                          text_color=C["text"])
    id_ent.pack(fill="x", pady=(0, 18))

    ctk.CTkLabel(inner, text="Password",
                 font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                 text_color=C["text"], anchor="w").pack(anchor="w", pady=(0, 7))

    pw_ent = ctk.CTkEntry(inner, placeholder_text="Enter your password",
                          show="●", height=50,
                          font=ctk.CTkFont(family="Segoe UI", size=13),
                          fg_color=C["bg_light"], border_width=0,
                          text_color=C["text"])
    pw_ent.pack(fill="x", pady=(0, 26))

    def attempt_login():
        uid  = id_ent.get().strip()
        pwd  = pw_ent.get()
        mode = app._login_mode.get()

        if not uid or not pwd:
            messagebox.showerror("Error", "Please enter both ID and Password")
            return

        if mode == "officer":
            officers = app.load_json(app.officers_file)
            if uid in officers:
                odata = officers[uid]
                if isinstance(odata, str):
                    # Flat format fallback
                    if odata == pwd:
                        app.current_officer = uid
                        app.current_role    = "officer"
                        app.log_audit("LOGIN", details=f"Officer {uid} logged in")
                        from dashboard import show_dashboard
                        show_dashboard(app)
                        return
                else:
                    if not odata.get("active", True):
                        messagebox.showerror("Access Denied",
                                             "This account has been deactivated.\n"
                                             "Contact your administrator.")
                        return
                    if odata.get("password") == pwd:
                        app.current_officer = uid
                        app.current_role    = "officer"
                        app.log_audit("LOGIN", details=f"Officer {uid} logged in")
                        from dashboard import show_dashboard
                        show_dashboard(app)
                        return
            messagebox.showerror("Login Failed", "Invalid Officer ID or Password")

        else:
            admins = app.load_json(app.admins_file)
            if uid in admins and admins[uid]["password"] == pwd:
                app.current_officer = uid
                app.current_role    = "admin"
                app.log_audit("ADMIN_LOGIN", details=f"Admin {uid} logged in")
                from dashboard import show_admin_dashboard
                show_admin_dashboard(app)
            else:
                messagebox.showerror("Login Failed", "Invalid Admin ID or Password")

    pw_ent.bind("<Return>", lambda e: attempt_login())

    sign_btn = ctk.CTkButton(
        inner, text="Sign In  →",
        command=attempt_login, height=52,
        font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
        fg_color=C["accent"], hover_color=C["accent_hover"],
        text_color="white", corner_radius=14
    )
    sign_btn.pack(fill="x")