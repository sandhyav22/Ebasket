from django.urls import path
from . import views

from django.urls import path
from . import views

app_name = 'eshop'


app_name = "eshop"

urlpatterns = [
    # Home & Product Pages
   
    path('', views.home, name='home'),
     path('index/', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('privacy/', views.privacy, name='privacy'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),  # ✅ add this
    path('cart/', views.view_cart, name='view_cart'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),

    # Cart
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('cart/update/<int:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),

    # Wishlist
    path('wishlist/', views.view_wishlist, name='view_wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),

    # Checkout & Payment
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/<int:product_id>/', views.checkout, name='checkout_single'),
    path('checkout/confirm/', views.confirm_checkout, name='confirm_checkout'),

    path('payment/', views.payment_view, name='payment_view'),
    path('payment/success/', views.payment_success, name='payment_success'),

    # Orders & Tracking
    path('orders/', views.orders_view, name='orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('track/<int:order_id>/', views.track_order, name='track_order'),
    path('order/<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),

    path('search/', views.search_products, name='search_products'),
    
]