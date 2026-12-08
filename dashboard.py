"""
dashboard.py — TraceLock Module 2
Officer dashboard, Admin dashboard, case management, evidence upload.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import hashlib
import os
import shutil
from datetime import datetime
from pathlib import Path


# ═══════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════

def _F(family="Segoe UI", size=13, weight="normal"):
    return ctk.CTkFont(family=family, size=size, weight=weight)


def _B(family="Segoe UI", size=13):
    return ctk.CTkFont(family=family, size=size, weight="bold")


def _logout(app):
    if app.current_officer:
        app.log_audit("LOGOUT",
                      details=f"{app.current_role} {app.current_officer} logged out")
    app.current_officer = None
    app.current_case    = None
    app.current_role    = None
    from auth import show_login_page
    show_login_page(app)


# ═══════════════════════════════════════════════════════════════════
# OFFICER DASHBOARD
# ═══════════════════════════════════════════════════════════════════

def show_dashboard(app):
    app.clear_window()
    C = app.colors

    main = ctk.CTkFrame(app.root, fg_color="transparent")
    main.pack(fill="both", expand=True)

    # ── Sidebar ──────────────────────────────────────────────────────
    sidebar = ctk.CTkFrame(main, width=255, corner_radius=0, fg_color=C["bg_medium"])
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Logo header
    sh = ctk.CTkFrame(sidebar, fg_color=C["primary"], corner_radius=0, height=105)
    sh.pack(fill="x")
    sh.pack_propagate(False)
    ctk.CTkLabel(sh, text="🔐  TraceLock",
                 font=_B(size=21), text_color=C["accent_light"]).pack(pady=(22, 2))
    ctk.CTkLabel(sh, text="OFFICER PORTAL",
                 font=_F(size=10), text_color=C["text_secondary"]).pack()

    # Officer info
    officers     = app.load_json(app.officers_file)
    odata        = officers.get(app.current_officer, {})
    officer_name = odata.get("name", app.current_officer) if isinstance(odata, dict) else app.current_officer

    of = ctk.CTkFrame(sidebar, fg_color=C["bg_light"], corner_radius=12)
    of.pack(fill="x", padx=12, pady=14)
    ctk.CTkLabel(of, text=f"👤  {officer_name}",
                 font=_B(size=13), text_color=C["text"]).pack(pady=(12, 2))
    ctk.CTkLabel(of, text=app.current_officer,
                 font=_F(size=11), text_color=C["text_secondary"]).pack(pady=(0, 12))

    # Nav
    nav = ctk.CTkFrame(sidebar, fg_color="transparent")
    nav.pack(fill="both", expand=True, padx=12, pady=8)

    def nav_btn(text, cmd, active=False):
        ctk.CTkButton(nav, text=text, font=_B(size=13), height=42,
                      fg_color=C["accent"] if active else "transparent",
                      hover_color=C["primary_light"],
                      border_width=0 if active else 1,
                      border_color=C["accent"],
                      text_color="white" if active else C["accent_light"],
                      anchor="w", command=cmd).pack(fill="x", pady=4)

    nav_btn("📊  My Cases",  lambda: show_dashboard(app),      active=True)
    nav_btn("📋  Audit Log", lambda: _show_audit_log(app))

    ctk.CTkButton(sidebar, text="🚪  Logout", height=42, font=_B(size=13),
                  fg_color=C["danger"], hover_color=C["danger_light"],
                  text_color="white",
                  command=lambda: _logout(app)).pack(side="bottom", fill="x",
                                                      padx=12, pady=12)

    # ── Content ──────────────────────────────────────────────────────
    content = ctk.CTkFrame(main, fg_color=C["bg_dark"])
    content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    hdr = ctk.CTkFrame(content, fg_color=C["bg_medium"], corner_radius=14)
    hdr.pack(fill="x", pady=(0, 16))
    ctk.CTkLabel(hdr, text="My Cases",
                 font=_B(size=26), text_color=C["text"]).pack(side="left", padx=22, pady=16)
    ctk.CTkButton(hdr, text="➕  New Case", height=38, font=_B(size=13),
                  fg_color=C["accent"], hover_color=C["accent_hover"],
                  text_color="white",
                  command=lambda: show_add_case(app)).pack(side="right", padx=22, pady=16)

    cases_scroll = ctk.CTkScrollableFrame(content, fg_color="transparent",
                                          label_text="Active Cases",
                                          label_font=_B(size=14))
    cases_scroll.pack(fill="both", expand=True)

    cases = app.load_json(app.cases_file)
    count = 0
    for cid, cdata in cases.items():
        if app.current_officer in cdata.get("officers", []):
            count += 1
            _case_card(cases_scroll, cid, cdata, app)

    if count == 0:
        ctk.CTkLabel(cases_scroll,
                     text="No cases assigned yet.\nClick '➕ New Case' to get started.",
                     font=_F(size=15), text_color=C["text_secondary"]).pack(expand=True, pady=80)


def _case_card(parent, case_id, case_data, app):
    C    = app.colors
    card = ctk.CTkFrame(parent, fg_color=C["bg_medium"], corner_radius=14)
    card.pack(fill="x", pady=8, padx=4)

    hdr = ctk.CTkFrame(card, fg_color="transparent")
    hdr.pack(fill="x", padx=20, pady=(14, 4))
    ctk.CTkLabel(hdr, text=case_data.get("name", case_id),
                 font=_B(size=16), text_color=C["text"]).pack(side="left")
    ctk.CTkLabel(hdr, text=f"ID: {case_id}",
                 font=_F(size=11), text_color=C["text_secondary"]).pack(side="right")

    desc = case_data.get("description", "")
    if len(desc) > 110:
        desc = desc[:110] + "…"
    ctk.CTkLabel(card, text=desc, font=_F(size=12), text_color=C["text_secondary"],
                 wraplength=820, justify="left").pack(anchor="w", padx=20, pady=4)

    ftr = ctk.CTkFrame(card, fg_color="transparent")
    ftr.pack(fill="x", padx=20, pady=(6, 14))

    officers = app.load_json(app.officers_file)
    names = []
    for oid in case_data.get("officers", []):
        od = officers.get(oid, {})
        names.append(od.get("name", oid) if isinstance(od, dict) else oid)
    ctk.CTkLabel(ftr, text=f"👥  {', '.join(names)}",
                 font=_F(size=11), text_color=C["text_secondary"]).pack(side="left")

    chain      = app.load_json(app.chain_file)
    ev_count   = sum(1 for b in chain
                     if b.get("case_id") == case_id and b.get("action") == "EVIDENCE_UPLOADED")
    ctk.CTkLabel(ftr, text=f"📦 {ev_count} evidence item{'s' if ev_count != 1 else ''}",
                 font=_F(size=11), text_color=C["text_secondary"]).pack(side="left", padx=20)

    ctk.CTkButton(ftr, text="View Case →", font=_B(size=12),
                  width=125, height=34,
                  fg_color=C["primary"], hover_color=C["primary_light"],
                  text_color=C["accent_light"],
                  command=lambda c=case_id: _open_case(app, c)).pack(side="right")


def _open_case(app, case_id):
    app.current_case = case_id
    show_case_view(app)


# ═══════════════════════════════════════════════════════════════════
# ADD CASE  (opens as Toplevel — auto-closes on save)
# ═══════════════════════════════════════════════════════════════════

def show_add_case(app):
    C = app.colors

    dialog = ctk.CTkToplevel(app.root)
    dialog.title("Add New Case")
    dialog.geometry("620x580")
    dialog.resizable(False, False)
    dialog.grab_set()
    dialog.configure(fg_color=C["bg_dark"])
    dialog.lift()
    dialog.focus_force()

    # Header
    hdr = ctk.CTkFrame(dialog, fg_color=C["primary"], corner_radius=0, height=65)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)
    ctk.CTkLabel(hdr, text="➕  Add New Case",
                 font=_B(size=20), text_color=C["accent_light"]).pack(side="left", padx=24,
                                                                        pady=0, anchor="center")
    hdr.pack_propagate(False)

    scroll = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=30, pady=20)

    def lbl(text):
        ctk.CTkLabel(scroll, text=text, font=_B(size=13),
                     text_color=C["text"]).pack(anchor="w", pady=(12, 4))

    def entry(ph):
        e = ctk.CTkEntry(scroll, placeholder_text=ph, height=46,
                         font=_F(size=13), fg_color=C["bg_light"],
                         border_width=0, text_color=C["text"])
        e.pack(fill="x", pady=(0, 4))
        return e

    lbl("Case ID  *")
    e_id = entry("e.g. CASE001")

    lbl("Case Name  *")
    e_name = entry("e.g. Bank Fraud Investigation")

    lbl("Description  *")
    e_desc = app.make_textbox(scroll, height=100,
                               placeholder="Enter case description…",
                               font=_F(size=12),
                               fg_color=C["bg_light"])
    e_desc.pack(fill="x", pady=(0, 4))

    # Officers section
    of_card = ctk.CTkFrame(scroll, fg_color=C["bg_medium"], corner_radius=12)
    of_card.pack(fill="x", pady=14)
    ctk.CTkLabel(of_card, text="Assigned Officers",
                 font=_B(size=14), text_color=C["text"]).pack(anchor="w", padx=18, pady=(14, 4))

    ctk.CTkLabel(of_card, text="Officer 1 (You)", font=_B(size=12),
                 text_color=C["text_secondary"]).pack(anchor="w", padx=18)
    o1 = ctk.CTkEntry(of_card, height=40, font=_F(size=12),
                      fg_color=C["bg_light"], border_width=0,
                      text_color=C["text_secondary"], state="disabled")
    o1.configure(state="normal")
    o1.insert(0, app.current_officer)
    o1.configure(state="disabled")
    o1.pack(fill="x", padx=18, pady=(4, 12))

    ctk.CTkLabel(of_card, text="Officer 2  *", font=_B(size=12),
                 text_color=C["text"]).pack(anchor="w", padx=18)
    o2 = ctk.CTkEntry(of_card, placeholder_text="Enter Officer 2 ID (e.g. OFF002)",
                      height=40, font=_F(size=12),
                      fg_color=C["bg_light"], border_width=0, text_color=C["text"])
    o2.pack(fill="x", padx=18, pady=(4, 18))

    # Buttons
    bf = ctk.CTkFrame(scroll, fg_color="transparent")
    bf.pack(fill="x", pady=18)

    def save_case():
        cid      = e_id.get().strip()
        cname    = e_name.get().strip()
        raw      = e_desc.get("1.0", "end-1c").strip()
        cdesc    = "" if getattr(e_desc, "_placeholder_active", False) else raw
        officer2 = o2.get().strip()

        if not all([cid, cname, cdesc, officer2]):
            messagebox.showerror("Error", "All fields are required", parent=dialog)
            return

        officers = app.load_json(app.officers_file)
        if officer2 not in officers:
            messagebox.showerror("Error", f"Officer '{officer2}' not found in system",
                                 parent=dialog)
            return
        if officer2 == app.current_officer:
            messagebox.showerror("Error", "Cannot assign the same officer twice", parent=dialog)
            return

        odata2 = officers[officer2]
        if isinstance(odata2, dict) and not odata2.get("active", True):
            messagebox.showerror("Error", "Officer 2 is deactivated", parent=dialog)
            return

        cases = app.load_json(app.cases_file)
        if cid in cases:
            messagebox.showerror("Error", f"Case ID '{cid}' already exists", parent=dialog)
            return

        cases[cid] = {
            "name":         cname,
            "description":  cdesc,
            "officers":     [app.current_officer, officer2],
            "created_date": datetime.utcnow().isoformat(),
            "created_by":   app.current_officer,
            "evidence":     [],
        }
        app.save_json(app.cases_file, cases)
        app.add_block(cid, "CASE_CREATED", description=f"Case created: {cname}")
        app.log_audit("CASE_CREATED", cid, f"Case created: {cname}")

        # Auto-close dialog, then refresh dashboard
        dialog.destroy()
        messagebox.showinfo("Success", f"Case '{cname}' created successfully!")
        show_dashboard(app)

    ctk.CTkButton(bf, text="Cancel", width=130, height=46,
                  fg_color="transparent", border_width=2,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=dialog.destroy).pack(side="left", padx=5)
    ctk.CTkButton(bf, text="✔  Create Case", width=200, height=46,
                  fg_color=C["accent"], hover_color=C["accent_hover"],
                  font=_B(size=14), text_color="white",
                  command=save_case).pack(side="right", padx=5)


# ═══════════════════════════════════════════════════════════════════
# CASE VIEW
# ═══════════════════════════════════════════════════════════════════

def show_case_view(app):
    app.clear_window()
    C     = app.colors
    cases = app.load_json(app.cases_file)

    if app.current_case not in cases:
        messagebox.showerror("Error", "Case not found")
        show_dashboard(app)
        return

    case_data  = cases[app.current_case]
    main_frame = ctk.CTkFrame(app.root, fg_color="transparent")
    main_frame.pack(fill="both", expand=True, padx=20, pady=20)

    # Header bar
    hdr = ctk.CTkFrame(main_frame, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 14))
    ctk.CTkButton(hdr, text="← Back", width=110, height=36,
                  fg_color="transparent", border_width=1,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=lambda: show_dashboard(app)).pack(side="left")

    right_btns = ctk.CTkFrame(hdr, fg_color="transparent")
    right_btns.pack(side="right")

    # FIX: Refresh button — forces re-render and re-checks all block integrity live
    ctk.CTkButton(right_btns, text="🔄  Refresh", width=110, height=36,
                  fg_color=C["bg_light"], hover_color=C["bg_medium"],
                  font=_B(size=12), text_color=C["text_secondary"],
                  command=lambda: show_case_view(app)).pack(side="left", padx=6)

    ctk.CTkButton(right_btns, text="📄  Export PDF", width=135, height=36,
                  fg_color=C["warning"], hover_color=C["warning_light"],
                  font=_B(size=12), text_color="white",
                  command=lambda: _export_pdf(app)).pack(side="left", padx=6)
    ctk.CTkButton(right_btns, text="➕  Upload Evidence", width=160, height=36,
                  fg_color=C["accent"], hover_color=C["accent_hover"],
                  font=_B(size=13), text_color="white",
                  command=lambda: show_add_evidence(app)).pack(side="left")

    # Case info card
    dc = ctk.CTkFrame(main_frame, fg_color=C["bg_medium"], corner_radius=14)
    dc.pack(fill="x", pady=(0, 14))
    di = ctk.CTkFrame(dc, fg_color="transparent")
    di.pack(fill="x", padx=26, pady=18)
    ctk.CTkLabel(di, text=case_data.get("name", app.current_case),
                 font=_B(size=24), text_color=C["text"]).pack(anchor="w")
    ctk.CTkLabel(di, text=f"Case ID: {app.current_case}",
                 font=_F(size=12), text_color=C["text_secondary"]).pack(anchor="w", pady=3)

    desc = case_data.get("description", "")
    if desc:
        ctk.CTkLabel(di, text=desc, font=_F(size=12), wraplength=1000,
                     justify="left", text_color=C["text"]).pack(anchor="w", pady=3)

    officers     = app.load_json(app.officers_file)
    officer_names = []
    for oid in case_data.get("officers", []):
        od = officers.get(oid, {})
        officer_names.append(od.get("name", oid) if isinstance(od, dict) else oid)
    ctk.CTkLabel(di, text=f"👥  Officers: {', '.join(officer_names)}",
                 font=_F(size=12), text_color=C["text_secondary"]).pack(anchor="w")

    ctk.CTkLabel(main_frame, text="Evidence Blockchain",
                 font=_B(size=19), text_color=C["text"]).pack(anchor="w", pady=(6, 10))

    chain_scroll = ctk.CTkScrollableFrame(main_frame, fg_color="transparent")
    chain_scroll.pack(fill="both", expand=True)

    chain      = app.load_json(app.chain_file)
    case_blks  = [b for b in chain if b.get("case_id") == app.current_case]

    if not case_blks:
        ef = ctk.CTkFrame(chain_scroll, fg_color=C["bg_medium"], corner_radius=14)
        ef.pack(fill="both", expand=True, pady=40)
        ctk.CTkLabel(ef, text="📦  No Evidence Yet",
                     font=_B(size=22), text_color=C["text"]).pack(pady=(44, 8))
        ctk.CTkLabel(ef, text="Click 'Upload Evidence' to add the first piece of evidence",
                     font=_F(size=13), text_color=C["text_secondary"]).pack(pady=(0, 44))
    else:
        for i, block in enumerate(case_blks):
            create_evidence_block(chain_scroll, block, i, case_blks, app)

    app.log_audit("VIEW_CASE", app.current_case)


# ═══════════════════════════════════════════════════════════════════
# EVIDENCE BLOCK WIDGET
# ═══════════════════════════════════════════════════════════════════

def create_evidence_block(parent, block, index, case_blocks, app,
                           is_admin_view=False, case_id=None, content_ref=None):
    from blockchain import verify_block_integrity
    C = app.colors

    inadmissible_data = app.load_json(app.inadmissible_file)
    block_key         = str(block.get("block_index", ""))
    is_inadmissible   = block_key in inadmissible_data
    block_valid       = verify_block_integrity(app, block, index, case_blocks)

    if is_inadmissible:
        border_color = C["inadmissible_border"]
        header_color = "#2A1C00"
        status_text  = "⚠  INADMISSIBLE"
        status_color = "#F0C000"
        card_fg      = C["inadmissible_bg"]
    elif block_valid:
        border_color = C["valid_border"]
        header_color = C["valid_header"]
        status_text  = "✅  VALID"
        status_color = "#4ADE80"
        card_fg      = C["valid_bg"]
    else:
        border_color = C["tamper_border"]
        header_color = C["tamper_header"]
        status_text  = "❌  TAMPERED"
        status_color = "#F87171"
        card_fg      = C["tamper_bg"]

    # Chain link connector
    if index > 0:
        lk = ctk.CTkFrame(parent, fg_color="transparent", height=48)
        lk.pack(fill="x", pady=2)
        ctk.CTkLabel(lk, text="⛓️", font=ctk.CTkFont(size=20),
                     text_color=border_color).pack()

    card = ctk.CTkFrame(parent, fg_color=card_fg, corner_radius=14,
                        border_width=2, border_color=border_color)
    card.pack(fill="x", pady=6, padx=16)

    # Block header
    hf = ctk.CTkFrame(card, fg_color=header_color, corner_radius=11)
    hf.pack(fill="x", padx=3, pady=3)
    hc = ctk.CTkFrame(hf, fg_color="transparent")
    hc.pack(fill="x", padx=16, pady=10)
    ctk.CTkLabel(hc, text=f"📦  Evidence Block #{index + 1}",
                 font=_B(size=14), text_color="white").pack(side="left")
    ctk.CTkLabel(hc, text=status_text,
                 font=_B(size=13), text_color=status_color).pack(side="right")

    # Inadmissible banner
    if is_inadmissible:
        nb = ctk.CTkFrame(card, fg_color="#2A1C00", corner_radius=8)
        nb.pack(fill="x", padx=12, pady=(4, 0))
        idata = inadmissible_data[block_key]
        ctk.CTkLabel(nb,
                     text=(f"⚠  Marked inadmissible by {idata.get('marked_by', 'Admin')} "
                           f"on {idata.get('timestamp', '')[:19]}  |  "
                           f"Reason: {idata.get('reason', 'No reason given')}"),
                     font=_B(size=11), text_color="#F0C000",
                     wraplength=900, justify="left").pack(padx=12, pady=8, anchor="w")

    body = ctk.CTkFrame(card, fg_color="transparent")
    body.pack(fill="x", padx=20, pady=14)

    if block.get("filename"):
        ctk.CTkButton(body, text=f"📄  {block['filename']}",
                      font=_B(size=12), fg_color=C["primary"],
                      hover_color=C["primary_light"],
                      text_color=C["accent_light"],
                      command=lambda b=block: _open_evidence_file(app, b)).pack(anchor="w", pady=5)

    for icon, txt in [
        ("👤", f"Officer: {block.get('officer_id', '—')}"),
        ("🕐", f"Time: {block.get('timestamp', '')[:19]}"),
        ("⚡", f"Action: {block.get('action', '—')}"),
    ]:
        ctk.CTkLabel(body, text=f"{icon}  {txt}", font=_F(size=12),
                     text_color=C["text_secondary"]).pack(anchor="w", pady=2)

    if block.get("description"):
        df = ctk.CTkFrame(body, fg_color=C["bg_light"], corner_radius=10)
        df.pack(fill="x", pady=6)
        ctk.CTkLabel(df, text=block["description"], font=_F(size=12),
                     wraplength=900, justify="left",
                     text_color=C["text"]).pack(padx=14, pady=10, anchor="w")

    hashes_frame = ctk.CTkFrame(body, fg_color=C["dark"], corner_radius=10)
    hashes_frame.pack(fill="x", pady=4)
    hfi = ctk.CTkFrame(hashes_frame, fg_color="transparent")
    hfi.pack(fill="x", padx=14, pady=10)
    ctk.CTkLabel(hfi,
                 text=f"🔑  Block Hash: {block.get('current_hash', '')[:44]}…",
                 font=ctk.CTkFont(family="Consolas", size=10),
                 text_color=C["text_secondary"]).pack(anchor="w", pady=1)
    if block.get("file_hash"):
        ctk.CTkLabel(hfi,
                     text=f"🔎  File Hash:  {block['file_hash'][:44]}…",
                     font=ctk.CTkFont(family="Consolas", size=10),
                     text_color=C["text_secondary"]).pack(anchor="w", pady=1)

    # Admin inadmissible controls
    if is_admin_view and block.get("action") == "EVIDENCE_UPLOADED":
        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", pady=(10, 0))
        if is_inadmissible:
            ctk.CTkButton(
                btn_row, text="↩  Reverse Inadmissible Ruling",
                font=_B(size=12), height=36, width=245,
                fg_color=C["bg_medium"], hover_color=C["primary"],
                border_width=2, border_color=C["inadmissible_border"],
                text_color=C["inadmissible_border"],
                command=lambda b=block, c=case_id, cr=content_ref, li=index:
                    _reverse_inadmissible(app, b, c, cr, li)
            ).pack(side="right")
        else:
            ctk.CTkButton(
                btn_row, text="🚫  Mark as Inadmissible",
                font=_B(size=12), height=36, width=215,
                fg_color=C["inadmissible_bg"], hover_color="#3A2400",
                border_width=2, border_color=C["inadmissible_border"],
                text_color=C["inadmissible_border"],
                command=lambda b=block, c=case_id, cr=content_ref, li=index:
                    _confirm_inadmissible_dialog(app, b, c, cr, li)
            ).pack(side="right")


# ═══════════════════════════════════════════════════════════════════
# UPLOAD EVIDENCE
# ═══════════════════════════════════════════════════════════════════

def show_add_evidence(app):
    app.clear_window()
    C  = app.colors
    mf = ctk.CTkFrame(app.root, fg_color="transparent")
    mf.pack(fill="both", expand=True, padx=36, pady=30)

    hdr = ctk.CTkFrame(mf, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 22))
    ctk.CTkButton(hdr, text="← Back to Case", width=135, height=36,
                  fg_color="transparent", border_width=1,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=lambda: show_case_view(app)).pack(side="left")
    ctk.CTkLabel(hdr, text="Upload Evidence", font=_B(size=28),
                 text_color=C["text"]).pack(side="left", padx=22)
    ctk.CTkButton(hdr, text="🏠  Dashboard", width=120, height=36,
                  fg_color=C["primary"], hover_color=C["primary_light"],
                  text_color=C["accent_light"],
                  command=lambda: show_dashboard(app)).pack(side="right")

    fc = ctk.CTkFrame(mf, fg_color=C["bg_medium"], corner_radius=18)
    fc.pack(fill="both", expand=True)
    ff = ctk.CTkFrame(fc, fg_color="transparent")
    ff.pack(fill="both", expand=True, padx=36, pady=36)

    ci = ctk.CTkFrame(ff, fg_color=C["primary"], corner_radius=12)
    ci.pack(fill="x", pady=(0, 22))
    ctk.CTkLabel(ci, text=f"📁  Case: {app.current_case}",
                 font=_B(size=16), text_color=C["accent_light"]).pack(pady=14)

    ctk.CTkLabel(ff, text="Evidence Description  *", font=_B(size=13),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 6))
    desc_tb = app.make_textbox(ff, height=110,
                               placeholder="Describe the evidence and its relevance to the case…",
                               font=_F(size=12),
                               fg_color=C["bg_light"])
    desc_tb.pack(fill="x", pady=(0, 18))

    selected_file = ctk.StringVar(value="No file selected")
    ctk.CTkLabel(ff, text="Evidence File  *", font=_B(size=13),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 6))

    file_card = ctk.CTkFrame(ff, fg_color=C["bg_light"], corner_radius=12)
    file_card.pack(fill="x", pady=(0, 22))
    file_lbl = ctk.CTkLabel(file_card, textvariable=selected_file,
                             font=_F(size=12), text_color=C["text_secondary"])
    file_lbl.pack(side="left", padx=18, pady=14)

    def browse():
        fn = filedialog.askopenfilename(
            title="Select Evidence File",
            filetypes=[("All Files", "*.*"), ("Images", "*.png *.jpg *.jpeg"),
                       ("Videos", "*.mp4 *.avi"), ("Documents", "*.pdf *.docx")]
        )
        if fn:
            selected_file.set(os.path.basename(fn))
            file_lbl.configure(text_color=C["text"])
            browse_btn.configure(fg_color=C["success"])
            selected_file._fp = fn

    browse_btn = ctk.CTkButton(file_card, text="📁  Browse", width=130, height=38,
                               fg_color=C["accent"], hover_color=C["accent_hover"],
                               text_color="white", command=browse)
    browse_btn.pack(side="right", padx=18, pady=14)

    def save_ev():
        description = ("" if getattr(desc_tb, "_placeholder_active", False)
                       else desc_tb.get("1.0", "end-1c").strip())
        fp = getattr(selected_file, "_fp", None)
        if not description or not fp:
            messagebox.showerror("Error", "Please provide a description and select a file")
            return
        if not os.path.exists(fp):
            messagebox.showerror("Error", "Selected file not found")
            return
        try:
            fhash = hashlib.sha256(Path(fp).read_bytes()).hexdigest()
            fname = os.path.basename(fp)
            ts    = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            evfn  = f"{app.current_case}_{ts}_{fname}"
            shutil.copy2(fp, app.evidence_dir / evfn)

            # Update cases.json evidence list
            cases = app.load_json(app.cases_file)
            if app.current_case in cases:
                ev_list = cases[app.current_case].setdefault("evidence", [])
                ev_list.append({
                    "filename":   evfn,
                    "description": description,
                    "officer_id": app.current_officer,
                    "hash":       fhash,
                    "file_path":  fp,
                    "timestamp":  datetime.utcnow().isoformat(),
                })
                app.save_json(app.cases_file, cases)

            bidx = app.add_block(app.current_case, "EVIDENCE_UPLOADED",
                                  file_hash=fhash, filename=evfn, description=description)
            app.log_audit("EVIDENCE_UPLOADED", app.current_case,
                          f"Uploaded: {fname} (Block #{bidx})")
            messagebox.showinfo("Success", f"Evidence uploaded!\nBlock Index: {bidx}")
            show_case_view(app)
        except Exception as e:
            messagebox.showerror("Error", f"Upload failed:\n{e}")

    bf = ctk.CTkFrame(ff, fg_color="transparent")
    bf.pack(fill="x", pady=14)
    ctk.CTkButton(bf, text="Cancel", width=140, height=46,
                  fg_color="transparent", border_width=1,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=lambda: show_case_view(app)).pack(side="left", padx=5)
    ctk.CTkButton(bf, text="⬆  Upload to Blockchain", width=230, height=46,
                  fg_color=C["accent"], hover_color=C["accent_hover"],
                  font=_B(size=14), text_color="white",
                  command=save_ev).pack(side="right", padx=5)


# ═══════════════════════════════════════════════════════════════════
# INADMISSIBLE DIALOGS
# ═══════════════════════════════════════════════════════════════════

def _confirm_inadmissible_dialog(app, block, case_id, content_ref, local_index=None):
    C      = app.colors
    dialog = ctk.CTkToplevel(app.root)
    dialog.title("Mark Evidence Inadmissible")
    dialog.geometry("530x470")
    dialog.grab_set()
    dialog.resizable(False, False)
    dialog.configure(fg_color=C["bg_dark"])

    warn = ctk.CTkFrame(dialog, fg_color=C["inadmissible_bg"], corner_radius=0, height=68)
    warn.pack(fill="x")
    warn.pack_propagate(False)
    ctk.CTkLabel(warn, text="🚫  Mark Evidence as Inadmissible",
                 font=_B(size=17), text_color=C["inadmissible_border"]).pack(expand=True)

    body = ctk.CTkFrame(dialog, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=28, pady=18)

    display_num = (local_index + 1) if local_index is not None else block.get("block_index")
    info = ctk.CTkFrame(body, fg_color=C["bg_medium"], corner_radius=12)
    info.pack(fill="x", pady=(0, 14))
    ii = ctk.CTkFrame(info, fg_color="transparent")
    ii.pack(fill="x", padx=18, pady=12)
    ctk.CTkLabel(ii,
                 text=f"Block #{display_num}  •  {block.get('filename', 'N/A')}",
                 font=_B(size=13), text_color=C["text"]).pack(anchor="w")
    ctk.CTkLabel(ii,
                 text=f"Uploaded by {block.get('officer_id')} at {block.get('timestamp','')[:19]}",
                 font=_F(size=11), text_color=C["text_secondary"]).pack(anchor="w", pady=(3, 0))

    ctk.CTkLabel(body, text="Reason for Inadmissibility  *", font=_B(size=13),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 6))
    reason_tb = app.make_textbox(body, height=90,
                                  placeholder="Enter the legal or procedural reason…",
                                  font=_F(size=12), fg_color=C["bg_medium"])
    reason_tb.pack(fill="x", pady=(0, 14))

    ctk.CTkLabel(body,
                 text="⚠  The blockchain chain integrity will NOT be broken.\n"
                      "   This block will be visually flagged for admin review.",
                 font=_F(size=11), text_color=C["text_secondary"],
                 justify="left").pack(anchor="w", pady=(0, 14))

    btn_row = ctk.CTkFrame(body, fg_color="transparent")
    btn_row.pack(fill="x")

    def do_mark():
        reason = ("" if getattr(reason_tb, "_placeholder_active", False)
                  else reason_tb.get("1.0", "end-1c").strip())
        if not reason:
            messagebox.showerror("Error", "Please provide a reason.", parent=dialog)
            return
        data = app.load_json(app.inadmissible_file)
        data[str(block["block_index"])] = {
            "case_id":     case_id,
            "block_index": block["block_index"],
            "filename":    block.get("filename", ""),
            "reason":      reason,
            "marked_by":   app.current_officer,
            "timestamp":   datetime.utcnow().isoformat(),
        }
        app.save_json(app.inadmissible_file, data)
        app.log_audit("EVIDENCE_INADMISSIBLE", case_id,
                      f"Block #{block['block_index']} marked inadmissible. Reason: {reason}")
        dialog.destroy()
        messagebox.showinfo("Marked",
                            f"Block #{block['block_index']} marked as inadmissible.")
        show_admin_case_chain(app, case_id, content_ref)

    ctk.CTkButton(btn_row, text="Cancel", width=130, height=46,
                  fg_color="transparent", border_width=1,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=dialog.destroy).pack(side="left", padx=(0, 8))
    ctk.CTkButton(btn_row, text="🚫  Confirm Inadmissible", width=235, height=46,
                  fg_color=C["inadmissible_bg"], hover_color="#3A2400",
                  border_width=2, border_color=C["inadmissible_border"],
                  font=_B(size=13), text_color=C["inadmissible_border"],
                  command=do_mark).pack(side="right")


def _reverse_inadmissible(app, block, case_id, content_ref, local_index=None):
    display_num = (local_index + 1) if local_index is not None else block.get("block_index")
    if not messagebox.askyesno(
        "Reverse Ruling",
        f"Reverse inadmissible ruling for Block #{display_num}?\n\n"
        "This will restore the block to its previous status."
    ):
        return
    data = app.load_json(app.inadmissible_file)
    data.pop(str(block["block_index"]), None)
    app.save_json(app.inadmissible_file, data)
    app.log_audit("INADMISSIBLE_REVERSED", case_id,
                  f"Admin {app.current_officer} reversed ruling for Block #{block['block_index']}")
    messagebox.showinfo("Reversed", f"Ruling for Block #{display_num} removed.")
    show_admin_case_chain(app, case_id, content_ref)


# ── Open evidence file ───────────────────────────────────────────────

def _open_evidence_file(app, block):
    import subprocess, sys
    fn = block.get("filename")
    if not fn:
        return
    ep = app.evidence_dir / fn
    if not ep.exists():
        messagebox.showerror("Error", "Evidence file not found on disk")
        return
    try:
        if sys.platform == "win32":
            os.startfile(ep)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(ep)])
        else:
            subprocess.run(["xdg-open", str(ep)])
        app.log_audit("VIEW_EVIDENCE", app.current_case, f"Opened: {fn}")
        # FIX: Auto-refresh case view after 3 seconds so tampered blocks
        # turn red without needing to navigate away and back.
        app.root.after(3000, lambda: show_case_view(app))
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open file:\n{e}")


# ── Audit log page (officer) ─────────────────────────────────────────

def _show_audit_log(app):
    from audit import create_audit_entry
    app.log_audit("VIEW_AUDIT_LOG")
    app.clear_window()
    C  = app.colors
    mf = ctk.CTkFrame(app.root, fg_color="transparent")
    mf.pack(fill="both", expand=True, padx=36, pady=30)

    hdr = ctk.CTkFrame(mf, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 22))
    ctk.CTkButton(hdr, text="← Back", width=100, height=36,
                  fg_color="transparent", border_width=1,
                  border_color=C["text_secondary"],
                  text_color=C["text_secondary"],
                  command=lambda: show_dashboard(app)).pack(side="left")
    ctk.CTkLabel(hdr, text="Audit Log", font=_B(size=28),
                 text_color=C["text"]).pack(side="left", padx=22)

    lf = ctk.CTkScrollableFrame(mf, fg_color="transparent")
    lf.pack(fill="both", expand=True)
    entries = app.load_json(app.audit_file)
    if not entries:
        ctk.CTkLabel(lf, text="No audit entries yet.", font=_F(size=15),
                     text_color=C["text_secondary"]).pack(pady=60)
        return

    # FIX: Only render the latest 50 entries to prevent UI lag.
    # Creating thousands of widgets at once freezes the main thread.
    recent = list(reversed(entries))[:50]
    for entry in recent:
        create_audit_entry(lf, entry, app)
    if len(entries) > 50:
        ctk.CTkLabel(lf,
                     text=f"Showing latest 50 of {len(entries)} total entries.",
                     font=_F(size=11), text_color=C["text_secondary"]).pack(pady=10)


def _export_pdf(app):
    from audit import export_pdf_certificate
    export_pdf_certificate(app)


# ═══════════════════════════════════════════════════════════════════
# ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════════

def show_admin_dashboard(app):
    app.clear_window()
    C = app.colors

    admins     = app.load_json(app.admins_file)
    admin_name = admins.get(app.current_officer, {}).get("name", app.current_officer)

    main = ctk.CTkFrame(app.root, fg_color="transparent")
    main.pack(fill="both", expand=True)

    # ── Sidebar ──────────────────────────────────────────────────────
    sidebar = ctk.CTkFrame(main, width=265, corner_radius=0, fg_color=C["admin_medium"])
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    sh = ctk.CTkFrame(sidebar, fg_color=C["admin_accent"], corner_radius=0, height=110)
    sh.pack(fill="x")
    sh.pack_propagate(False)
    ctk.CTkLabel(sh, text="🛡  TraceLock",
                 font=_B(size=21), text_color="white").pack(pady=(20, 2))
    ctk.CTkLabel(sh, text="ADMIN PORTAL",
                 font=_F(size=10), text_color="#D8C4F0").pack()

    ai = ctk.CTkFrame(sidebar, fg_color=C["admin_bg"], corner_radius=12)
    ai.pack(fill="x", padx=12, pady=14)
    ctk.CTkLabel(ai, text=f"🛡  {admin_name}",
                 font=_B(size=13), text_color="white").pack(pady=(12, 2))
    ctk.CTkLabel(ai, text=app.current_officer,
                 font=_F(size=11), text_color=C["text_secondary"]).pack(pady=(0, 12))

    nav = ctk.CTkFrame(sidebar, fg_color="transparent")
    nav.pack(fill="both", expand=True, padx=12, pady=8)

    content = ctk.CTkFrame(main, fg_color=C["bg_dark"])
    content.pack(side="right", fill="both", expand=True)

    def show_section(fn):
        for w in content.winfo_children():
            w.destroy()
        fn(content)

    def nav_btn(text, cmd, active=False):
        ctk.CTkButton(
            nav, text=text, font=_B(size=13), height=42,
            fg_color=C["admin_accent"] if active else "transparent",
            hover_color=C["admin_hover"],
            border_width=0 if active else 1,
            border_color=C["admin_accent"],
            text_color="white",
            anchor="w", command=cmd
        ).pack(fill="x", pady=4)

    nav_btn("📊  Overview",           lambda: show_section(lambda c: _admin_overview(app, c)),         active=True)
    nav_btn("👥  Manage Officers",    lambda: show_section(lambda c: _admin_manage_officers(app, c)))
    nav_btn("📁  All Cases",          lambda: show_section(lambda c: _admin_all_cases(app, c)))
    nav_btn("📋  Audit Log",          lambda: show_section(lambda c: _admin_audit_log_section(app, c)))
    nav_btn("🔗  Blockchain Status",  lambda: show_section(lambda c: _admin_chain_status(app, c)))

    ctk.CTkButton(sidebar, text="🚪  Logout", height=42, font=_B(size=13),
                  fg_color=C["danger"], hover_color=C["danger_light"],
                  text_color="white",
                  command=lambda: _logout(app)).pack(side="bottom", fill="x", padx=12, pady=12)

    _admin_overview(app, content)


# ── Overview ─────────────────────────────────────────────────────────

def _admin_overview(app, content):
    from audit import create_audit_entry
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)

    ctk.CTkLabel(scroll, text="Admin Overview", font=_B(size=30),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 20))

    cases    = app.load_json(app.cases_file)
    officers = app.load_json(app.officers_file)
    audit    = app.load_json(app.audit_file)
    chain    = app.load_json(app.chain_file)

    active_off = sum(1 for o in officers.values()
                     if (isinstance(o, dict) and o.get("active", True)) or isinstance(o, str))

    stats_row = ctk.CTkFrame(scroll, fg_color="transparent")
    stats_row.pack(fill="x", pady=(0, 22))

    for icon, val, label, color in [
        ("📁", str(len(cases)),   "Total Cases",     C["accent"]),
        ("👥", str(active_off),   "Active Officers", C["valid_border"]),
    ]:
        sc = ctk.CTkFrame(stats_row, fg_color=C["bg_medium"], corner_radius=16)
        sc.pack(side="left", fill="x", expand=True, padx=6)
        ctk.CTkLabel(sc, text=icon, font=ctk.CTkFont(size=30)).pack(pady=(20, 4))
        ctk.CTkLabel(sc, text=val,  font=_B(size=26), text_color=color).pack()
        ctk.CTkLabel(sc, text=label, font=_F(size=12),
                     text_color=C["text_secondary"]).pack(pady=(0, 20))

    ctk.CTkLabel(scroll, text="Recent Activity", font=_B(size=18),
                 text_color=C["text"]).pack(anchor="w", pady=(8, 10))
    for entry in list(reversed(audit))[:8]:
        create_audit_entry(scroll, entry, app)


# ── Manage Officers ───────────────────────────────────────────────────

def _admin_manage_officers(app, content):
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)

    hdr = ctk.CTkFrame(scroll, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 20))
    ctk.CTkLabel(hdr, text="Manage Officers", font=_B(size=30),
                 text_color=C["text"]).pack(side="left")
    ctk.CTkButton(hdr, text="➕  Add Officer", font=_B(size=13),
                  height=40, width=155,
                  fg_color=C["admin_accent"], hover_color=C["admin_hover"],
                  text_color="white",
                  command=lambda: _admin_add_officer_dialog(app, content)).pack(side="right")

    for oid, odata in app.load_json(app.officers_file).items():
        _officer_card(app, scroll, oid, odata, content)


def _officer_card(app, parent, oid, odata, content_ref):
    C      = app.colors
    active = odata.get("active", True) if isinstance(odata, dict) else True
    name   = odata.get("name", oid)    if isinstance(odata, dict) else f"Officer {oid}"

    card = ctk.CTkFrame(parent, fg_color=C["bg_medium"], corner_radius=14)
    card.pack(fill="x", pady=8)
    row = ctk.CTkFrame(card, fg_color="transparent")
    row.pack(fill="x", padx=20, pady=18)

    dot = ctk.CTkFrame(row, width=12, height=12,
                       fg_color=C["valid_border"] if active else C["tamper_border"],
                       corner_radius=6)
    dot.pack(side="left", padx=(0, 14))

    info = ctk.CTkFrame(row, fg_color="transparent")
    info.pack(side="left", fill="both", expand=True)
    ctk.CTkLabel(info, text=name, font=_B(size=15),
                 text_color=C["text"]).pack(anchor="w")
    ctk.CTkLabel(info, text=f"ID: {oid}  •  {'Active' if active else 'Deactivated'}",
                 font=_F(size=11), text_color=C["text_secondary"]).pack(anchor="w")

    act = ctk.CTkFrame(row, fg_color="transparent")
    act.pack(side="right")

    ctk.CTkButton(act, text="🔑  Reset Password", font=_B(size=12), height=36, width=148,
                  fg_color=C["warning"], hover_color=C["warning_light"],
                  text_color="white",
                  command=lambda o=oid: _admin_reset_password_dialog(app, o, content_ref)
                  ).pack(side="left", padx=4)
    ctk.CTkButton(act,
                  text="🔒  Deactivate" if active else "✅  Activate",
                  font=_B(size=12), height=36, width=135,
                  fg_color=C["danger"] if active else C["success"],
                  hover_color=C["danger_light"] if active else C["success_light"],
                  text_color="white",
                  command=lambda o=oid, a=active: _toggle_officer(app, o, a, content_ref)
                  ).pack(side="left", padx=4)


def _toggle_officer(app, oid, currently_active, content_ref):
    action = "deactivate" if currently_active else "activate"
    if not messagebox.askyesno("Confirm",
                               f"Are you sure you want to {action} officer {oid}?"):
        return
    officers = app.load_json(app.officers_file)
    if isinstance(officers[oid], dict):
        officers[oid]["active"] = not currently_active
    app.save_json(app.officers_file, officers)
    app.log_audit(f"OFFICER_{action.upper()}D",
                  details=f"Admin {app.current_officer} {action}d officer {oid}")
    messagebox.showinfo("Success", f"Officer {oid} has been {action}d.")
    for w in content_ref.winfo_children():
        w.destroy()
    _admin_manage_officers(app, content_ref)


def _admin_reset_password_dialog(app, oid, content_ref):
    C      = app.colors
    dialog = ctk.CTkToplevel(app.root)
    dialog.title(f"Reset Password — {oid}")
    dialog.geometry("430x310")
    dialog.grab_set()
    dialog.configure(fg_color=C["bg_dark"])

    ctk.CTkLabel(dialog, text=f"Reset Password for {oid}",
                 font=_B(size=18), text_color=C["text"]).pack(pady=20)

    for lbl_text, attr in [("New Password", "new_pw"), ("Confirm Password", "conf_pw")]:
        ctk.CTkLabel(dialog, text=lbl_text, font=_F(size=13),
                     text_color=C["text"]).pack(anchor="w", padx=30)
        e = ctk.CTkEntry(dialog, show="●", height=46, font=_F(size=13),
                         fg_color=C["bg_medium"], border_width=0, text_color=C["text"])
        e.pack(fill="x", padx=30, pady=(4, 10))
        if attr == "new_pw":
            new_pw = e
        else:
            conf_pw = e

    def do_reset():
        p1, p2 = new_pw.get(), conf_pw.get()
        if not p1:
            messagebox.showerror("Error", "Password cannot be empty", parent=dialog); return
        if p1 != p2:
            messagebox.showerror("Error", "Passwords do not match", parent=dialog); return
        officers = app.load_json(app.officers_file)
        if isinstance(officers[oid], dict):
            officers[oid]["password"] = p1
        app.save_json(app.officers_file, officers)
        app.log_audit("PASSWORD_RESET", details=f"Admin reset password for {oid}")
        messagebox.showinfo("Success", f"Password for {oid} reset.", parent=dialog)
        dialog.destroy()

    ctk.CTkButton(dialog, text="Reset Password", command=do_reset,
                  height=46, font=_B(size=13),
                  fg_color=C["admin_accent"], hover_color=C["admin_hover"],
                  text_color="white").pack(fill="x", padx=30, pady=10)


def _admin_add_officer_dialog(app, content_ref):
    C      = app.colors
    dialog = ctk.CTkToplevel(app.root)
    dialog.title("Add New Officer")
    dialog.geometry("450x430")
    dialog.grab_set()
    dialog.configure(fg_color=C["bg_dark"])

    ctk.CTkLabel(dialog, text="Add New Officer",
                 font=_B(size=20), text_color=C["text"]).pack(pady=20)

    fields = {}
    for lbl, ph in [("Officer ID", "e.g. OFF005"),
                    ("Full Name",  "e.g. Alex Johnson"),
                    ("Password",   "Set initial password")]:
        ctk.CTkLabel(dialog, text=lbl, font=_F(size=13),
                     text_color=C["text"]).pack(anchor="w", padx=30)
        kw = {"show": "●"} if lbl == "Password" else {}
        e  = ctk.CTkEntry(dialog, placeholder_text=ph, height=46,
                          font=_F(size=13), fg_color=C["bg_medium"],
                          border_width=0, text_color=C["text"], **kw)
        e.pack(fill="x", padx=30, pady=(4, 14))
        fields[lbl] = e

    def do_add():
        oid  = fields["Officer ID"].get().strip()
        name = fields["Full Name"].get().strip()
        pwd  = fields["Password"].get()
        if not all([oid, name, pwd]):
            messagebox.showerror("Error", "All fields required", parent=dialog); return
        officers = app.load_json(app.officers_file)
        if oid in officers:
            messagebox.showerror("Error", "Officer ID already exists", parent=dialog); return
        officers[oid] = {"password": pwd, "name": name, "active": True}
        app.save_json(app.officers_file, officers)
        app.log_audit("OFFICER_ADDED", details=f"Admin added officer {oid} ({name})")
        messagebox.showinfo("Success", f"Officer {oid} added.", parent=dialog)
        dialog.destroy()
        for w in content_ref.winfo_children():
            w.destroy()
        _admin_manage_officers(app, content_ref)

    ctk.CTkButton(dialog, text="✔  Add Officer", command=do_add,
                  height=48, font=_B(size=14),
                  fg_color=C["admin_accent"], hover_color=C["admin_hover"],
                  text_color="white").pack(fill="x", padx=30, pady=8)


# ── All Cases ─────────────────────────────────────────────────────────

def _admin_all_cases(app, content):
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)

    ctk.CTkLabel(scroll, text="All Cases", font=_B(size=30),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 20))

    cases = app.load_json(app.cases_file)
    if not cases:
        ctk.CTkLabel(scroll, text="No cases found.", font=_F(size=16),
                     text_color=C["text_secondary"]).pack(pady=60)
        return

    officers = app.load_json(app.officers_file)
    for cid, cdata in cases.items():
        card = ctk.CTkFrame(scroll, fg_color=C["bg_medium"], corner_radius=14)
        card.pack(fill="x", pady=8)
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=16)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(info, text=cdata.get("name", cid), font=_B(size=16),
                     text_color=C["text"]).pack(anchor="w")

        names = []
        for oid in cdata.get("officers", []):
            od = officers.get(oid, {})
            names.append(od.get("name", oid) if isinstance(od, dict) else oid)
        ctk.CTkLabel(info,
                     text=f"ID: {cid}  •  Officers: {', '.join(names)}",
                     font=_F(size=11), text_color=C["text_secondary"]).pack(anchor="w", pady=2)

        desc = cdata.get("description", "")
        if len(desc) > 90:
            desc = desc[:90] + "…"
        if desc:
            ctk.CTkLabel(info, text=desc, font=_F(size=11),
                         text_color=C["text_secondary"],
                         wraplength=720, justify="left").pack(anchor="w")

        ctk.CTkButton(row, text="View Chain →", font=_B(size=12),
                      width=130, height=36,
                      fg_color=C["admin_accent"], hover_color=C["admin_hover"],
                      text_color="white",
                      command=lambda c=cid: show_admin_case_chain(app, c, content)
                      ).pack(side="right")


def show_admin_case_chain(app, case_id, content_ref):
    for w in content_ref.winfo_children():
        w.destroy()
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content_ref, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)

    hdr = ctk.CTkFrame(scroll, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 20))

    def go_back():
        for w in content_ref.winfo_children():
            w.destroy()
        _admin_all_cases(app, content_ref)

    ctk.CTkButton(hdr, text="← Back to All Cases", fg_color="transparent",
                  border_width=1, border_color=C["text_secondary"],
                  text_color=C["text_secondary"], height=36,
                  font=_F(size=13), command=go_back).pack(side="left")
    ctk.CTkLabel(hdr, text=f"Evidence Chain — {case_id}", font=_B(size=26),
                 text_color=C["text"]).pack(side="left", padx=20)

    # Legend
    leg = ctk.CTkFrame(scroll, fg_color=C["bg_medium"], corner_radius=12)
    leg.pack(fill="x", pady=(0, 16))
    li = ctk.CTkFrame(leg, fg_color="transparent")
    li.pack(padx=20, pady=10, anchor="w")
    ctk.CTkLabel(li, text="Legend: ", font=_B(size=12),
                 text_color=C["text_secondary"]).pack(side="left")
    for dot_color, label in [
        (C["valid_border"],        "Valid"),
        (C["tamper_border"],       "Tampered"),
        (C["inadmissible_border"], "Inadmissible"),
    ]:
        dot = ctk.CTkFrame(li, width=13, height=13, fg_color=dot_color, corner_radius=6)
        dot.pack(side="left", padx=(12, 4))
        ctk.CTkLabel(li, text=label, font=_F(size=12),
                     text_color=C["text_secondary"]).pack(side="left")

    chain      = app.load_json(app.chain_file)
    case_blks  = [b for b in chain if b.get("case_id") == case_id]

    if not case_blks:
        ctk.CTkLabel(scroll, text="No evidence blocks for this case.",
                     font=_F(size=15), text_color=C["text_secondary"]).pack(pady=60)
        return

    for i, block in enumerate(case_blks):
        create_evidence_block(scroll, block, i, case_blks, app,
                              is_admin_view=True, case_id=case_id,
                              content_ref=content_ref)

    app.log_audit("ADMIN_VIEW_CHAIN", case_id,
                  f"Admin {app.current_officer} viewed chain")


# ── Audit Log (admin) ─────────────────────────────────────────────────

def _admin_audit_log_section(app, content):
    from audit import create_audit_entry
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)
    ctk.CTkLabel(scroll, text="Full Audit Log", font=_B(size=30),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 20))
    entries = app.load_json(app.audit_file)
    if not entries:
        ctk.CTkLabel(scroll, text="No audit entries yet.", font=_F(size=15),
                     text_color=C["text_secondary"]).pack(pady=60)
        return

    # FIX: Only render the latest 50 entries to prevent UI lag.
    # Creating thousands of widgets at once freezes the main thread.
    recent = list(reversed(entries))[:50]
    for entry in recent:
        create_audit_entry(scroll, entry, app)
    if len(entries) > 50:
        ctk.CTkLabel(scroll,
                     text=f"Showing latest 50 of {len(entries)} total entries.",
                     font=_F(size=11), text_color=C["text_secondary"]).pack(pady=10)


# ── Blockchain Status ─────────────────────────────────────────────────

def _admin_chain_status(app, content):
    from blockchain import verify_chain
    C      = app.colors
    scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=26, pady=26)
    ctk.CTkLabel(scroll, text="Blockchain Integrity Status", font=_B(size=30),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 20))

    # Overall chain check
    chain_ok, bad_idx, reason = verify_chain(app)
    overall_frame = ctk.CTkFrame(scroll, fg_color=C["bg_medium"], corner_radius=14)
    overall_frame.pack(fill="x", pady=(0, 18))
    oi = ctk.CTkFrame(overall_frame, fg_color="transparent")
    oi.pack(fill="x", padx=22, pady=16)
    ctk.CTkLabel(oi, text="Overall Chain Status", font=_B(size=16),
                 text_color=C["text"]).pack(side="left")
    oc = C["valid_border"] if chain_ok else C["tamper_border"]
    ot = "✅  All blocks valid" if chain_ok else f"❌  Issue at block #{bad_idx}: {reason}"
    ctk.CTkLabel(oi, text=ot, font=_B(size=15), text_color=oc).pack(side="right")

    ctk.CTkLabel(scroll, text="Per-Case Verification", font=_B(size=18),
                 text_color=C["text"]).pack(anchor="w", pady=(0, 10))

    cases = app.load_json(app.cases_file)
    if not cases:
        ctk.CTkLabel(scroll, text="No cases found.", font=_F(size=14),
                     text_color=C["text_secondary"]).pack(pady=20)
        return

    for cid, cdata in cases.items():
        cv, _, cr = verify_chain(app, cid)
        c_color   = C["valid_border"] if cv else C["tamper_border"]
        c_text    = "✅  Valid" if cv else f"❌  {cr}"
        row = ctk.CTkFrame(scroll, fg_color=C["bg_medium"], corner_radius=12)
        row.pack(fill="x", pady=4)
        inner = ctk.CTkFrame(row, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=12)
        ctk.CTkLabel(inner, text=f"{cid} — {cdata.get('name', '')}",
                     font=_B(size=13), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(inner, text=c_text, font=_B(size=13),
                     text_color=c_color).pack(side="right")