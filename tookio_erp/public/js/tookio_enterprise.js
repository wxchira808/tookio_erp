/**
 * TOOKIO SOLUTIONS — Enterprise Website Interactive Engine
 * Handles Mega Menus, Mobile Drawer, Tabs, Accordions, Sticky Navigation
 */

document.addEventListener('DOMContentLoaded', () => {
  initStickyHeader();
  initMobileDrawer();
  initTabs();
  initAccordions();
  initMegaMenus();
  initLeadForm();
  initAnalyticsTracking();
});

// Sticky Header with Dynamic Shadow
function initStickyHeader() {
  const headerWrapper = document.querySelector('.tookio-header-wrapper');
  if (!headerWrapper) return;

  const handleScroll = () => {
    if (window.scrollY > 20) {
      headerWrapper.style.boxShadow = '0 10px 30px -10px rgba(10, 22, 40, 0.15)';
    } else {
      headerWrapper.style.boxShadow = 'var(--t-shadow-sm)';
    }
  };

  window.addEventListener('scroll', handleScroll, { passive: true });
}

// Mobile Slide-Out Drawer
function initMobileDrawer() {
  const toggleBtn = document.querySelector('.mobile-nav-toggle');
  const drawer = document.querySelector('.mobile-nav-drawer');
  const overlay = document.querySelector('.mobile-drawer-overlay');
  const closeBtn = document.querySelector('.mobile-drawer-close');

  if (!toggleBtn || !drawer) return;

  const openDrawer = () => {
    drawer.classList.add('open');
    if (overlay) overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  const closeDrawer = () => {
    drawer.classList.remove('open');
    if (overlay) overlay.classList.remove('open');
    document.body.style.overflow = '';
  };

  toggleBtn.addEventListener('click', openDrawer);
  if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
  if (overlay) overlay.addEventListener('click', closeDrawer);

  drawer.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', closeDrawer);
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && drawer.classList.contains('open')) {
      closeDrawer();
    }
  });
}

// Interactive Tab Switcher
function initTabs() {
  // Support .tookio-tab-btn
  const tookioTabButtons = document.querySelectorAll('.tookio-tab-btn');
  if (tookioTabButtons.length) {
    tookioTabButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const targetId = btn.getAttribute('data-tab');
        const section = btn.closest('section') || document;
        
        section.querySelectorAll('.tookio-tab-btn').forEach(b => b.classList.remove('active'));
        section.querySelectorAll('.tookio-tab-pane').forEach(p => p.classList.remove('active'));
        
        btn.classList.add('active');
        const targetPane = document.getElementById(targetId);
        if (targetPane) targetPane.classList.add('active');
      });
    });
  }

  // Also support data-tab-container
  const tabContainers = document.querySelectorAll('[data-tab-container]');
  tabContainers.forEach(container => {
    const tabButtons = container.querySelectorAll('.tab-btn');
    const tabPanes = container.querySelectorAll('.tab-pane');

    tabButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const targetId = btn.getAttribute('data-tab-target');

        tabButtons.forEach(b => b.classList.remove('active'));
        tabPanes.forEach(p => p.classList.remove('active'));

        btn.classList.add('active');
        const activePane = container.querySelector(`#${targetId}`);
        if (activePane) {
          activePane.classList.add('active');
        }
      });
    });
  });
}

// Accordion Toggles
function initAccordions() {
  const accordionHeaders = document.querySelectorAll('.accordion-header');

  accordionHeaders.forEach(header => {
    header.addEventListener('click', () => {
      const item = header.closest('.accordion-item');
      if (!item) return;

      const isOpen = item.classList.contains('open');

      const parentGroup = item.closest('.accordion-group');
      if (parentGroup && !parentGroup.hasAttribute('data-allow-multiple')) {
        parentGroup.querySelectorAll('.accordion-item').forEach(other => {
          if (other !== item) other.classList.remove('open');
        });
      }

      if (isOpen) {
        item.classList.remove('open');
      } else {
        item.classList.add('open');
      }
    });
  });
}

// Mega Menu Hover & Touch Support
function initMegaMenus() {
  const navItemsWithDropdown = document.querySelectorAll('.nav-item.has-dropdown');

  navItemsWithDropdown.forEach(item => {
    let timeout;

    item.addEventListener('mouseenter', () => {
      clearTimeout(timeout);
      navItemsWithDropdown.forEach(other => {
        if (other !== item) other.classList.remove('active');
      });
      item.classList.add('active');
    });

    item.addEventListener('mouseleave', () => {
      timeout = setTimeout(() => {
        item.classList.remove('active');
      }, 150);
    });
  });

  // Automatically close any open mega menus when user scrolls the page
  window.addEventListener('scroll', () => {
    navItemsWithDropdown.forEach(item => {
      item.classList.remove('active');
    });
  }, { passive: true });

  // Close when clicking outside
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.tookio-header-wrapper')) {
      navItemsWithDropdown.forEach(item => {
        item.classList.remove('active');
      });
    }
  });
}

// Corporate Proposal Request Form (with accessible validation + Frappe Lead API)
function initLeadForm() {
  const form = document.getElementById('tookioLeadForm');
  if (!form) return;

  const packageSelect = document.getElementById('lead_package');
  if (packageSelect) {
    const params = new URLSearchParams(window.location.search);
    const pkg = (params.get('package') || '').toLowerCase();
    const map = {
      starter: 'Starter Package (KSh 80,000 – 200,000)',
      growth: 'Growth Package (Starts from KSh 210,000)',
      enterprise: 'Enterprise / Multi-Plant (Custom Quote)',
    };
    if (map[pkg]) {
      packageSelect.value = map[pkg];
    }
  }

  const fields = [
    { id: 'lead_full_name', errId: 'err_full_name', msg: 'Please enter your full name.' },
    { id: 'lead_company', errId: 'err_company', msg: 'Please enter your company or organization name.' },
    { id: 'lead_email', errId: 'err_email', msg: 'Please enter a valid work email address.' },
    { id: 'lead_phone', errId: 'err_phone', msg: 'Please enter a valid phone number.' },
  ];

  const validateField = (f) => {
    const input = document.getElementById(f.id);
    const err = document.getElementById(f.errId);
    if (!input || !err) return true;
    const val = (input.value || '').trim();
    let valid = val.length > 0;
    if (valid && f.id === 'lead_email') {
      valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val);
    }
    if (valid && f.id === 'lead_phone') {
      valid = val.replace(/\D/g, '').length >= 7;
    }
    if (!valid) {
      input.setAttribute('aria-invalid', 'true');
      err.textContent = f.msg;
    } else {
      input.removeAttribute('aria-invalid');
      err.textContent = '';
    }
    return valid;
  };

  fields.forEach((f) => {
    const input = document.getElementById(f.id);
    if (!input) return;
    let touched = false;
    input.addEventListener('blur', () => {
      if ((input.value || '').trim().length > 0 || touched) {
        touched = true;
        validateField(f);
      }
    });
    input.addEventListener('input', () => {
      if (input.getAttribute('aria-invalid') === 'true') {
        validateField(f);
      }
    });
  });

  const statusBox = document.getElementById('leadFormStatus');
  const submitBtn = document.getElementById('leadSubmitBtn');

  const showStatus = (text, type) => {
    if (!statusBox) return;
    statusBox.textContent = text;
    statusBox.className = `form-status ${type === 'success' ? 'is-success' : 'is-error'}`;
    statusBox.hidden = false;
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (statusBox) statusBox.hidden = true;

    let firstInvalid = null;
    for (const f of fields) {
      if (!validateField(f) && !firstInvalid) {
        firstInvalid = document.getElementById(f.id);
      }
    }
    if (firstInvalid) {
      firstInvalid.focus();
      showStatus('Please complete the highlighted required fields.', 'error');
      return;
    }

    const checkedModules = Array.from(form.querySelectorAll('input[name="modules"]:checked'))
      .map((el) => el.value)
      .join(', ');

    const csrfInput = document.getElementById('lead_csrf_token');
    const csrfToken = (csrfInput && csrfInput.value) || (window.frappe && window.frappe.csrf_token) || '';

    const payload = {
      full_name: (document.getElementById('lead_full_name').value || '').trim(),
      company_name: (document.getElementById('lead_company').value || '').trim(),
      email: (document.getElementById('lead_email').value || '').trim(),
      phone: (document.getElementById('lead_phone').value || '').trim(),
      package_interest: packageSelect ? packageSelect.value : '',
      modules_needed: checkedModules,
      message: (document.getElementById('lead_message').value || '').trim(),
      page_source: window.location.pathname + window.location.search,
      website_url: (document.getElementById('lead_website').value || '').trim(),
    };

    const originalLabel = submitBtn ? submitBtn.textContent : '';
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = 'Submitting Request...';
    }

    try {
      const headers = { 'Content-Type': 'application/json', Accept: 'application/json' };
      if (csrfToken) headers['X-Frappe-CSRF-Token'] = csrfToken;

      const res = await fetch('/api/method/tookio_erp.api.lead.submit_inquiry', {
        method: 'POST',
        headers,
        body: JSON.stringify(payload),
      });

      const data = await res.json().catch(() => ({}));
      if (res.ok && data.message && data.message.ok) {
        showStatus(
          data.message.message || 'Thank you. Your inquiry has been logged and our team will respond within 4 business hours.',
          'success'
        );
        form.reset();
        fields.forEach((f) => {
          const inp = document.getElementById(f.id);
          const er = document.getElementById(f.errId);
          if (inp) inp.removeAttribute('aria-invalid');
          if (er) er.textContent = '';
        });
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'generate_lead', {
            event_category: 'Lead',
            event_label: payload.package_interest || 'General',
          });
        }
      } else {
        let errText = 'We could not submit your request right now. Please email info@tookio.co.ke or call +254 732 662 420.';
        if (data._server_messages) {
          try {
            const parsed = JSON.parse(data._server_messages);
            if (parsed.length) {
              const inner = JSON.parse(parsed[0]);
              if (inner && inner.message) errText = inner.message;
            }
          } catch (_) { /* keep default message */ }
        }
        showStatus(errText, 'error');
      }
    } catch (_) {
      showStatus('Network error while submitting your request. Please try again or email info@tookio.co.ke.', 'error');
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = originalLabel || 'Request Proposal →';
      }
    }
  });
}

// Lightweight GA4 Conversion Event Tracking
function initAnalyticsTracking() {
  document.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (!link || typeof window.gtag !== 'function') return;

    const href = link.getAttribute('href') || '';
    const pkg = link.getAttribute('data-track-package');

    if (pkg) {
      window.gtag('event', 'select_package', {
        event_category: 'Pricing',
        event_label: pkg,
      });
    } else if (href.includes('demo.tookio.co.ke')) {
      window.gtag('event', 'demo_signup_click', {
        event_category: 'Conversion',
        event_label: window.location.pathname,
      });
    } else if (href.startsWith('tel:')) {
      window.gtag('event', 'phone_click', {
        event_category: 'Contact',
        event_label: href.replace('tel:', ''),
      });
    } else if (href.startsWith('mailto:')) {
      window.gtag('event', 'email_click', {
        event_category: 'Contact',
        event_label: href.replace('mailto:', ''),
      });
    }
  });
}
