

# Create your views here.
# views.py (top of file)

import razorpay
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Order, Product, Category  # adjust if your Product model is elsewhere
from .cart import Cart
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout

razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, 
settings.RAZORPAY_KEY_SECRET)) 

def index(request):
    categories = Category.objects.all()
    return render(request, 'eshop/index.html', {'categories': categories})

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    return render(request, 'eshop/category_products.html', {
        'category': category,
        'products': products
    })
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'eshop/product_detail.html', {'product': product})


def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
        }

    request.session['cart'] = cart
    request.session.modified = True

    # Return JSON if called via AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        total_items = sum(item['quantity'] for item in cart.values())
        return JsonResponse({'success': True, 'count': total_items})
    else:
        return redirect('eshop:view_cart')


def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = Cart(request)
    cart.remove(product)
    return redirect('eshop:view_cart')


def clear_cart(request):
    cart = Cart(request)
    cart.clear()
    return redirect('eshop:view_cart')


def view_cart(request):
    cart = Cart(request)
    return render(request, 'eshop/cart.html', {'cart': cart})




# Wishlist system using sessions
def add_to_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id not in wishlist:
        wishlist.append(product_id)
        request.session['wishlist'] = wishlist
    return redirect('eshop:view_wishlist')


def view_wishlist(request):
    wishlist = request.session.get('wishlist', [])
    products = Product.objects.filter(id__in=wishlist)
    return render(request, 'eshop/wishlist.html', {'products': products})


# Simple Buy Now (simulate direct checkout)
def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'eshop/checkout.html', {'product': product})

@login_required
def checkout(request, product_id=None):
    product = None
    cart = None
    total_price = 0

    if product_id:
        # 🛍️ Single Product Checkout
        product = get_object_or_404(Product, id=product_id)
        total_price = product.price
    else:
        # 🛒 Cart Checkout
        cart = []
        session_cart = request.session.get('cart', {})
        for pid, details in session_cart.items():
            p = get_object_or_404(Product, id=pid)
            item_total = details['quantity'] * p.price
            cart.append({
                'product': p,
                'quantity': details['quantity'],
                'total_price': item_total
            })
        total_price = sum(item['total_price'] for item in cart)

    context = {
        'product': product,
        'cart': cart,
        'total_price': total_price
    }
    return render(request, 'eshop/checkout.html', context)



@login_required
def checkout_cart(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect('eshop:view_cart')
    return render(request, 'eshop/checkout.html', {'cart': cart})


@login_required
def checkout_single(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'eshop/checkout.html', {'product': product})

def update_cart_count(request):
    cart = request.session.get('cart', {})
    count = sum(item['quantity'] for item in cart.values())
    return JsonResponse({'count': count})



def update_cart_quantity(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        product = get_object_or_404(Product, id=product_id)

        if str(product_id) in cart:
            cart[str(product_id)]['quantity'] = quantity
            request.session['cart'] = cart
            messages.success(request, "Quantity updated!")
        else:
            messages.error(request, "Product not found in cart.")

    return redirect('eshop:view_cart')

def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()  # ✅ Password is hashed automatically
            messages.success(request, "Account created successfully! You can now log in.")
            return redirect('eshop:login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserCreationForm()
    return render(request, "eshop/signup.html", {"form": form})

# -------------------
# LOGIN VIEW
# -------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("eshop:index")
        else:
            messages.error(request, "Invalid username or password!")
    return render(request, "eshop/login.html")

# -------------------
# LOGOUT VIEW
# -------------------
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect("eshop:index")

def orders_view(request):
    # Example order history (in real app, fetch from DB)
    orders = [
        {"id": 101, "total": 1200, "status": "Delivered"},
        {"id": 102, "total": 870, "status": "Processing"},
    ]
    return render(request, 'eshop/orders.html', {'orders': orders})


def search_products(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    products = Product.objects.all()

    # Apply filters
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    categories = Category.objects.all()

    # AJAX support (optional)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        results = [
            {
                'name': p.name,
                'price': p.price,
                'image': p.image.url if p.image else '',
                'url': f"/product/{p.slug}/",
            }
            for p in products
        ]
        return JsonResponse({'results': results})

    return render(request, 'eshop/search_results.html', {
        'query': query,
        'products': products,
        'categories': categories,
        'selected_category': category_id,
        'min_price': min_price or '',
        'max_price': max_price or '',
    })


@login_required
def payment_view(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect('eshop:cart')

    # Calculate total
    total_amount = sum(float(item['price']) * item['quantity'] for item in cart.values())
    amount_paise = int(total_amount * 100)  # Razorpay uses paise

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    razorpay_order = client.order.create({
        "amount": amount_paise,
        "currency": "INR",
        "payment_capture": "1"
    })

    order = Order.objects.create(
        user=request.user,
        razorpay_order_id=razorpay_order['id'],
        total_amount=total_amount,
        status="Pending"
    )

    context = {
        "order": order,
        "razorpay_key": settings.RAZORPAY_KEY_ID,
        "amount": amount_paise,
        "razorpay_order_id": razorpay_order['id'],
    }
    return render(request, 'eshop/payment.html', context)


@login_required
def payment_success(request):
    if request.method == "POST":
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_payment_id = request.POST.get('razorpay_payment_id')

        order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)
        order.razorpay_payment_id = razorpay_payment_id
        order.status = 'Paid'
        order.save()

        # clear session cart
        if 'cart' in request.session:
            del request.session['cart']

        return render(request, 'eshop/payment_success.html', {'order': order})

    return redirect('eshop:index')

@login_required
def orders_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'eshop/orders.html', {'orders': orders})



@login_required
def track_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Example progress stages (you can modify these based on your model)
    steps = [
        {"name": "Ordered", "done": True},
        {"name": "Shipped", "done": order.status in ["Shipped", "Out for Delivery", "Delivered"]},
        {"name": "Out for Delivery", "done": order.status in ["Out for Delivery", "Delivered"]},
        {"name": "Delivered", "done": order.status == "Delivered"},
    ]

    return render(request, 'eshop/track_order.html', {"order": order, "steps": steps})


@login_required
def confirm_checkout(request):
    if request.method == "POST":
        name = request.POST.get("name")
        address = request.POST.get("address")
        phone = request.POST.get("phone")

        # Optional: save order details or shipping info
        messages.success(request, "Checkout confirmed! Redirecting to payment...")

        # Redirect to payment page
        return redirect("eshop:payment_view")
    
    messages.error(request, "Invalid request.")
    return redirect("eshop:checkout")




def logout_view(request):
    logout(request)
    return redirect('eshop:index')


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'eshop/order_detail.html', {'order': order})

def home(request):
    return render(request, 'eshop/home.html')

def about(request):
    return render(request, 'eshop/about.html')

def contact(request):
    return render(request, 'eshop/contact.html')

def privacy(request):
    return render(request, 'eshop/privacy.html')


def cancel_order(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)

        # Only allow cancelling orders that are not delivered or already cancelled
        if order.status not in ['Cancelled', 'Delivered']:
            order.status = 'Cancelled'
            order.save()

    return redirect('eshop:orders')  # Redirect back to orders page