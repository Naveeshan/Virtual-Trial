from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

from .models import Category, Product, Cart, CartItem, Order, OrderItem, Wishlist, Review
from .forms import UserRegisterForm, LoginForm, CheckoutForm, ReviewForm, ProductForm

# Helper function to get/create cart for both authenticated and anonymous users
def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        # If there's an anonymous cart in session, merge it with the authenticated cart
        session_cart_id = request.session.get('cart_id')
        if session_cart_id:
            try:
                session_cart = Cart.objects.get(id=session_cart_id)
                for item in session_cart.items.all():
                    user_item, item_created = CartItem.objects.get_or_create(cart=cart, product=item.product)
                    if not item_created:
                        user_item.quantity += item.quantity
                    else:
                        user_item.quantity = item.quantity
                    user_item.save()
                # Clean up session cart
                session_cart.delete()
                del request.session['cart_id']
            except Cart.DoesNotExist:
                pass
        return cart
    else:
        cart_id = request.session.get('cart_id')
        if cart_id:
            try:
                cart = Cart.objects.get(id=cart_id)
            except Cart.DoesNotExist:
                cart = Cart.objects.create()
                request.session['cart_id'] = cart.id
        else:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id
        return cart


# Home View
def home(request):
    categories = Category.objects.all()[:4]
    featured_products = Product.objects.filter(featured=True)[:8]
    latest_reviews = Review.objects.all().order_by('-created_at')[:4]
    cart = get_or_create_cart(request)
    
    context = {
        'categories': categories,
        'featured_products': featured_products,
        'latest_reviews': latest_reviews,
        'cart': cart,
    }
    return render(request, 'core/home.html', context)


# Product Listing Page with Search & Filters
def products_view(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    cart = get_or_create_cart(request)
    
    # Search Filter
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(brand__icontains=query)
        )

    # Category Filter
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # Brand Filter
    brand_name = request.GET.get('brand')
    if brand_name:
        products = products.filter(brand=brand_name)

    # Price Filters
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # Sorting
    sort_by = request.GET.get('sort')
    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')

    # Get distinct brands for filter options
    brands = Product.objects.values_list('brand', flat=True).distinct()

    context = {
        'products': products,
        'categories': categories,
        'brands': brands,
        'cart': cart,
        'current_category': category_slug,
        'current_brand': brand_name,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
        'query': query,
    }
    return render(request, 'core/products.html', context)


# Product Detail View
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    reviews = product.reviews.all().order_by('-created_at')
    cart = get_or_create_cart(request)
    
    # AI recommendations - simple content recommendation based on category
    recommendations = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    
    # Review form submission
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to leave a review.")
            return redirect('login')
            
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            # Check if user already reviewed this product
            existing_review = Review.objects.filter(user=request.user, product=product).first()
            if existing_review:
                existing_review.rating = review_form.cleaned_data['rating']
                existing_review.comment = review_form.cleaned_data['comment']
                existing_review.save()
                messages.success(request, "Your review has been updated.")
            else:
                review = review_form.save(commit=False)
                review.user = request.user
                review.product = product
                review.save()
                messages.success(request, "Thank you for reviewing this product!")
            return redirect('product_detail', slug=product.slug)
    else:
        review_form = ReviewForm()

    # Check if item is in wishlist
    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()

    context = {
        'product': product,
        'reviews': reviews,
        'review_form': review_form,
        'recommendations': recommendations,
        'in_wishlist': in_wishlist,
        'cart': cart,
    }
    return render(request, 'core/product_detail.html', context)


# Cart Page
def cart_view(request):
    cart = get_or_create_cart(request)
    context = {
        'cart': cart,
    }
    return render(request, 'core/cart.html', context)


# Add to Cart View
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_or_create_cart(request)
    
    # Check if quantity is in POST/GET, defaults to 1
    quantity = int(request.POST.get('quantity', 1) if request.method == 'POST' else request.GET.get('quantity', 1))
    
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    
    messages.success(request, f"{product.name} added to your cart.")
    
    # Redirect back to where user came from, or cart
    return redirect(request.META.get('HTTP_REFERER', 'cart'))


# Remove from Cart View
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.warning(request, f"{product_name} removed from your cart.")
    return redirect('cart')


# Update Cart Quantity via POST
@require_POST
def update_cart_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    action = request.POST.get('action')
    
    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
            return JsonResponse({'status': 'removed', 'items_count': cart_item.cart.items_count, 'total': cart_item.cart.total_price})
            
    return JsonResponse({
        'status': 'updated',
        'quantity': cart_item.quantity,
        'subtotal': cart_item.subtotal,
        'items_count': cart_item.cart.items_count,
        'total': cart_item.cart.total_price
    })


# Wishlist Page
@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    cart = get_or_create_cart(request)
    context = {
        'wishlist_items': wishlist_items,
        'cart': cart,
    }
    return render(request, 'core/wishlist.html', context)


# Toggle Wishlist item
@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if wishlist_item:
        wishlist_item.delete()
        messages.warning(request, f"{product.name} removed from your wishlist.")
        status = 'removed'
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f"{product.name} added to your wishlist.")
        status = 'added'
        
    return redirect(request.META.get('HTTP_REFERER', 'wishlist'))


# Checkout View
def checkout(request):
    cart = get_or_create_cart(request)
    
    if cart.items.count() == 0:
        messages.error(request, "Your cart is empty. Please add some products before checking out.")
        return redirect('products')
        
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Process Simulated Order
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total_amount = cart.total_price
            order.status = 'Paid'  # Demo card payment auto-processes successfully
            order.save()
            
            # Save Order Items
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
                # Deduct stock
                item.product.stock = max(0, item.product.stock - item.quantity)
                item.product.save()
                
            # Clear Cart
            cart.items.all().delete()
            
            messages.success(request, "Thank you! Your simulated payment was processed, and your order has been placed.")
            request.session['last_order_id'] = order.id
            return redirect('order_confirmation')
    else:
        # Prepopulate authenticated user details
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'full_name': f"{request.user.first_name} {request.user.last_name}",
                'email': request.user.email,
            }
        form = CheckoutForm(initial=initial_data)

    context = {
        'cart': cart,
        'form': form,
    }
    return render(request, 'core/checkout.html', context)


# Order Confirmation
def order_confirmation(request):
    order_id = request.session.get('last_order_id')
    if not order_id:
        messages.error(request, "No order context found.")
        return redirect('home')
        
    order = get_object_or_404(Order, id=order_id)
    cart = get_or_create_cart(request)
    
    context = {
        'order': order,
        'cart': cart,
    }
    return render(request, 'core/order_confirmation.html', context)


# User Register View
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to the Virtual Try-On Shop, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Registration failed. Please double check the fields below.")
    else:
        form = UserRegisterForm()
        
    cart = get_or_create_cart(request)
    return render(request, 'core/register.html', {'form': form, 'cart': cart})


# User Login View
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                # Resolve cart merges if anonymous cart items exist
                get_or_create_cart(request)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
        
    cart = get_or_create_cart(request)
    return render(request, 'core/login.html', {'form': form, 'cart': cart})


# User Logout View
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# User Profile
@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    cart = get_or_create_cart(request)
    
    context = {
        'orders': orders,
        'cart': cart,
    }
    return render(request, 'core/profile.html', context)


# Virtual Try-On Page
def tryon_view(request):
    cart = get_or_create_cart(request)
    products = Product.objects.exclude(tryon_image='')
    
    # Selected try-on product from query parameters
    selected_product_id = request.GET.get('product')
    selected_product = None
    if selected_product_id:
        selected_product = Product.objects.filter(id=selected_product_id).first()
        
    # Categorize items for sidebar drawer select
    glasses_items = products.filter(tryon_type='glasses')
    hat_items = products.filter(tryon_type='hat')
    clothes_items = products.filter(tryon_type='clothes')
    accessory_items = products.filter(tryon_type='accessory')
    
    context = {
        'cart': cart,
        'tryon_products': products,
        'selected_product': selected_product,
        'glasses_items': glasses_items,
        'hat_items': hat_items,
        'clothes_items': clothes_items,
        'accessory_items': accessory_items,
    }
    return render(request, 'core/tryon.html', context)


# Custom Sleek Admin Dashboard Panel (Staff Only)
@staff_member_required
def admin_dashboard(request):
    cart = get_or_create_cart(request)
    total_sales = Order.objects.filter(status='Paid').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_users = User.objects.count()
    
    latest_orders = Order.objects.all().order_by('-created_at')[:5]
    all_products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    
    # Handle direct product additions from the dashboard page
    if request.method == 'POST':
        product_form = ProductForm(request.POST, request.FILES)
        if product_form.is_valid():
            new_prod = product_form.save()
            messages.success(request, f"New product '{new_prod.name}' has been created successfully!")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Failed to create product. Check input values.")
    else:
        product_form = ProductForm()
        
    context = {
        'cart': cart,
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_products': total_products,
        'total_users': total_users,
        'latest_orders': latest_orders,
        'all_products': all_products,
        'categories': categories,
        'product_form': product_form,
    }
    return render(request, 'core/admin_dashboard.html', context)
