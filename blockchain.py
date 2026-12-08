"""
blockchain.py — TraceLock Module 3
SHA-256 hashing, chain verification, block integrity checks.
"""

import hashlib
import json
from datetime import datetime


# ── Block hashing ────────────────────────────────────────────────────

def calculate_hash(block: dict) -> str:
    """SHA-256 of a block dict, excluding its own current_hash field."""
    bc = {k: v for k, v in block.items() if k != "current_hash"}
    return hashlib.sha256(json.dumps(bc, sort_keys=True).encode()).hexdigest()


# ── Genesis block ────────────────────────────────────────────────────

def create_genesis_block() -> dict:
    g = {
        "block_index": 0,
        "timestamp":   datetime.utcnow().isoformat(),
        "case_id":     "GENESIS",
        "officer_id":  "SYSTEM",
        "action":      "CHAIN_INITIALIZED",
        "filename":    "",
        "description": "",
        "file_hash":   "0" * 64,
        "prev_hash":   "0" * 64,
        "current_hash": "",
    }
    g["current_hash"] = calculate_hash(g)
    return g


# ── Add a block ──────────────────────────────────────────────────────

def add_block(app, case_id: str, action: str,
              file_hash: str = "", filename: str = "",
              description: str = "") -> int:
    chain      = app.load_json(app.chain_file)
    last_block = chain[-1]

    new_block = {
        "block_index":  len(chain),
        "timestamp":    datetime.utcnow().isoformat(),
        "case_id":      case_id,
        "officer_id":   app.current_officer,
        "action":       action,
        "filename":     filename,
        "description":  description,
        "file_hash":    file_hash,
        "prev_hash":    last_block["current_hash"],
        "current_hash": "",
    }
    new_block["current_hash"] = calculate_hash(new_block)
    chain.append(new_block)
    app.save_json(app.chain_file, chain)
    return new_block["block_index"]


# ── Full chain verification ──────────────────────────────────────────

def verify_chain(app, case_id: str = None) -> tuple:
    """
    Returns (is_valid, bad_block_index, reason).
    Walks blocks belonging to case_id (or all blocks if None).
    """
    chain = app.load_json(app.chain_file)
    prev  = None

    for i, block in enumerate(chain):
        if case_id and block.get("case_id") != case_id:
            prev = block
            continue

        # Hash integrity
        if block.get("current_hash", "") != calculate_hash(block):
            return False, i, "Hash mismatch"

        # Chain linkage — compare against immediate predecessor in full chain
        if i > 0 and prev is not None:
            if block.get("prev_hash") != prev["current_hash"]:
                return False, i, "Chain break"

        # File integrity
        if block.get("filename") and block.get("file_hash"):
            ep = app.evidence_dir / block["filename"]
            if ep.exists():
                try:
                    actual = hashlib.sha256(ep.read_bytes()).hexdigest()
                    if actual != block["file_hash"]:
                        return False, i, "File tampered"
                except Exception:
                    pass

        prev = block

    return True, -1, "Valid"


# ── Per-block integrity ──────────────────────────────────────────────

def verify_block_integrity(app, block: dict, index: int, case_blocks: list) -> bool:
    """Check a single block: hash, linkage, file."""
    if block.get("current_hash", "") != calculate_hash(block):
        return False

    if index > 0:
        if block.get("prev_hash") != case_blocks[index - 1]["current_hash"]:
            return False

    if block.get("filename") and block.get("file_hash"):
        ep = app.evidence_dir / block["filename"]
        if ep.exists():
            try:
                if hashlib.sha256(ep.read_bytes()).hexdigest() != block["file_hash"]:
                    return False
            except Exception:
                pass

    return True
