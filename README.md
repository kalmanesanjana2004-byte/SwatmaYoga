# Swatma Yoga & Therapy – Website

A professional, fully responsive multi-page website for **Swatma Yoga & Therapy**, Vasanthapura, Bengaluru.

## Stack
- **Frontend:** HTML5, CSS3 (custom), Vanilla JavaScript
- **Backend:** Python 3 + Flask (form handling)

## Project Structure
```
yoga/
├── index.html          ← Homepage
├── about.html          ← About page
├── services.html       ← All services
├── yoga-therapy.html   ← Yoga Therapy dedicated page
├── prenatal.html       ← Prenatal & Postnatal Yoga
├── instructors.html    ← Instructor profiles
├── gallery.html        ← Gallery with filters & lightbox
├── css/
│   └── style.css       ← All styles
├── js/
│   ├── main.js         ← Core JS (navbar, modal, forms, animations)
│   └── gallery.js      ← Gallery filter + lightbox
├── app.py              ← Flask backend
├── requirements.txt
└── enquiries.json      ← Auto-created on first form submission
```

## Run the Website

### 1. Install dependencies
```bash
pip install flask
```

### 2. Start the Flask server
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

## Admin – View Enquiries
```
http://127.0.0.1:5000/admin/enquiries?token=swatma2026
```
Change the password by setting the `SWATMA_ADMIN_PASS` environment variable.

## Features
- Sticky navbar with scroll shrink + hamburger mobile menu
- Full-screen hero with CTA buttons
- Infinite scrolling ticker banner
- Welcome section with overlapping images + EST. 2022 badge
- Benefits, Services, Why Choose Us, Instructors sections
- Animated stat counters
- Gallery with category filters and lightbox
- Testimonials with star ratings
- Contact section with Google Maps embed
- Enquiry form with full validation
- Booking modal (triggered from any "Book a Session" button)
- Floating WhatsApp button
- Floating call button (mobile)
- SEO meta tags + Open Graph + Local Business schema
- Scroll-triggered fade-in animations
- WCAG-informed accessibility (ARIA, focus states, semantic HTML)
