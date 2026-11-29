from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from home.models import Cart, CartItem, Category, Order, Product


class PeakStoreTests(TestCase):
    """End-to-end tests covering routes, filtering, AJAX cart, checkout, and auth merge."""

    def setUp(self):
        # Create a sample category and product for storefront & cart assertions
        self.category = Category.objects.create(name='Timepieces', slug='timepieces')
        self.product = Product.objects.create(
            name='Chronos Titanium Watch',
            slug='chronos-titanium-watch',
            category=self.category,
            subtitle='Grade-5 Titanium',
            description='Precision obsidian watch.',
            price=Decimal('2500.00'),
            stock=10,
            is_featured=True,
            static_image='images/watch.jpg',
        )

    def test_public_pages_render(self):
        # Verify every core public route returns HTTP 200
        for route in ['index', 'shop', 'about', 'services', 'contact', 'cart', 'login', 'signup']:
            res = self.client.get(reverse(route))
            self.assertEqual(res.status_code, 200, f'Route {route} failed')

    def test_product_detail_and_search_filter(self):
        # Product detail page loads by slug
        res = self.client.get(reverse('product_detail', args=[self.product.slug]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Chronos Titanium Watch')

        # Search + category filter locates matching product
        search_res = self.client.get(reverse('shop'), {'q': 'Chronos', 'category': 'timepieces'})
        self.assertEqual(search_res.status_code, 200)
        self.assertContains(search_res, 'Chronos Titanium Watch')

    def test_guest_cart_ajax_and_checkout_flow(self):
        # 1. Add item asynchronously via AJAX endpoint
        res = self.client.post(
            reverse('add_to_cart', args=[self.product.id]),
            {'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data['ok'])
        self.assertEqual(data['cart_count'], 2)

        # 2. Apply promotional code PEAK10 (10% discount)
        promo_res = self.client.post(reverse('cart'), {'promo_code': 'PEAK10'}, follow=True)
        self.assertEqual(promo_res.status_code, 200)
        self.assertContains(promo_res, 'PEAK10')

        # 3. Submit checkout form and verify order total, cart clear, and stock deduction
        checkout_res = self.client.post(
            reverse('checkout'),
            {
                'full_name': 'Aarav Mehta',
                'email': 'aarav@example.com',
                'phone': '+91 9876543210',
                'address': '42 Obsidian Avenue',
                'city': 'New Delhi',
                'postal_code': '110001',
                'country': 'India',
                'payment_method': 'upi',
            },
            follow=True,
        )
        self.assertEqual(checkout_res.status_code, 200)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        # 2 * 2500 = 5000, 10% off = 4500, free shipping >= 1999
        self.assertEqual(order.total_amount, Decimal('4500.00'))
        self.assertEqual(CartItem.objects.count(), 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)

    def test_guest_cart_merges_on_login(self):
        # Guest adds an item, then logs in -> item should transfer to user's Cart
        self.client.post(reverse('add_to_cart', args=[self.product.id]), {'quantity': 1})
        user = User.objects.create_user(username='peakuser', email='peak@example.com', password='StrongPassword123!')
        login_res = self.client.post(
            reverse('login'),
            {'username': 'peakuser', 'password': 'StrongPassword123!'},
            follow=True,
        )
        self.assertEqual(login_res.status_code, 200)
        user_cart = Cart.objects.get(user=user)
        self.assertEqual(user_cart.total_items, 1)
