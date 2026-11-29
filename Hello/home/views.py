from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CheckoutForm, ContactForm, SignUpForm
from .models import Cart, CartItem, Category, Order, OrderItem, Product

# Supported promotional discount codes mapped to their percentage rate
PROMO_CODES = {
    'PEAK10': Decimal('0.10'),
    'LUXURY15': Decimal('0.15'),
}
FREE_SHIPPING_THRESHOLD = Decimal('1999.00')
STANDARD_SHIPPING_FEE = Decimal('149.00')


def _is_ajax(request):
    """Detect async fetch/XHR requests so views can return JSON instead of redirecting."""
    return (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        or 'application/json' in request.headers.get('Accept', '')
    )


def _get_or_create_cart(request):
    """Fetch or create a Cart for the signed-in user or anonymous browser session."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    # Ensure anonymous visitors have a persistent Django session key
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(
        session_key=request.session.session_key,
        defaults={'user': None},
    )
    return cart


def _get_active_cart(request):
    """Look up the active Cart on read-only pages without creating empty database rows."""
    if request.user.is_authenticated:
        return Cart.objects.filter(user=request.user).first()
    if request.session.session_key:
        return Cart.objects.filter(session_key=request.session.session_key).first()
    return None


def _merge_session_cart(request, user, old_session_key):
    """Transfer any guest-session bag items into the user's cart after login/signup."""
    if not old_session_key:
        return
    guest_cart = Cart.objects.filter(session_key=old_session_key, user__isnull=True).first()
    if not guest_cart:
        return
    user_cart, _ = Cart.objects.get_or_create(user=user)
    for item in guest_cart.items.select_related('product'):
        target, created = CartItem.objects.get_or_create(
            cart=user_cart,
            product=item.product,
            defaults={'quantity': item.quantity},
        )
        if not created:
            target.quantity += item.quantity
            target.save(update_fields=['quantity'])
    guest_cart.delete()


def _calculate_totals(cart, promo_code=''):
    """Compute cart subtotal, promo discount, shipping cost, and grand total."""
    subtotal = cart.subtotal if cart else Decimal('0.00')
    code = (promo_code or '').strip().upper()
    rate = PROMO_CODES.get(code, Decimal('0.00'))
    discount = (subtotal * rate).quantize(Decimal('0.01')) if rate else Decimal('0.00')
    discounted_subtotal = max(Decimal('0.00'), subtotal - discount)

    # Grant complimentary express shipping once discounted subtotal meets threshold
    if subtotal == 0 or discounted_subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = Decimal('0.00')
    else:
        shipping = STANDARD_SHIPPING_FEE

    total = discounted_subtotal + shipping
    remaining_for_free_shipping = max(Decimal('0.00'), FREE_SHIPPING_THRESHOLD - discounted_subtotal)
    return {
        'subtotal': subtotal,
        'promo_code': code if rate else '',
        'discount_amount': discount,
        'shipping_amount': shipping,
        'total': total,
        'remaining_for_free_shipping': remaining_for_free_shipping,
    }


def _filter_products(request):
    """Apply search query, category filter, and sort order from URL query params."""
    products = Product.objects.select_related('category').all()
    search_query = request.GET.get('q', '').strip()
    active_category = request.GET.get('category', '').strip()
    active_sort = request.GET.get('sort', 'featured').strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(subtitle__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )
    if active_category and active_category != 'all':
        products = products.filter(category__slug=active_category)

    sort_map = {
        'featured': ('-is_featured', '-created_at', 'id'),
        'price_asc': ('price', 'id'),
        'price_desc': ('-price', 'id'),
        'rating': ('-rating', '-review_count'),
    }
    products = products.order_by(*sort_map.get(active_sort, sort_map['featured']))
    return products, search_query, active_category, active_sort


def index(request):
    """Render the editorial homepage with hero showcase and filterable catalog."""
    products, search_query, active_category, active_sort = _filter_products(request)
    categories = Category.objects.all()
    featured_products = Product.objects.filter(is_featured=True).select_related('category')[:3]
    return render(request, 'index.html', {
        'products': products,
        'featured_products': featured_products,
        'categories': categories,
        'search_query': search_query,
        'active_category': active_category or 'all',
        'active_sort': active_sort,
    })


def shop_view(request):
    """Render the dedicated full collection catalog page."""
    products, search_query, active_category, active_sort = _filter_products(request)
    categories = Category.objects.all()
    return render(request, 'shop.html', {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'active_category': active_category or 'all',
        'active_sort': active_sort,
    })


def product_detail(request, slug):
    """Render individual product details, specifications, and related pairings."""
    product = get_object_or_404(Product.objects.select_related('category'), slug=slug)
    related_products = (
        Product.objects.filter(category=product.category)
        .exclude(pk=product.pk)
        .select_related('category')[:3]
    )
    if not related_products:
        related_products = Product.objects.exclude(pk=product.pk).select_related('category')[:3]
    return render(request, 'product_detail.html', {
        'product': product,
        'related_products': related_products,
    })


def add_to_cart(request, product_id):
    """Add a product to the active cart (supports both AJAX JSON and standard POST)."""
    product = get_object_or_404(Product, id=product_id)
    if request.method != 'POST':
        return redirect('product_detail', slug=product.slug)

    # Clamp requested quantity to a safe range (1..20)
    try:
        qty = max(1, min(20, int(request.POST.get('quantity', 1))))
    except (TypeError, ValueError):
        qty = 1

    if product.stock <= 0:
        msg = f'{product.name} is currently out of stock.'
        if _is_ajax(request):
            return JsonResponse({'ok': False, 'message': msg}, status=400)
        messages.warning(request, msg)
        return redirect('product_detail', slug=product.slug)

    cart = _get_or_create_cart(request)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': min(qty, product.stock)},
    )
    if not created:
        # Cap total line quantity at available inventory
        cart_item.quantity = min(cart_item.quantity + qty, product.stock)
        cart_item.save(update_fields=['quantity'])

    msg = f'{product.name} added to your bag.'
    if _is_ajax(request):
        return JsonResponse({
            'ok': True,
            'message': msg,
            'cart_count': cart.total_items,
            'item_quantity': cart_item.quantity,
        })

    messages.success(request, msg)
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'index'
    return redirect(next_url)


def cart_view(request):
    """Display the shopping bag and handle promotional code submissions."""
    cart = _get_active_cart(request)
    if request.method == 'POST' and 'promo_code' in request.POST:
        code = request.POST.get('promo_code', '').strip().upper()
        if not code:
            request.session.pop('promo_code', None)
            messages.info(request, 'Promo code removed.')
        elif code in PROMO_CODES:
            request.session['promo_code'] = code
            messages.success(request, f'Code {code} applied to your bag.')
        else:
            messages.warning(request, 'Invalid promo code. Try PEAK10 or LUXURY15.')
        return redirect('cart')

    cart_items = (
        cart.items.select_related('product', 'product__category').order_by('-created_at')
        if cart
        else []
    )
    totals = _calculate_totals(cart, request.session.get('promo_code', ''))
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        **totals,
    })


def update_cart(request, item_id):
    """Update the quantity of a CartItem owned by the current user/session."""
    cart = _get_active_cart(request)
    if not cart or request.method != 'POST':
        return redirect('cart')

    # Scoping by cart=cart prevents users from modifying someone else's CartItem
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    try:
        quantity = int(request.POST.get('quantity', item.quantity))
    except (TypeError, ValueError):
        quantity = item.quantity

    if quantity <= 0:
        item.delete()
        msg = f'{item.product.name} removed from your bag.'
    else:
        max_qty = max(1, item.product.stock)
        item.quantity = min(quantity, max_qty)
        item.save(update_fields=['quantity'])
        msg = f'Updated {item.product.name} quantity to {item.quantity}.'

    totals = _calculate_totals(cart, request.session.get('promo_code', ''))
    if _is_ajax(request):
        return JsonResponse({
            'ok': True,
            'message': msg,
            'cart_count': cart.total_items,
            'item_subtotal': str(item.subtotal) if quantity > 0 else '0.00',
            'subtotal': str(totals['subtotal']),
            'discount_amount': str(totals['discount_amount']),
            'shipping_amount': str(totals['shipping_amount']),
            'total': str(totals['total']),
        })

    messages.success(request, msg)
    return redirect('cart')


def remove_from_cart(request, item_id):
    """Delete an item from the active cart."""
    cart = _get_active_cart(request)
    if not cart or request.method != 'POST':
        return redirect('cart')

    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    name = item.product.name
    item.delete()

    if _is_ajax(request):
        totals = _calculate_totals(cart, request.session.get('promo_code', ''))
        return JsonResponse({
            'ok': True,
            'message': f'{name} removed.',
            'cart_count': cart.total_items,
            'total': str(totals['total']),
        })

    messages.info(request, f'{name} removed from your bag.')
    return redirect('cart')


def checkout_view(request):
    """Validate shipping/payment details and atomically convert the cart into an Order."""
    cart = _get_active_cart(request)
    cart_items = (
        list(cart.items.select_related('product').order_by('-created_at'))
        if cart
        else []
    )
    if not cart_items:
        messages.info(request, 'Your bag is empty. Add an item before checking out.')
        return redirect('cart')

    totals = _calculate_totals(cart, request.session.get('promo_code', ''))

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Wrap order creation, stock decrement, and cart clearing in a single DB transaction
            with transaction.atomic():
                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                order.session_key = request.session.session_key or ''
                order.promo_code = totals['promo_code']
                order.subtotal_amount = totals['subtotal']
                order.discount_amount = totals['discount_amount']
                order.shipping_amount = totals['shipping_amount']
                order.total_amount = totals['total']
                order.save()

                for cart_item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=cart_item.product,
                        product_name=cart_item.product.name,
                        unit_price=cart_item.product.price,
                        quantity=cart_item.quantity,
                        subtotal=cart_item.subtotal,
                    )
                    if cart_item.product.stock >= cart_item.quantity:
                        cart_item.product.stock -= cart_item.quantity
                        cart_item.product.save(update_fields=['stock'])

                # Empty the bag and clear applied promo once the order succeeds
                cart.items.all().delete()
                request.session.pop('promo_code', None)
                request.session['last_order_number'] = order.order_number

            return redirect('order_success', order_number=order.order_number)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'full_name': request.user.get_full_name() or request.user.username,
                'email': request.user.email,
            }
        form = CheckoutForm(initial=initial)

    return render(request, 'checkout.html', {
        'form': form,
        'cart_items': cart_items,
        **totals,
    })


def order_success(request, order_number):
    """Show the order receipt to its owning user or the guest session that placed it."""
    filters = Q(order_number=order_number)
    if request.user.is_authenticated:
        order = get_object_or_404(
            Order.objects.prefetch_related('items'),
            filters & (Q(user=request.user) | Q(order_number=request.session.get('last_order_number', ''))),
        )
    else:
        allowed_number = request.session.get('last_order_number', '')
        if order_number != allowed_number:
            return redirect('index')
        order = get_object_or_404(Order.objects.prefetch_related('items'), order_number=order_number)
    return render(request, 'order_success.html', {'order': order})


@login_required
def orders_view(request):
    """List past orders belonging to the authenticated user."""
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders.html', {'orders': orders})


def signup(request):
    """Register a new user account, sign them in, and preserve their guest cart."""
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        old_session_key = request.session.session_key
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            _merge_session_cart(request, user, old_session_key)
            messages.success(request, f'Welcome to Peak, {user.username}.')
            return redirect('index')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


def login_view(request):
    """Authenticate an existing user and merge any guest session bag items."""
    if request.user.is_authenticated:
        return redirect('index')
    error_message = ''
    if request.method == 'POST':
        old_session_key = request.session.session_key
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            _merge_session_cart(request, user, old_session_key)
            messages.success(request, f'Welcome back, {user.username}.')
            next_url = request.GET.get('next') or request.POST.get('next') or 'index'
            return redirect(next_url)
        error_message = 'Invalid username or password.'
    return render(request, 'login.html', {'error_message': error_message})


def logout_view(request):
    """Sign out via POST to prevent CSRF-triggered logouts, then redirect to confirmation."""
    if request.method == 'POST':
        auth_logout(request)
        messages.info(request, 'You have been signed out.')
        return redirect('logout_done')
    return redirect('index')


def logout_done(request):
    """Render the post-logout confirmation screen."""
    return render(request, 'logout.html')


def about(request):
    """Render the Peak Atelier brand story page."""
    return render(request, 'about.html')


def services(request):
    """Render the bespoke client services page."""
    return render(request, 'services.html')


def contact(request):
    """Render the concierge page and persist submitted inquiries to the database."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you. Our Peak Concierge will respond within 24 hours.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})
