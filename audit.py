"""
audit.py — TraceLock Module 4
Audit log entry rendering and PDF certificate export.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import subprocess
import sys
import os


# ── Audit entry widget ───────────────────────────────────────────────

def create_audit_entry(parent, entry: dict, app):
    C    = app.colors
    role = entry.get("role", "officer")

    ef = ctk.CTkFrame(parent, fg_color=C["bg_medium"], corner_radius=12)
    ef.pack(fill="x", pady=4, padx=2)

    c = ctk.CTkFrame(ef, fg_color="transparent")
    c.pack(fill="x", padx=16, pady=12)

    hdr = ctk.CTkFrame(c, fg_color="transparent")
    hdr.pack(fill="x", pady=(0, 6))

    action_color = C["admin_light"] if role == "admin" else C["accent_light"]
    ctk.CTkLabel(hdr, text=entry.get("action", "—"),
                 font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                 text_color=action_color).pack(side="left")
    ctk.CTkLabel(hdr, text=entry.get("timestamp", "")[:19],
                 font=ctk.CTkFont(family="Segoe UI", size=11),
                 text_color=C["text_secondary"]).pack(side="right")

    dr = ctk.CTkFrame(c, fg_color="transparent")
    dr.pack(fill="x")

    badge = "🛡" if role == "admin" else "👤"
    ctk.CTkLabel(dr, text=f"{badge} {entry.get('officer_id', '—')}",
                 font=ctk.CTkFont(family="Segoe UI", size=12),
                 text_color=C["text_secondary"]).pack(side="left", padx=(0, 18))
    ctk.CTkLabel(dr, text=f"📁 {entry.get('case_id', 'N/A')}",
                 font=ctk.CTkFont(family="Segoe UI", size=12),
                 text_color=C["text_secondary"]).pack(side="left")

    if entry.get("details"):
        ctk.CTkLabel(c, text=entry["details"],
                     font=ctk.CTkFont(family="Segoe UI", size=11),
                     text_color=C["text_secondary"],
                     wraplength=900, justify="left").pack(anchor="w", pady=(4, 0))


# ── PDF certificate export ───────────────────────────────────────────

def export_pdf_certificate(app):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors as rl_colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                         Paragraph, Spacer)
        from reportlab.lib.units import inch
        from blockchain import verify_chain, verify_block_integrity

        cases      = app.load_json(app.cases_file)
        case_data  = cases[app.current_case]
        chain      = app.load_json(app.chain_file)
        case_blks  = [b for b in chain if b.get("case_id") == app.current_case]

        _, _, status = verify_chain(app, app.current_case)

        fname = (f"{app.current_case}_cert_"
                 f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf")
        fpath = app.data_dir / fname

        doc    = SimpleDocTemplate(str(fpath), pagesize=letter)
        story  = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "TLTitle", parent=styles["Heading1"],
            fontSize=24, textColor=rl_colors.HexColor("#3A7BD5"),
            spaceAfter=6, alignment=1,
        )

        story += [
            Paragraph("🔐 TraceLock", title_style),
            Paragraph("EVIDENCE INTEGRITY CERTIFICATE", title_style),
            Spacer(1, 0.35 * inch),
            Paragraph(f"<b>Case ID:</b> {app.current_case}",             styles["Normal"]),
            Paragraph(f"<b>Case Name:</b> {case_data['name']}",          styles["Normal"]),
            Paragraph(f"<b>Description:</b> {case_data['description']}", styles["Normal"]),
            Paragraph(f"<b>Officers:</b> {', '.join(case_data['officers'])}", styles["Normal"]),
            Spacer(1, 0.2 * inch),
            Paragraph(f"<b>Blockchain Status:</b> {status}",             styles["Normal"]),
            Spacer(1, 0.2 * inch),
            Paragraph("<b>Evidence Blocks</b>", styles["Heading2"]),
            Spacer(1, 0.1 * inch),
        ]

        inadmissible_data = app.load_json(app.inadmissible_file)
        tdata = [["Block #", "Timestamp", "Officer", "Filename", "Status"]]

        for i, b in enumerate(case_blks):
            bkey = str(b["block_index"])
            if bkey in inadmissible_data:
                st = "INADMISSIBLE"
            else:
                # FIX: use verify_block_integrity so that hash integrity,
                # chain linkage (prev_hash), AND physical file hash are all
                # checked — matching what verify_chain() reports in the header.
                st = "VALID" if verify_block_integrity(app, b, i, case_blks) else "TAMPERED"
            tdata.append([
                str(i + 1),
                b.get("timestamp", "")[:19],
                b.get("officer_id", ""),
                (b.get("filename") or "N/A")[:25],
                st,
            ])

        table = Table(tdata, colWidths=[0.6*inch, 1.4*inch, 0.8*inch, 1.8*inch, 1.8*inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), rl_colors.HexColor("#3A7BD5")),
            ("TEXTCOLOR",  (0, 0), (-1, 0), rl_colors.whitesmoke),
            ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), rl_colors.HexColor("#F4F4F4")),
            ("GRID",       (0, 0), (-1, -1), 1, rl_colors.HexColor("#CCCCCC")),
        ]))

        story += [
            table,
            Spacer(1, 0.35 * inch),
            Paragraph(f"<b>Issued By:</b> {app.current_officer}", styles["Normal"]),
            Paragraph(f"<b>Date:</b> {datetime.utcnow().isoformat()[:19]}", styles["Normal"]),
            Spacer(1, 0.2 * inch),
            Paragraph(
                "<i>Certificate generated by TraceLock — SHA-256 blockchain verification.</i>",
                styles["Italic"]
            ),
        ]

        doc.build(story)
        app.log_audit("EXPORT_CERTIFICATE", app.current_case, f"Exported: {fname}")
        messagebox.showinfo("Success", f"Certificate saved:\n{fname}")

        if sys.platform == "win32":
            os.startfile(fpath)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(fpath)])
        else:
            subprocess.run(["xdg-open", str(fpath)])

    except ImportError:
        messagebox.showerror("Error", "Install reportlab:\n  pip install reportlab")
    except Exception as e:
        messagebox.showerror("Error", f"PDF export failed:\n{e}")