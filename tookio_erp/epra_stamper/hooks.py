"""Request hooks to ensure EPRA Stamper routes are never indexed or cached by search engines."""


def add_noindex_header(response=None, request=None):
    if not response or not request:
        return

    path = (getattr(request, "path", "") or "").lower()
    if path.startswith("/epra_stamper") or "tookio_erp.epra_stamper" in path:
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive, nosnippet, noimageindex"
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
