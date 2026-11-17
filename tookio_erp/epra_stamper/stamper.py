"""
Core PyMuPDF PDF stamping logic for EPRA Commencement Notices and Completion Certificates.
Kept framework-agnostic so it can be unit-tested directly as well as invoked from Frappe APIs.
"""

from datetime import datetime
import os

import fitz  # PyMuPDF

from .config import (
    CURSIVE_FONT_PATH,
    DATE_COLOR,
    DATE_FORMAT,
    DEFAULT_SIGNATURE_PATH,
    DEFAULT_STAMP_PATH,
    TEMPLATES,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def resolve_path(path: str) -> str:
    if os.path.isabs(path):
        return path
    return os.path.join(BASE_DIR, path)


def detect_template(page_text: str) -> str | None:
    """Detect whether page text matches a known EPRA template, normalizing ligatures."""
    normalized = (
        (page_text or "")
        .replace("\ufb01", "fi")
        .replace("\ufb02", "fl")
        .lower()
    )
    for name, cfg in TEMPLATES.items():
        if cfg["match_text"].lower() in normalized:
            return name
    return None


def _require_asset(path: str, label: str) -> str:
    resolved = resolve_path(path)
    if not os.path.isfile(resolved):
        raise FileNotFoundError(f"Missing {label} asset at {resolved}")
    return resolved


def _apply_stamp(
    page: fitz.Page,
    layout_cfg: dict,
    signature_png: str,
    stamp_png: str,
    font_path: str,
    date_str: str,
) -> None:
    """Place signature PNG, stamp PNG, and handwritten-style blue ink date on a PDF page."""
    sig = layout_cfg["signature"]
    sig_rect = fitz.Rect(sig["x"], sig["y"], sig["x"] + sig["width"], sig["y"] + sig["height"])
    page.insert_image(sig_rect, filename=signature_png, keep_proportion=True, overlay=True)

    stp = layout_cfg["stamp"]
    stamp_rect = fitz.Rect(stp["x"], stp["y"], stp["x"] + stp["width"], stp["y"] + stp["height"])
    page.insert_image(stamp_rect, filename=stamp_png, keep_proportion=True, overlay=True)

    off = layout_cfg["date_offset"]
    date_x = stp["x"] + off["dx"]
    date_y = stp["y"] + off["dy"]

    page.insert_text(
        (date_x, date_y),
        date_str,
        fontsize=layout_cfg["date_fontsize"],
        fontname="cursive-date",
        fontfile=font_path,
        color=DATE_COLOR,
        render_mode=0,
    )


def build_signed_filename(original_filename: str) -> str:
    safe_name = os.path.basename(original_filename or "document.pdf")
    stem, _ext = os.path.splitext(safe_name)
    if not stem:
        stem = "document"
    return f"{stem}_signed.pdf"


def stamp_pdf_bytes(
    pdf_bytes: bytes,
    date_str: str | None = None,
    filename: str = "document.pdf",
    page_number: int = 0,
    signature_png: str | None = None,
    stamp_png: str | None = None,
    font_path: str | None = None,
) -> tuple[bytes, dict]:
    """Stamp an EPRA PDF in memory and return (stamped_bytes, metadata)."""
    if not pdf_bytes:
        raise ValueError("Uploaded PDF file is empty.")

    if not date_str or date_str.strip().lower() in ("", "today"):
        effective_date = datetime.now().strftime(DATE_FORMAT)
    else:
        effective_date = date_str.strip()

    sig_path = _require_asset(signature_png or DEFAULT_SIGNATURE_PATH, "signature")
    stp_path = _require_asset(stamp_png or DEFAULT_STAMP_PATH, "stamp")
    cursive_font = _require_asset(font_path or CURSIVE_FONT_PATH, "cursive font")

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        if len(doc) == 0:
            raise ValueError(f"PDF '{filename}' contains no pages.")
        if page_number >= len(doc):
            raise ValueError(f"Page {page_number + 1} does not exist in '{filename}'.")

        page = doc[page_number]
        text = page.get_text()
        template_name = detect_template(text)
        if template_name is None:
            checked = [c["match_text"] for c in TEMPLATES.values()]
            raise ValueError(
                f"Could not detect a known template in '{os.path.basename(filename)}'. "
                f"Checked for: {checked}"
            )

        cfg = TEMPLATES[template_name]
        _apply_stamp(page, cfg, sig_path, stp_path, cursive_font, effective_date)
        pages_stamped = 1

        if "page_2" in cfg and len(doc) > 1:
            _apply_stamp(doc[1], cfg["page_2"], sig_path, stp_path, cursive_font, effective_date)
            pages_stamped = 2

        stamped_bytes = doc.tobytes(garbage=4, deflate=True)
    finally:
        doc.close()

    metadata = {
        "template": template_name,
        "template_label": cfg["label"],
        "pages_stamped": pages_stamped,
        "output_filename": build_signed_filename(filename),
        "original_size": len(pdf_bytes),
        "stamped_size": len(stamped_bytes),
        "date_used": effective_date,
    }
    return stamped_bytes, metadata
