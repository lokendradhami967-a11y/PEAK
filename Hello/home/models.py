from decimal import Decimal
import uuid

from django.conf import settings
from django.db import models
from django.templatetags.static import static
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    """Product category used to group items and drive storefront filters."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    tagline = models.CharField(max_length=200, blank=True, default='')
    # Lower numbers appear first in the navbar and filter bar
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Categories'

    def save(self, *args, **kwargs):
        # Auto-generate a URL-safe slug from the category name if omitted
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """Luxury lifestyle product displayed in the Peak catalog."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
    )
    subtitle = models.CharField(max_length=200, blank=True, default='')
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Optional compare-at price used to display savings badges
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    badge = models.CharField(max_length=40, blank=True, default='')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=Decimal('4.9'))
    review_count = models.PositiveIntegerField(default=42)
    stock = models.PositiveIntegerField(default=20)
    is_featured = models.BooleanField(default=False)
    # Supports both admin-uploaded media files and seeded static assets
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
    )
    static_image = models.CharField(max_length=255, blank=True, default='')
    # Key-value technical/material specifications rendered on the product detail page
    specs = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-is_featured', '-created_at', 'id']

    def save(self, *args, **kwargs):
        # Ensure every product receives a unique slug before saving
        if not self.slug:
            base_slug = slugify(self.name) or 'product'
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def display_image_url(self):
        """Prefer uploaded media image; fall back to seeded static image path."""
        if self.image:
            return self.image.url
        if self.static_image:
            return static(self.static_image)
        return ''

    @property
    def discount_percent(self):
        """Calculate whole-number percentage discount when original_price > price."""
        if self.original_price and self.original_price > self.price:
            diff = self.original_price - self.price
            return int((diff / self.original_price) * 100)
        return 0

    def __str__(self):
        return self.name


class Cart(models.Model):
    """Shopping bag linked either to a logged-in user or an anonymous session key."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    session_key = models.CharField(
        max_length=40,
        unique=True,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def subtotal(self):
        """Total value of all line items before promo codes and shipping."""
        return sum((item.subtotal for item in self.items.select_related('product')), Decimal('0.00'))

    @property
    def total_items(self):
        """Combined unit count across all products in the bag."""
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f'Cart {self.id}'


class CartItem(models.Model):
    """Individual product and quantity row inside a Cart."""

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
    )
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Prevent duplicate rows for the same product in a single cart
        constraints = [
            models.UniqueConstraint(
                fields=['cart', 'product'],
                name='unique_cart_product',
            )
        ]

    @property
    def subtotal(self):
        """Line-item cost (unit price * quantity)."""
        return self.product.price * self.quantity

    def __str__(self):
        return f'{self.product.name} - {self.quantity}'


class Order(models.Model):
    """Confirmed customer order persisted during checkout."""

    PAYMENT_CHOICES = [
        ('card', 'Credit / Debit Card'),
        ('upi', 'UPI / Instant Pay'),
        ('cod', 'Cash on Delivery'),
    ]
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('processing', 'Crafting & Packing'),
        ('shipped', 'Dispatched'),
        ('delivered', 'Delivered'),
    ]

    order_number = models.CharField(max_length=24, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    session_key = models.CharField(max_length=40, blank=True, default='')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=80, default='India')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='card')
    promo_code = models.CharField(max_length=32, blank=True, default='')
    subtotal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        # Generate a short human-readable reference code (e.g. PK-A1B2C3D4)
        if not self.order_number:
            self.order_number = f'PK-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number


class OrderItem(models.Model):
    """Immutable price/name snapshot of a purchased item inside an Order."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    # Stored explicitly so historical receipts stay accurate even if the product changes later
    product_name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f'{self.product_name} x{self.quantity}'


class ContactMessage(models.Model):
    """Customer concierge inquiry submitted via the Contact page."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.subject} ({self.email})'
