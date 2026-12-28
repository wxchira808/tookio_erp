"""Public lead capture endpoint for tookio.co.ke proposal requests."""

import hashlib

import frappe
from frappe.utils import escape_html, validate_email_address

RATE_LIMIT_MAX = 5
RATE_LIMIT_TTL_SECONDS = 900  # 15 minutes


def _check_rate_limit():
	ip = (getattr(frappe.local, "request_ip", None) or "unknown").encode("utf-8")
	key = "tookio_lead_rl:" + hashlib.sha256(ip).hexdigest()[:24]
	cache = frappe.cache
	current = int(cache.get_value(key) or 0)
	if current >= RATE_LIMIT_MAX:
		frappe.throw(
			"Too many requests received. Please wait a few minutes or email info@tookio.co.ke directly.",
			frappe.ValidationError,
		)
	cache.set_value(key, current + 1, expires_in_sec=RATE_LIMIT_TTL_SECONDS)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def submit_inquiry(
	full_name="",
	company_name="",
	email="",
	phone="",
	package_interest="",
	modules_needed="",
	message="",
	page_source="",
	website_url="",
):
	"""Create an ERPNext Lead and send an email notification to info@tookio.co.ke."""
	# Silent honeypot trap for automated spam bots
	if (website_url or "").strip():
		return {
			"ok": True,
			"message": "Thank you. Your inquiry has been received.",
		}

	_check_rate_limit()

	full_name = (full_name or "").strip()[:140]
	company_name = (company_name or "").strip()[:140]
	email = (email or "").strip()[:140]
	phone = (phone or "").strip()[:40]
	package_interest = (package_interest or "").strip()[:140]
	modules_needed = (modules_needed or "").strip()[:500]
	message = (message or "").strip()[:3000]
	page_source = (page_source or "/contact").strip()[:255]

	if not full_name:
		frappe.throw("Please enter your full name.", frappe.ValidationError)
	if not company_name:
		frappe.throw("Please enter your company or organization name.", frappe.ValidationError)
	if not email:
		frappe.throw("Please enter your work email address.", frappe.ValidationError)
	validate_email_address(email, throw=True)
	if not phone or len(phone) < 7:
		frappe.throw("Please enter a valid phone number.", frappe.ValidationError)

	lead_payload = {
		"doctype": "Lead",
		"first_name": full_name,
		"lead_name": full_name,
		"company_name": company_name,
		"email_id": email,
		"mobile_no": phone,
		"phone": phone,
		"status": "Lead",
	}
	if frappe.db.exists("Lead Source", "Website"):
		lead_payload["source"] = "Website"

	doc = frappe.get_doc(lead_payload)
	doc.insert(ignore_permissions=True)

	safe_package = escape_html(package_interest or "Not specified")
	safe_modules = escape_html(modules_needed or "Not specified")
	safe_source = escape_html(page_source)
	safe_message = escape_html(message or "No additional notes provided.").replace("\n", "<br>")

	comment_html = (
		f"<strong>Website Proposal Request</strong><br>"
		f"<strong>Package:</strong> {safe_package}<br>"
		f"<strong>Modules of Interest:</strong> {safe_modules}<br>"
		f"<strong>Page Source:</strong> {safe_source}<br>"
		f"<strong>Project Scope:</strong><br>{safe_message}"
	)
	doc.add_comment("Comment", text=comment_html)
	frappe.db.commit()

	subject = f"New ERPNext Inquiry: {company_name} ({package_interest or 'General'})"
	email_html = (
		f"<h2 style='margin:0 0 12px;font-family:sans-serif;'>New Proposal Request — tookio.co.ke</h2>"
		f"<table style='border-collapse:collapse;font-family:sans-serif;font-size:14px;'>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Lead ID</td><td style='padding:6px 0;'>{escape_html(doc.name)}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Name</td><td style='padding:6px 0;'>{escape_html(full_name)}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Company</td><td style='padding:6px 0;'>{escape_html(company_name)}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Email</td><td style='padding:6px 0;'><a href='mailto:{escape_html(email)}'>{escape_html(email)}</a></td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Phone</td><td style='padding:6px 0;'>{escape_html(phone)}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Package</td><td style='padding:6px 0;'>{safe_package}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Modules</td><td style='padding:6px 0;'>{safe_modules}</td></tr>"
		f"<tr><td style='padding:6px 12px 6px 0;font-weight:600;'>Source</td><td style='padding:6px 0;'>{safe_source}</td></tr>"
		f"</table>"
		f"<p style='font-family:sans-serif;font-size:14px;margin-top:16px;'><strong>Project Scope:</strong><br>{safe_message}</p>"
	)

	try:
		frappe.sendmail(
			recipients=["info@tookio.co.ke"],
			reply_to=email,
			subject=subject,
			message=email_html,
			now=True,
		)
	except Exception:
		frappe.log_error("Tookio Lead Notification Error", frappe.get_traceback())

	return {
		"ok": True,
		"lead_id": doc.name,
		"message": "Thank you. Your inquiry has been logged and an ERPNext engineer will respond within 4 business hours.",
	}
