from django.urls import path
from . import views

urlpatterns = [
    # Home Page
    path('', views.home, name='home'),
    
    # Products Catalog
    path('products/', views.products_view, name='products'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    
    # Cart Handling
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    
    # Wishlist Handling
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    
    # Checkout & Orders
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/confirmation/', views.order_confirmation, name='order_confirmation'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # User Profile
    path('profile/', views.profile_view, name='profile'),
    
    # Virtual Try-On
    path('tryon/', views.tryon_view, name='tryon'),
    
    # Custom Dashboard
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
