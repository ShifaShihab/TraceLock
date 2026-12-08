"""
main.py — TraceLock Entry Point
Run with: python main.py
"""

import customtkinter as ctk
from pathlib import Path
import json

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class TraceLockApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("TraceLock — Evidence Integrity System")
        self.root.geometry("1400x900")
        self.root.minsize(1100, 700)

        # ── Color palette ──────────────────────────────────────────────
        self.colors = {
            # Backgrounds — cool slate-charcoal
            "bg_dark":        "#0D1117",
            "bg_medium":      "#161B22",
            "bg_light":       "#21262D",
            "dark":           "#090D13",
            # Text
            "text":           "#E6EDF3",
            "text_dark":      "#000000",
            "text_secondary": "#6E7681",
            # Officer portal — refined indigo-blue
            "accent":         "#2F81F7",
            "accent_hover":   "#1F6FEB",
            "accent_light":   "#58A6FF",
            "primary":        "#0D1F3C",
            "primary_light":  "#132952",
            # Status
            "success":        "#1A4D2E",
            "success_light":  "#196630",
            "danger":         "#3D1A1A",
            "danger_light":   "#5A2020",
            "warning":        "#2D2008",
            "warning_light":  "#3D2C0A",
            # Admin portal — deep teal
            "admin_accent":   "#4020CE",
            "admin_hover":    "#5818C0",
            "admin_light":    "#6D24F3",
            "admin_bg":       "#030F14",
            "admin_medium":   "#071820",
            # Evidence status
            "valid_border":   "#3FB950",
            "valid_bg":       "#0A1F10",
            "valid_header":   "#0F2D18",
            "tamper_border":  "#DA3633",
            "tamper_bg":      "#160806",
            "tamper_header":  "#2D0E0C",
            # Inadmissible — amber
            "inadmissible":        "#3D2800",
            "inadmissible_bg":     "#120D02",
            "inadmissible_border": "#D29922",
        }

        # ── Fonts ──────────────────────────────────────────────────────
        self.font_title   = ctk.CTkFont(family="Segoe UI", size=28, weight="bold")
        self.font_heading = ctk.CTkFont(family="Segoe UI", size=18, weight="bold")
        self.font_body    = ctk.CTkFont(family="Segoe UI", size=13)
        self.font_small   = ctk.CTkFont(family="Segoe UI", size=11)
        self.font_mono    = ctk.CTkFont(family="Consolas",  size=10)

        # ── Data paths ─────────────────────────────────────────────────
        self.data_dir     = Path("data")
        self.data_dir.mkdir(exist_ok=True)
        self.evidence_dir = self.data_dir / "evidence"
        self.evidence_dir.mkdir(exist_ok=True)

        self.chain_file        = self.data_dir / "chain.json"
        self.cases_file        = self.data_dir / "cases.json"
        self.officers_file     = self.data_dir / "officers.json"
        self.audit_file        = self.data_dir / "audit.json"
        self.admins_file       = self.data_dir / "admins.json"
        self.inadmissible_file = self.data_dir / "inadmissible.json"

        # ── Session state ──────────────────────────────────────────────
        self.current_officer = None
        self.current_case    = None
        self.current_role    = None   # "officer" | "admin"

        self._initialize_data()

        from auth import show_login_page
        show_login_page(self)

    # ── Data bootstrap ─────────────────────────────────────────────────

    def _initialize_data(self):
        if not self.admins_file.exists():
            self.save_json(self.admins_file, {
                "ADMIN001": {"password": "admin@123", "name": "Super Admin",    "role": "superadmin"},
                "ADMIN002": {"password": "admin456",  "name": "System Manager", "role": "admin"},
            })

        if not self.officers_file.exists():
            self.save_json(self.officers_file, {
                "OFF001": {"password": "pass123", "name": "John Smith",    "active": True},
                "OFF002": {"password": "pass123", "name": "Sarah Johnson", "active": True},
                "OFF003": {"password": "pass123", "name": "Michael Brown", "active": True},
                "OFF004": {"password": "pass123", "name": "Emily Davis",   "active": True},
            })
        else:
            # Migrate old flat format  {"01": "p1"}  →  dict format
            raw = self.load_json(self.officers_file)
            changed = False
            for oid, val in raw.items():
                if isinstance(val, str):
                    raw[oid] = {"password": val, "name": f"Officer {oid}", "active": True}
                    changed = True
            if changed:
                self.save_json(self.officers_file, raw)

        if not self.chain_file.exists():
            from blockchain import create_genesis_block
            self.save_json(self.chain_file, [create_genesis_block()])
        else:
            # Migrate old chain schema  (hash → current_hash, previous_hash → prev_hash)
            chain   = self.load_json(self.chain_file)
            changed = False
            for b in chain:
                if "current_hash" not in b:
                    b["current_hash"] = b.pop("hash", "")
                    changed = True
                if "prev_hash" not in b:
                    b["prev_hash"] = b.pop("previous_hash", "0" * 64)
                    changed = True
                if "block_index" not in b:
                    b["block_index"] = b.pop("index", 0)
                    changed = True
                for fld in ("filename", "description", "action", "file_hash"):
                    if fld not in b:
                        b[fld] = ""
                        changed = True
            if changed:
                self.save_json(self.chain_file, chain)

        if not self.cases_file.exists():
            self.save_json(self.cases_file, {})

        if not self.audit_file.exists():
            self.save_json(self.audit_file, [])

        if not self.inadmissible_file.exists():
            self.save_json(self.inadmissible_file, {})

    # ── JSON helpers ───────────────────────────────────────────────────

    def save_json(self, filepath, data):
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    def load_json(self, filepath):
        with open(filepath, "r") as f:
            return json.load(f)

    # ── UI helpers ─────────────────────────────────────────────────────

    def clear_window(self):
        for w in self.root.winfo_children():
            w.destroy()

    def make_textbox(self, parent, height, placeholder="", **kwargs):
        tb = ctk.CTkTextbox(parent, height=height, **kwargs)
        if placeholder:
            tb.insert("1.0", placeholder)
            tb.configure(text_color=self.colors["text_secondary"])
            tb._placeholder        = placeholder
            tb._placeholder_active = True

            def _clear_placeholder(e=None):
                if getattr(tb, "_placeholder_active", False):
                    tb.delete("1.0", "end")
                    tb.configure(text_color=self.colors["text"])
                    tb._placeholder_active = False

            def _restore_placeholder(e=None):
                content = tb.get("1.0", "end-1c").strip()
                if not content:
                    tb.insert("1.0", placeholder)
                    tb.configure(text_color=self.colors["text_secondary"])
                    tb._placeholder_active = True

            tb.bind("<FocusIn>",  _clear_placeholder)
            tb.bind("<Button-1>", _clear_placeholder)
            tb.bind("<FocusOut>", _restore_placeholder)
        else:
            tb._placeholder_active = False
        return tb

    # ── Audit logging ──────────────────────────────────────────────────

    def log_audit(self, action: str, case_id: str = None, details: str = None):
        try:
            log = self.load_json(self.audit_file)
            import datetime
            log.append({
                "timestamp":  datetime.datetime.utcnow().isoformat(),
                "officer_id": self.current_officer or "SYSTEM",
                "role":       self.current_role    or "system",
                "action":     action,
                "case_id":    case_id  or "N/A",
                "details":    details  or "",
            })
            self.save_json(self.audit_file, log)
        except Exception as e:
            print(f"Audit logging error: {e}")

    # ── Blockchain proxy ───────────────────────────────────────────────

    def add_block(self, case_id, action, file_hash="", filename="", description=""):
        from blockchain import add_block
        return add_block(self, case_id, action, file_hash, filename, description)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = TraceLockApp()
    app.run()
