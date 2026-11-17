"""Controller for the private /epra_stamper web page."""

import frappe
from frappe.utils import now_datetime, nowdate

no_cache = 1


def get_context(context):
    context.no_cache = 1
    context.today_iso = nowdate()
    context.today_display = now_datetime().strftime("%d/%m/%Y")
    try:
        context.csrf_token = frappe.sessions.get_csrf_token()
    except Exception:
        context.csrf_token = ""
    return context
