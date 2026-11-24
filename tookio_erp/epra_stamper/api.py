"""Frappe API endpoints for the private EPRA Document Auto-Stamper web tool."""

import base64
import re

import frappe
from frappe.utils import now_datetime

from .config import DATE_FORMAT
from .stamper import stamp_pdf_bytes

MAX_SINGLE_PDF_BYTES = 45 * 1024 * 1024  # Safely below nginx 50 MB limit


def _validate_date_str(date_str: str | None) -> str:
    if not date_str or date_str.strip().lower() in ("", "today"):
        return now_datetime().strftime(DATE_FORMAT)

    cleaned = date_str.strip()
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", cleaned):
        raise ValueError("Date must be in DD/MM/YYYY format.")
    return cleaned


@frappe.whitelist(allow_guest=True)
def stamp_pdf():
    """Accept a single uploaded PDF, stamp & sign it with PyMuPDF, and return base64 PDF + metadata."""
    # Public demo accounts must not use the private signing tool. Keep other
    # sites' access policy unchanged until their individual workflows are reviewed.
    if frappe.local.site == "demo.tookio.co.ke":
        frappe.only_for("System Manager")

    uploaded = frappe.request.files.get("file") if frappe.request else None
    if not uploaded:
        return {"status": "error", "error": "No PDF file uploaded."}

    filename = uploaded.filename or "document.pdf"
    pdf_bytes = uploaded.read(MAX_SINGLE_PDF_BYTES + 1)

    if not pdf_bytes:
        return {"status": "error", "error": f"'{filename}' is empty."}

    if len(pdf_bytes) > MAX_SINGLE_PDF_BYTES:
        return {
            "status": "error",
            "error": f"'{filename}' exceeds the 45 MB single-file upload limit.",
        }

    if not filename.lower().endswith(".pdf") and not pdf_bytes.startswith(b"%PDF-"):
        return {"status": "error", "error": f"'{filename}' is not a valid PDF file."}

    try:
        date_str = _validate_date_str(frappe.form_dict.get("date_str"))
        stamped_bytes, meta = stamp_pdf_bytes(pdf_bytes, date_str=date_str, filename=filename)
    except Exception as exc:
        return {"status": "error", "error": str(exc)}

    return {
        "status": "ok",
        **meta,
        "pdf_base64": base64.b64encode(stamped_bytes).decode("ascii"),
    }
