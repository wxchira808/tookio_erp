"""SEO HTTP hooks for tookio.co.ke canonical host enforcement and duplicate host protection."""

import frappe
from werkzeug.routing import RequestRedirect


def redirect_www_to_apex():
	"""301 redirect www.tookio.co.ke to https://tookio.co.ke to consolidate SEO authority."""
	request = getattr(frappe.local, "request", None)
	if not request or request.method not in ("GET", "HEAD"):
		return

	host = (request.host or "").split(":")[0].lower()
	if host == "www.tookio.co.ke":
		qs = f"?{request.query_string.decode('utf-8', errors='ignore')}" if request.query_string else ""
		target = f"https://tookio.co.ke{request.path}{qs}"
		exc = RequestRedirect(target)
		exc.code = 301
		raise exc


def add_host_seo_headers(response=None, request=None):
	"""Prevent duplicate indexing on erp.tookio.co.ke mirror hostname."""
	if not response or not request:
		return

	host = (getattr(request, "host", "") or "").split(":")[0].lower()
	if host == "erp.tookio.co.ke":
		response.headers["X-Robots-Tag"] = "noindex, nofollow"
