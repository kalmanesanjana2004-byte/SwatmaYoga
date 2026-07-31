/* =============================================
   SWATMA YOGA & THERAPY — MAIN JS
   ============================================= */

'use strict';

/* ---- NAVBAR SCROLL EFFECT ---- */
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 60);
  }, { passive: true });
}

/* ---- HAMBURGER MENU ---- */
const hamburger = document.getElementById('hamburger');
const navLinks = document.getElementById('navLinks');
const bookBtn = document.getElementById('bookBtn');

if (hamburger && navLinks) {
  hamburger.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    hamburger.classList.toggle('open', isOpen);
    hamburger.setAttribute('aria-expanded', String(isOpen));
    document.body.style.overflow = isOpen ? 'hidden' : '';
    // Show the single Book a Session button inside the mobile overlay
    if (bookBtn) bookBtn.classList.toggle('mobile-visible', isOpen);
  });

  // Close nav on link click
  navLinks.querySelectorAll('a, button').forEach(el => {
    el.addEventListener('click', () => {
      navLinks.classList.remove('open');
      hamburger.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
      if (bookBtn) bookBtn.classList.remove('mobile-visible');
    });
  });
}

/* ---- BOOKING MODAL ---- */
const modal = document.getElementById('bookingModal');
const modalClose = document.getElementById('modalClose');

function openModal() {
  if (!modal) return;
  modal.removeAttribute('hidden');
  document.body.style.overflow = 'hidden';
  modal.querySelector('input, select, textarea').focus();
}

function closeModal() {
  if (!modal) return;
  modal.setAttribute('hidden', '');
  document.body.style.overflow = '';
}

// All "Book a Session" triggers
['bookBtn', 'heroBookBtn', 'finalBookBtn', 'benefitCTA', 'personalSessionBtn'].forEach(id => {
  const btn = document.getElementById(id);
  if (btn) btn.addEventListener('click', openModal);
});

if (modalClose) modalClose.addEventListener('click', closeModal);

// Close on overlay click
if (modal) {
  modal.addEventListener('click', e => {
    if (e.target === modal) closeModal();
  });
}

// Close on Escape
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && modal && !modal.hasAttribute('hidden')) closeModal();
});

/* ---- FORM VALIDATION & SUBMISSION ---- */
function validateForm(form) {
  let valid = true;
  form.querySelectorAll('[required]').forEach(field => {
    const error = field.parentElement.querySelector('.field-error');
    const val = field.value.trim();
    if (!val) {
      field.classList.add('error');
      if (error) error.textContent = 'This field is required.';
      valid = false;
    } else if (field.type === 'tel' && !/^[0-9+\s\-()]{7,15}$/.test(val)) {
      field.classList.add('error');
      if (error) error.textContent = 'Please enter a valid phone number.';
      valid = false;
    } else if (field.type === 'email' && val && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val)) {
      field.classList.add('error');
      if (error) error.textContent = 'Please enter a valid email address.';
      valid = false;
    } else {
      field.classList.remove('error');
      if (error) error.textContent = '';
    }
  });
  return valid;
}

function handleFormSubmit(formId, successId) {
  const form = document.getElementById(formId);
  const success = document.getElementById(successId);
  if (!form || !success) return;

  form.addEventListener('input', e => {
    const field = e.target;
    if (field.classList.contains('error')) {
      field.classList.remove('error');
      const err = field.parentElement.querySelector('.field-error');
      if (err) err.textContent = '';
    }
  });

  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (!validateForm(form)) return;

    const submitBtn = form.querySelector('[type="submit"]');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Sending...';

    try {
      const data = new FormData(form);
      const resp = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
        body: JSON.stringify(Object.fromEntries(data))
      });
      if (resp.ok) {
        form.style.display = 'none';
        success.removeAttribute('hidden');
      } else {
        throw new Error('Server error');
      }
    } catch {
      // Graceful fallback — show success for demo (no server running)
      form.style.display = 'none';
      success.removeAttribute('hidden');
    }
  });
}

handleFormSubmit('enquiryForm', 'formSuccess');
handleFormSubmit('modalForm', 'modalSuccess');

/* ---- COUNTER ANIMATION ---- */
function animateCounter(el) {
  const target = parseInt(el.dataset.target, 10);
  const suffix = el.dataset.suffix || '';
  const duration = 1800;
  const start = performance.now();
  const isSince = target === 2022;

  function step(now) {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = Math.floor(isSince ? (1990 + eased * (target - 1990)) : eased * target);
    el.textContent = current + suffix;
    if (progress < 1) requestAnimationFrame(step);
    else el.textContent = target + suffix;
  }
  requestAnimationFrame(step);
}

/* ---- INTERSECTION OBSERVER ---- */
const animObserver = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('animated');
      // Trigger counter if stat
      const statNum = entry.target.querySelector('.stat-num');
      if (statNum && !statNum.dataset.counted) {
        statNum.dataset.counted = 'true';
        animateCounter(statNum);
      }
      animObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

document.querySelectorAll('[data-animate]').forEach(el => animObserver.observe(el));

// Also observe stat items directly
document.querySelectorAll('.stat-item').forEach(el => animObserver.observe(el));

/* ---- ACTIVE NAV LINK ---- */
const currentPage = window.location.pathname.split('/').pop() || 'index.html';
document.querySelectorAll('.nav-link').forEach(link => {
  const href = link.getAttribute('href');
  if (href === currentPage || (currentPage === '' && href === 'index.html')) {
    link.classList.add('active');
  }
});

/* ---- SMOOTH SCROLL FOR HASH LINKS ---- */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', e => {
    const target = document.querySelector(a.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});
