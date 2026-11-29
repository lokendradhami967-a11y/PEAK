from .models import Cart, Category


def _get_active_cart(request):
    """Return the user's or guest session's Cart without creating an empty row on GET."""
    if request.user.is_authenticated:
        return Cart.objects.filter(user=request.user).first()
    session_key = request.session.session_key
    if session_key:
        return Cart.objects.filter(session_key=session_key).first()
    return None


def store_context(request):
    """Inject live navbar bag count and ordered categories into every template."""
    cart = _get_active_cart(request)
    cart_count = cart.total_items if cart else 0
    categories = Category.objects.all()
    return {
        'cart_count': cart_count,
        'nav_categories': categories,
    }
