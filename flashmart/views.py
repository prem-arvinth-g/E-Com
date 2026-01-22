from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth import authenticate, login as auth_login, logout
from django.http import JsonResponse
from . models import *
from flashmart.form import CustomUserForm, CustomAuthForm


def home(request):
    categories = Category.objects.filter(status=False)
    trending_products = Product.objects.filter(trending=True, status=False)[:8]
    # include all visible products for the home page
    products = Product.objects.filter(status=False)
    context = {
        'categories': categories,
        'trending_products': trending_products,
        'products': products,
    }
    return render(request, 'flashmart/index.html', context)

def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


def register(request):
    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully. Please sign in.')
            return redirect('login')
    else:
        form = CustomUserForm()

    return render(request, 'flashmart/register.html', {'form': form})


def orders(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to view your orders.')
        return redirect('login')

    # For now, use cart items as a placeholder for recent orders
    user_cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = user_cart.items.all()
    context = {
        'orders': [],
        'cart_items': cart_items,
    }
    return render(request, 'flashmart/orders.html', context)


def returns(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to view returns.')
        return redirect('login')

    # Placeholder: show cart items as returnable items for demo
    user_cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = user_cart.items.all()
    context = {
        'cart_items': cart_items,
    }
    return render(request, 'flashmart/returns.html', context)


def cart(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to view your cart.')
        return redirect('login')
    
    user_cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = user_cart.items.all()
    
    context = {
        'cart': user_cart,
        'cart_items': cart_items,
        'total_price': user_cart.get_total_price(),
        'total_items': user_cart.get_total_items(),
    }
    return render(request, 'flashmart/cart.html', context)


def login(request):
    if request.method == 'POST':
        form = CustomAuthForm(request=request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('home')
        else:
            form.add_error(None, 'Invalid username or password.')
    else:
        form = CustomAuthForm()

    return render(request, 'flashmart/login.html', {'form': form})


def profile(request):
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to view your profile.')
        return redirect('login')
    
    user = request.user
    user_cart, created = Cart.objects.get_or_create(user=user)
    cart_items = user_cart.items.all()
    
    context = {
        'user': user,
        'email': user.email,
        'username': user.username,
        'full_name': f'{user.first_name} {user.last_name}'.strip() or 'Not provided',
        'date_joined': user.date_joined.strftime('%B %d, %Y'),
        'member_since': user.date_joined.strftime('%B %Y'),
        'cart': user_cart,
        'cart_items': cart_items,
        'total_items': user_cart.get_total_items(),
    }
    return render(request, 'flashmart/profile.html', context)


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, status=False)
    related_products = Product.objects.filter(category=product.category, status=False).exclude(id=product_id)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
        'discount': product.discount_percentage,
    }
    return render(request, 'flashmart/product_detail.html', context)


def add_to_cart(request, product_id):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Please log in to add items to cart.'})
    # ensure the id refers to a visible product (not a category or hidden product)
    product = get_object_or_404(Product, id=product_id, status=False)
    user_cart, created = Cart.objects.get_or_create(user=request.user)
    
    quantity = int(request.POST.get('quantity', 1))

    # Validate quantity and stock
    if quantity < 1:
        return JsonResponse({'status': 'error', 'message': 'Invalid quantity.'})

    if product.quantity <= 0:
        return JsonResponse({'status': 'error', 'message': 'This product is currently out of stock.'})
    
    cart_item, item_created = CartItem.objects.get_or_create(
        cart=user_cart,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not item_created:
        cart_item.quantity += quantity
        cart_item.save()
    
    # Return JSON only for AJAX requests; otherwise redirect back (prevents raw JSON page).
    is_ajax = request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest' or request.headers.get('x-requested-with') == 'XMLHttpRequest'
    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'message': f'{product.name} added to cart!',
            'cart_total': user_cart.get_total_items(),
            'cart_price': user_cart.get_total_price()
        })
    else:
        messages.success(request, f'{product.name} added to cart!')
        # Redirect back to referring page if available, else to product detail
        referer = request.META.get('HTTP_REFERER')
        if referer:
            return redirect(referer)
        return redirect('product_detail', product_id=product.id)


def remove_from_cart(request, item_id):
    if not request.user.is_authenticated:
        return redirect('login')
    
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    
    messages.success(request, f'{product_name} removed from cart!')
    return redirect('cart')


def update_cart_quantity(request, item_id):
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Not authenticated'})
    
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        return JsonResponse({
            'status': 'success',
            'item_total': cart_item.get_item_total(),
            'cart_total': cart_item.cart.get_total_price(),
        })
    else:
        cart_item.delete()
        return JsonResponse({'status': 'success', 'message': 'Item removed'})


def category_products(request, category_id):
    """Display all products belonging to a category."""
    category = get_object_or_404(Category, id=category_id, status=False)
    products = Product.objects.filter(category=category, status=False)
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'flashmart/category_products.html', context)


def checkout(request):
    """Checkout page - Review cart and select shipping."""
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to proceed.')
        return redirect('login')
    
    user_cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = user_cart.items.all()
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    # Get user addresses
    shipping_addresses = Address.objects.filter(user=request.user, address_type='shipping')
    
    # Calculate totals
    subtotal = user_cart.get_total_price()
    tax = round(subtotal * 0.18, 2)  # 18% GST
    shipping_cost = 0 if subtotal >= 500 else 50  # Free shipping over 500
    total = subtotal + tax + shipping_cost
    
    context = {
        'cart': user_cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'shipping_cost': shipping_cost,
        'total': total,
        'shipping_addresses': shipping_addresses,
        'default_address': shipping_addresses.filter(is_default=True).first(),
    }
    return render(request, 'flashmart/checkout.html', context)


def payment_page(request):
    """Payment page - Select payment method and confirm order."""
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in to proceed.')
        return redirect('login')
    
    # Get order data from session
    order_data = request.session.get('order_data')
    if not order_data:
        messages.warning(request, 'Please complete checkout first.')
        return redirect('checkout')
    
    user_cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = user_cart.items.all()
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    # Calculate totals
    subtotal = user_cart.get_total_price()
    tax = round(subtotal * 0.18, 2)
    shipping_cost = order_data.get('shipping_cost', 0)
    total = subtotal + tax + shipping_cost
    
    # Shipping address
    shipping_address = None
    if order_data.get('shipping_address_id'):
        shipping_address = Address.objects.get(id=order_data['shipping_address_id'])
    
    # Billing address
    billing_address = None
    if order_data.get('billing_address_id'):
        billing_address = Address.objects.get(id=order_data['billing_address_id'])
    
    # User addresses for dropdown
    all_addresses = Address.objects.filter(user=request.user)
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'tax': tax,
        'shipping_cost': shipping_cost,
        'total': total,
        'shipping_address': shipping_address,
        'billing_address': billing_address,
        'all_addresses': all_addresses,
        'shipping_method': order_data.get('shipping_method', 'Standard Delivery'),
        'estimated_days': 5,
    }
    return render(request, 'flashmart/payment.html', context)


def process_payment(request):
    """Process payment and create order."""
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'error', 'message': 'Please log in'})
    
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method'})
    
    try:
        import json
        data = json.loads(request.body)
        
        user_cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_items = user_cart.items.all()
        
        if not cart_items.exists():
            return JsonResponse({'status': 'error', 'message': 'Cart is empty'})
        
        # Get addresses
        shipping_address = Address.objects.get(id=data.get('shipping_address_id'), user=request.user)
        
        billing_address = shipping_address
        if data.get('billing_address_id') and data.get('billing_address_id') != str(shipping_address.id):
            billing_address = Address.objects.get(id=data.get('billing_address_id'), user=request.user)
        
        # Calculate totals
        subtotal = user_cart.get_total_price()
        tax = round(subtotal * 0.18, 2)
        shipping_cost = 0 if subtotal >= 500 else 50
        total = subtotal + tax + shipping_cost
        
        # Create Order
        order = Order.objects.create(
            user=request.user,
            shipping_address=shipping_address,
            billing_address=billing_address,
            shipping_method=data.get('shipping_method', 'Standard Delivery'),
            shipping_cost=shipping_cost,
            subtotal=subtotal,
            tax=tax,
            total_amount=total,
            notes=data.get('special_instructions', ''),
        )
        
        # Create Order Items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price_at_purchase=item.product.selling_prize,
                item_total=item.get_item_total(),
            )
        
        # Create Payment Record
        payment_method = data.get('payment_method')
        payment = Payment.objects.create(
            order=order,
            payment_method=payment_method,
            amount=total,
            status='pending',
        )
        
        # Here you would integrate with actual payment gateway
        # For now, we'll mark it as completed for demo
        if payment_method == 'cod':
            # Cash on Delivery - Pending payment
            payment.status = 'pending'
        else:
            # Process payment (in real app, call payment gateway API)
            payment.status = 'completed'
            order.payment_status = 'completed'
            order.status = 'confirmed'
        
        # Store card details if credit/debit card
        if payment_method in ['credit_card', 'debit_card']:
            payment.card_last_four = data.get('card_last_four', '')
            payment.card_type = data.get('card_type', '')
        
        payment.save()
        order.save()
        
        # Clear the cart
        user_cart.items.all().delete()
        
        # Clear session
        if 'order_data' in request.session:
            del request.session['order_data']
        
        return JsonResponse({
            'status': 'success',
            'message': 'Order placed successfully',
            'order_id': order.order_id,
            'redirect_url': reverse('order_confirmation', args=[order.id])
        })
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


def order_confirmation(request, order_id):
    """Order confirmation page."""
    if not request.user.is_authenticated:
        messages.warning(request, 'Please log in.')
        return redirect('login')
    
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    context = {
        'order': order,
        'order_items': order.items.all(),
        'payment': order.payment,
        'shipping_address': order.shipping_address,
        'billing_address': order.billing_address,
    }
    return render(request, 'flashmart/order_confirmation.html', context)


def save_checkout_data(request):
    """Save checkout data to session."""
    if request.method == 'POST':
        request.session['order_data'] = {
            'shipping_address_id': request.POST.get('shipping_address_id'),
            'billing_address_id': request.POST.get('billing_address_id'),
            'shipping_method': request.POST.get('shipping_method', 'Standard Delivery'),
            'shipping_cost': float(request.POST.get('shipping_cost', 0)),
            'special_instructions': request.POST.get('special_instructions', ''),
        }
        request.session.modified = True
        return JsonResponse({'status': 'success', 'redirect_url': reverse('payment_page')})
    return JsonResponse({'status': 'error'})


def add_address(request):
    """Add new address via AJAX."""
    if request.method == 'POST':
        try:
            address = Address.objects.create(
                user=request.user,
                address_type=request.POST.get('address_type', 'shipping'),
                full_name=request.POST.get('full_name'),
                phone=request.POST.get('phone'),
                street=request.POST.get('street'),
                city=request.POST.get('city'),
                state=request.POST.get('state'),
                postal_code=request.POST.get('postal_code'),
                country=request.POST.get('country', 'India'),
            )
            return JsonResponse({
                'status': 'success',
                'address_id': address.id,
                'message': 'Address added successfully'
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error'})

