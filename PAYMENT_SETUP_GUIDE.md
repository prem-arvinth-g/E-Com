# FlashMart Payment System - Quick Setup Guide

## Step-by-Step Implementation

### 1. **Update Database**

Run migrations to create new tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

This will create:
- `flashmart_address` table
- `flashmart_order` table
- `flashmart_orderitem` table
- `flashmart_payment` table

### 2. **Verify Files Created**

Ensure these files exist in your project:

```
flashmart/
├── models.py (✓ Updated with new models)
├── views.py (✓ Updated with new views)
├── urls.py (✓ Updated with new routes)
├── admin.py (✓ Updated with admin configurations)
├── migrations/
│   └── 0004_payment_system.py (✓ New migration)
└── templates/flashmart/
    ├── checkout.html (✓ New)
    ├── payment.html (✓ New)
    └── order_confirmation.html (✓ New)
```

### 3. **Test the Payment Flow**

1. **Login** to the application
2. **Add products** to cart
3. **Click "Proceed to Checkout"** button on cart page
4. **Select shipping address** or add a new one
5. **Select shipping method** (Standard/Express/Same-Day)
6. **Click "Continue to Payment"**
7. **Select payment method** (6 options available)
8. **Enter card details** (if credit/debit card)
9. **Click "Place Order Securely"**
10. **View order confirmation** page

### 4. **Check Orders in Admin**

Go to Django Admin:
1. Navigate to `http://localhost:8000/admin/`
2. Go to **Orders** section
3. View all orders with details:
   - Order ID
   - Customer
   - Total amount
   - Order status
   - Payment status
   - Shipping address
   - Order items
   - Payment method

### 5. **Features Available**

✅ **Multiple Payment Methods**
- Credit Card
- Debit Card
- UPI
- Net Banking
- Digital Wallet
- Cash on Delivery

✅ **Address Management**
- Save multiple addresses
- Set default address
- Add address during checkout
- Separate shipping/billing

✅ **Shipping Options**
- Standard Delivery: Free (₹500+)
- Express Delivery: ₹100 (2-3 days)
- Same-Day Delivery: ₹200 (24 hours)

✅ **Automatic Calculations**
- Subtotal
- Tax (18% GST)
- Shipping charges
- Final total

✅ **Order Management**
- Auto-generated order IDs (FMS202501101234 format)
- Order tracking
- Order items display
- Payment status tracking

✅ **Security**
- CSRF protection
- Card validation
- Form validation
- SSL indicators
- PCI DSS badges

### 6. **Customize Settings (Optional)**

#### In `prem_project/settings.py`:

```python
# Tax rate (default: 18%)
TAX_RATE = 0.18

# Free shipping threshold (default: 500)
FREE_SHIPPING_THRESHOLD = 500

# Standard shipping cost (default: 50)
STANDARD_SHIPPING_COST = 50

# Payment gateway keys (when integrating)
RAZORPAY_KEY_ID = 'your_key_id'
RAZORPAY_KEY_SECRET = 'your_key_secret'
```

#### In `models.py` (if needed):

```python
# Modify ORDER_STATUS choices
ORDER_STATUS = [
    ('pending', 'Pending'),
    # Add more statuses as needed
]

# Modify PAYMENT_METHODS
PAYMENT_METHODS = [
    ('credit_card', 'Credit Card'),
    # Add more methods as needed
]
```

### 7. **Integration with Real Payment Gateway**

Currently, the payment system is ready for integration with:

**Option A: Razorpay**
```python
# In process_payment view
import razorpay

if payment_method != 'cod':
    # Initialize Razorpay client
    client = razorpay.Client(
        auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
    )
    
    # Create Razorpay order
    razorpay_order = client.order.create({
        'amount': int(total * 100),
        'currency': 'INR'
    })
    
    payment.transaction_id = razorpay_order['id']
    payment.status = 'completed'  # After verification
```

**Option B: Stripe**
```python
# In process_payment view
import stripe

stripe.api_key = STRIPE_SECRET_KEY

if payment_method != 'cod':
    intent = stripe.PaymentIntent.create(
        amount=int(total * 100),
        currency='inr'
    )
    
    payment.transaction_id = intent.id
    payment.status = 'completed'  # After verification
```

### 8. **Email Notifications (Optional)**

Add to `process_payment` view:

```python
from django.core.mail import send_mail
from django.template.loader import render_to_string

# Send order confirmation email
email_body = render_to_string('email_templates/order_confirmation.html', {
    'order': order,
    'user': request.user,
})

send_mail(
    f'Order Confirmation - {order.order_id}',
    email_body,
    'noreply@flashmart.com',
    [request.user.email],
    html_message=email_body,
)
```

### 9. **SMS Notifications (Optional)**

```python
# Use services like Twilio, MSG91, or AWS SNS
import twilio.rest

client = twilio.rest.Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

message = client.messages.create(
    body=f'Order {order.order_id} confirmed. Total: ₹{order.total_amount}',
    from_=TWILIO_PHONE,
    to=user.phone_number
)
```

### 10. **Testing Checklist**

**Before Going Live:**

- [ ] Test checkout flow completely
- [ ] Test all payment methods
- [ ] Verify email notifications (if implemented)
- [ ] Check order appears in admin
- [ ] Verify address saved to user
- [ ] Test form validation
- [ ] Test AJAX functionality
- [ ] Test on mobile browsers
- [ ] Verify SSL certificate installed
- [ ] Test payment gateway integration
- [ ] Test COD workflow
- [ ] Test cart clears after order
- [ ] Test order confirmation page
- [ ] Test user authentication checks
- [ ] Test error handling

### 11. **Common Issues & Solutions**

| Issue | Solution |
|-------|----------|
| Migration errors | Run `python manage.py makemigrations` first |
| Order not saving | Check user authentication, ensure cart has items |
| Payment page not loading | Clear session, check browser console for errors |
| Address not showing in dropdown | Verify address was created and belongs to user |
| CSRF token error | Ensure `{% csrf_token %}` in forms, CSRF middleware enabled |
| Prices not calculating | Check if `subtotal` and `shipping_cost` are in context |
| Card details not validating | Check input field IDs match JavaScript code |

### 12. **Performance Optimization**

```python
# In views.py - Use select_related and prefetch_related

from django.db.models import Prefetch

def order_confirmation(request, order_id):
    order = Order.objects.select_related(
        'user', 'shipping_address', 'billing_address', 'payment'
    ).prefetch_related(
        'items__product'
    ).get(id=order_id, user=request.user)
    # ... rest of view
```

### 13. **Security Hardening**

```python
# In settings.py

# For payment pages only
SESSION_COOKIE_SECURE = True  # HTTPS only
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True

# Add security headers
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_SSL_REDIRECT = True
```

### 14. **Monitoring & Logging**

```python
# In views.py
import logging

logger = logging.getLogger(__name__)

def process_payment(request):
    try:
        # ... payment processing code
        logger.info(f"Order created: {order.order_id}")
        return JsonResponse({'status': 'success'})
    except Exception as e:
        logger.error(f"Payment error: {str(e)}", exc_info=True)
        return JsonResponse({'status': 'error'})
```

---

## Next Steps

1. ✅ Database migration done
2. ✅ All templates created
3. ✅ Views implemented
4. ✅ Admin configured
5. **Next:** Test the complete flow
6. **Then:** Integrate with payment gateway
7. **Finally:** Deploy to production

---

## Support

For issues or questions:
- Check the main **PAYMENT_SYSTEM_DOCUMENTATION.md** file
- Review browser console for JavaScript errors
- Check Django error logs
- Verify database migrations ran successfully

---

**Ready to start?**

```bash
# Run server
python manage.py runserver

# Test at:
# http://localhost:8000/cart/ → Proceed to Checkout
# http://localhost:8000/checkout/ → Select Address & Shipping
# http://localhost:8000/payment/ → Select Payment Method
# http://localhost:8000/order-confirmation/<id>/ → View Confirmation
```

Good luck! 🚀
