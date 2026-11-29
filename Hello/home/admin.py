from django.contrib import admin

from .models import Cart, CartItem, Category, ContactMessage, Order, OrderItem, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for storefront product categories."""

    list_display = ('name', 'slug', 'display_order')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('display_order', 'name')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for managing catalog items, pricing, and stock."""

    list_display = ('name', 'category', 'price', 'stock', 'is_featured', 'badge')
    list_filter = ('category', 'is_featured')
    search_fields = ('name', 'subtitle', 'description')
    prepopulated_fields = {'slug': ('name',)}


class OrderItemInline(admin.TabularInline):
    """Read-only inline display of purchased line items inside an Order."""

    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'unit_price', 'quantity', 'subtotal')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin view for reviewing customer orders and fulfillment status."""

    list_display = ('order_number', 'full_name', 'email', 'total_amount', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('order_number', 'full_name', 'email')
    inlines = [OrderItemInline]


# Register supporting models with default admin views
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(ContactMessage)
