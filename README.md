# PEAK Atelier

> Premium shopping. Timeless style. A full-stack Django e-commerce storefront with a dark luxury editorial design.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-07405E?logo=sqlite&logoColor=white)

## Features

**Storefront**
- Curated product catalog with categories, filtering, live search, and featured offerings
- Product detail pages with ratings, stock, and compare-at pricing

**Cart & Checkout**
- Guest and authenticated carts that merge automatically after login
- Quantity updates, promo codes (`PEAK10`, `LUXURY15`), shipping calculation
- Checkout form, order confirmation, and order history

**Account & Admin**
- Sign up / login / logout with duplicate-email validation
- Django admin for products, categories, inventory, orders, and contact messages

**Design**
- Obsidian & charcoal palette with champagne-gold accents, glassmorphism, scroll-reveal animations, and toast notifications

## Getting Started

```bash
git clone https://github.com/lokendradhami967-a11y/PEAK.git
cd PEAK/Hello
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1   |   macOS/Linux: source venv/bin/activate
pip install django pillow
python manage.py migrate
python manage.py seed_peak
python manage.py runserver
```

Open **http://127.0.0.1:8000/**.

Run tests: `python manage.py test home`

## Tech Stack

Python · Django · SQLite · HTML5 / CSS3 · Bootstrap 5 · JavaScript

---

*Peak Atelier — Elevate Your Everyday.*
