## Peak Atelier

## Premium Shopping. Timeless Style.

## Peak Atelier is a full-stack e-commerce web application built with Django and Python. It features a Dark Luxury Editorial design, combining elegant visuals with a complete online shopping experience.



## Features

###Shopping Experience
- Premium product catalog.
- Product categories and filtering.
- Live product search.
- Product detail pages.
- Product ratings and reviews display.
- Featured products and special offers.

### Cart & Checkout
- Add products to cart.
- Increase or decrease product quantities.
- Guest and authenticated user carts.
- Automatic cart merging after login.
- Promo code support.
- Automatic shipping calculations.
- Secure order creation.
- Order confirmation and order history.

### Authentication
- User registration.
- User login and logout.
- Guest shopping support.
- Persistent user shopping carts.

### UI & Design
- Dark Luxury Editorial theme.
- Obsidian and charcoal backgrounds.
- Champagne gold and emerald accents.
- Glassmorphism effects.
- Responsive layouts.
- Smooth scroll animations.
- Interactive shopping notifications.

###  Admin & Backend
- Django ORM and database integration.
- Product and category management.
- Django administration panel.
- Inventory and stock management.
- Order management.
- Contact message management.

---

##  Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| SQLite | Database |
| HTML5 | Structure |
| CSS3 | Styling |
| JavaScript | Frontend interactions |
| Bootstrap 5 | Responsive UI |
| Git & GitHub | Version control |

---

## Project Structure

```
Hello/
│
├── Hello/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── home/
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── seed_peak.py
│   ├── templates/
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   └── tests.py
│
├── static/
├── templates/
├── manage.py
├── db.sqlite3
└── README.md
```

*Note: The structure above is a guide; actual folders may differ slightly.*

---

## Getting Started

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project

```bash
cd Hello
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

### 5. Install Dependencies

```bash
pip install django
```

If a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Add Sample Products

```bash
python manage.py seed_peak
```

### 8. Start Development Server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

---

##  Promotional Offers

The application includes promotional codes:

| Promo Code | Discount |
|---|---|
| PEAK10 | 10% OFF |
| LUXURY15 | 15% OFF |

Free shipping is available on eligible orders above ₹1,999.

---

## Testing

Run the Django system check:

```bash
python manage.py check
```

Run application tests:

```bash
python manage.py test home
```

---

##  Future Improvements

- Payment gateway integration.
- Wishlist functionality.
- Product reviews and feedback.
- Email order notifications.
- Advanced inventory management.
- AI-powered product recommendations.
- Analytics dashboard.
- Deployment to a production server.

---

##  Developer

**Lokendra Dhami**

BCA Student | Python & Django Developer | AI/ML Enthusiast

Interested in backend development, full-stack engineering, and artificial intelligence.

---

## License

This project is currently developed for learning and portfolio purposes.

---

 **If you like this project, consider giving it a star on GitHub!**

*Peak Atelier — Elevate Your Everyday.*
