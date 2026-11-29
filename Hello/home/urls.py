from django.urls import path

from home import views

urlpatterns = [
    # Storefront & product discovery
    path('', views.index, name='index'),
    path('shop/', views.shop_view, name='shop'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),

    # Shopping bag, checkout & order archive
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/confirmed/<str:order_number>/', views.order_success, name='order_success'),
    path('orders/', views.orders_view, name='orders'),

    # Account authentication
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signed-out/', views.logout_done, name='logout_done'),

    # Brand & concierge pages
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),
]
