# FlashMart Payment System - API & Integration Guide

## Overview
Complete REST API endpoints and integration specifications for the FlashMart payment system.

---

## Base URLs

```
Development: http://localhost:8000
Production: https://flashmart.com
API Version: v1
```

---

## Authentication

All endpoints require Django session-based authentication (user must be logged in).

### Request Headers
```
Content-Type: application/json
X-CSRFToken: {csrf_token}
```

---

## Endpoints

### 1. Checkout Page
**GET** `/checkout/`

**Description:** Display checkout page with address selection

**Authentication:** Required

**Response:** HTML Template
- Cart items
- User's saved addresses
- Shipping methods
- Price summary

**Example:**
```
GET /checkout/
```

**Status Codes:**
- `200` - Success
- `302` - Redirect to login if not authenticated
- `404` - Cart not found

---

### 2. Save Checkout Data
**POST** `/save-checkout-data/`

**Description:** Save checkout selections to session before payment

**Authentication:** Required

**Request Body:**
```json
{
    "shipping_address_id": 1,
    "billing_address_id": 1,
    "shipping_method": "Standard Delivery",
    "shipping_cost": 50,
    "special_instructions": "Please ring the doorbell twice"
}
```

**Response:**
```json
{
    "status": "success",
    "redirect_url": "/payment/"
}
```

**Errors:**
```json
{
    "status": "error",
    "message": "Invalid address"
}
```

**Status Codes:**
- `200` - Session saved successfully
- `400` - Invalid request
- `401` - Not authenticated

---

### 3. Payment Page
**GET** `/payment/`

**Description:** Display payment page with method selection

**Authentication:** Required

**Response:** HTML Template
- Order review
- Payment method options
- Card input form
- Order summary
- Security information

**Example:**
```
GET /payment/
```

**Status Codes:**
- `200` - Success
- `302` - Redirect if no session data
- `404` - Order data not found

---

### 4. Process Payment (Core Endpoint)
**POST** `/process-payment/`

**Description:** Process payment and create order

**Authentication:** Required

**Content-Type:** application/json

**Request Body:**
```json
{
    "payment_method": "credit_card",
    "shipping_address_id": 1,
    "billing_address_id": 1,
    "card_last_four": "4242",
    "card_type": "Visa",
    "special_instructions": "Leave at door if not home"
}
```

**Response (Success):**
```json
{
    "status": "success",
    "message": "Order placed successfully",
    "order_id": "FMS202501101234",
    "redirect_url": "/order-confirmation/5/"
}
```

**Response (Error):**
```json
{
    "status": "error",
    "message": "Cart is empty"
}
```

**Payment Methods:**
- `credit_card` - Credit Card
- `debit_card` - Debit Card
- `upi` - UPI Payment
- `netbanking` - Net Banking
- `wallet` - Digital Wallet
- `cod` - Cash on Delivery

**Request Processing:**

1. ✅ Validate user authentication
2. ✅ Verify cart not empty
3. ✅ Get cart items
4. ✅ Create Order record
5. ✅ Create OrderItem records
6. ✅ Create Payment record
7. ✅ Clear user's cart
8. ✅ Return order confirmation

**Status Codes:**
- `200` - Order created successfully
- `400` - Invalid request/cart empty
- `401` - Not authenticated
- `500` - Server error

**Error Messages:**
```
"Please log in"
"Cart is empty"
"Invalid address"
"Payment method not supported"
```

---

### 5. Order Confirmation
**GET** `/order-confirmation/<order_id>/`

**Description:** Display order confirmation details

**Authentication:** Required (owner only)

**Path Parameters:**
- `order_id` (integer) - Order record ID

**Response:** HTML Template
- Order details
- Order items
- Shipping address
- Billing address
- Payment information
- Price breakdown
- Tracking info

**Example:**
```
GET /order-confirmation/5/
```

**Status Codes:**
- `200` - Success
- `404` - Order not found
- `403` - Not authorized to view order

---

### 6. Add New Address
**POST** `/add-address/`

**Description:** Create new address for user (AJAX)

**Authentication:** Required

**Content-Type:** application/x-www-form-urlencoded or multipart/form-data

**Request Parameters:**
```
POST /add-address/
address_type=shipping
full_name=John Doe
phone=9876543210
street=123 Main Street, Apt 4B
city=Mumbai
state=Maharashtra
postal_code=400001
country=India
```

**Response (Success):**
```json
{
    "status": "success",
    "address_id": 15,
    "message": "Address added successfully"
}
```

**Response (Error):**
```json
{
    "status": "error",
    "message": "Full name is required"
}
```

**Required Fields:**
- `full_name` - Full name (max 150 chars)
- `phone` - Phone number (max 20 chars)
- `street` - Street address (max 255 chars)
- `city` - City/District (max 100 chars)
- `state` - State/Province (max 100 chars)
- `postal_code` - Postal code (max 20 chars)

**Optional Fields:**
- `address_type` - 'shipping' or 'billing' (default: 'shipping')
- `country` - Country name (default: 'India')

**Validation:**
- All required fields must be provided
- Phone must be numeric
- Postal code must be 6 digits (for India)

**Status Codes:**
- `200` - Address created
- `400` - Validation error
- `401` - Not authenticated

---

## Data Models

### Order Model
```
{
    "id": 5,
    "order_id": "FMS202501101234",
    "user_id": 1,
    "shipping_address_id": 3,
    "billing_address_id": 3,
    "shipping_method": "Standard Delivery",
    "shipping_cost": 50.00,
    "subtotal": 2500.00,
    "tax": 450.00,
    "total_amount": 3000.00,
    "status": "confirmed",
    "payment_status": "completed",
    "notes": "Special instructions here",
    "created_at": "2025-01-10T14:30:00Z",
    "updated_at": "2025-01-10T14:35:00Z",
    "estimated_delivery": "2025-01-15"
}
```

**Status Values:**
- `pending` - Order created, awaiting confirmation
- `confirmed` - Payment received
- `shipped` - Package dispatched
- `delivered` - Delivered to customer
- `cancelled` - Order cancelled
- `returned` - Product returned by customer

**Payment Status Values:**
- `pending` - Awaiting payment (COD)
- `completed` - Payment received
- `failed` - Payment failed
- `refunded` - Refunded to customer

### Address Model
```
{
    "id": 3,
    "user_id": 1,
    "address_type": "shipping",
    "full_name": "John Doe",
    "phone": "9876543210",
    "street": "123 Main Street, Apt 4B",
    "city": "Mumbai",
    "state": "Maharashtra",
    "postal_code": "400001",
    "country": "India",
    "is_default": true,
    "created_at": "2025-01-10T10:00:00Z",
    "updated_at": "2025-01-10T10:00:00Z"
}
```

### Payment Model
```
{
    "id": 1,
    "order_id": 5,
    "payment_method": "credit_card",
    "amount": 3000.00,
    "status": "completed",
    "transaction_id": "TXN_ABC123DEF456",
    "card_last_four": "4242",
    "card_type": "Visa",
    "created_at": "2025-01-10T14:31:00Z",
    "updated_at": "2025-01-10T14:31:00Z"
}
```

### OrderItem Model
```
{
    "id": 1,
    "order_id": 5,
    "product_id": 12,
    "product_name": "Wireless Headphones",
    "quantity": 2,
    "price_at_purchase": 1250.00,
    "item_total": 2500.00,
    "created_at": "2025-01-10T14:30:00Z"
}
```

---

## Error Handling

### HTTP Status Codes
```
200 - OK (successful request)
201 - Created (resource created)
400 - Bad Request (invalid input)
401 - Unauthorized (not logged in)
403 - Forbidden (no permission)
404 - Not Found (resource doesn't exist)
405 - Method Not Allowed
500 - Internal Server Error
```

### Error Response Format
```json
{
    "status": "error",
    "message": "User-friendly error message",
    "code": "ERROR_CODE",
    "details": {
        "field_name": "Field-specific error"
    }
}
```

### Common Errors
```
{
    "status": "error",
    "message": "Please log in to continue",
    "code": "NOT_AUTHENTICATED"
}

{
    "status": "error",
    "message": "Your cart is empty",
    "code": "EMPTY_CART"
}

{
    "status": "error",
    "message": "Address not found",
    "code": "ADDRESS_NOT_FOUND"
}

{
    "status": "error",
    "message": "Invalid payment method",
    "code": "INVALID_PAYMENT_METHOD"
}
```

---

## Request/Response Examples

### Example 1: Complete Checkout Flow

**Step 1: Save Checkout Data**
```bash
curl -X POST http://localhost:8000/save-checkout-data/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: {csrf_token}" \
  -d '{
    "shipping_address_id": 3,
    "billing_address_id": 3,
    "shipping_method": "Standard Delivery",
    "shipping_cost": 50
  }'
```

**Response:**
```json
{
    "status": "success",
    "redirect_url": "/payment/"
}
```

**Step 2: Process Payment**
```bash
curl -X POST http://localhost:8000/process-payment/ \
  -H "Content-Type: application/json" \
  -H "X-CSRFToken: {csrf_token}" \
  -d '{
    "payment_method": "credit_card",
    "shipping_address_id": 3,
    "billing_address_id": 3,
    "card_last_four": "4242",
    "card_type": "Visa",
    "special_instructions": "Ring doorbell twice"
  }'
```

**Response:**
```json
{
    "status": "success",
    "message": "Order placed successfully",
    "order_id": "FMS202501101234",
    "redirect_url": "/order-confirmation/5/"
}
```

---

### Example 2: Add New Address

```bash
curl -X POST http://localhost:8000/add-address/ \
  -H "X-CSRFToken: {csrf_token}" \
  -d 'full_name=Jane Doe&phone=9876543210&street=456 Oak Avenue&city=Delhi&state=Delhi&postal_code=110001&country=India&address_type=billing'
```

**Response:**
```json
{
    "status": "success",
    "address_id": 16,
    "message": "Address added successfully"
}
```

---

## Rate Limiting

Currently not implemented. Add to settings.py for production:

```python
# Install: pip install djangorestframework

REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

---

## CORS Headers (for external integrations)

```python
# Install: pip install django-cors-headers

INSTALLED_APPS = [
    # ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    # ... other middleware
]

CORS_ALLOWED_ORIGINS = [
    "https://example.com",
    "https://localhost:3000",
]
```

---

## Webhook Integration (for Payment Gateways)

### Razorpay Webhook Example

```python
# Add to urls.py
path('webhook/razorpay/', views.razorpay_webhook, name='razorpay_webhook'),

# In views.py
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import hmac
import hashlib

@csrf_exempt
@require_http_methods(["POST"])
def razorpay_webhook(request):
    try:
        data = json.loads(request.body)
        
        # Verify webhook signature
        signature = request.headers.get('X-Razorpay-Signature')
        if not verify_razorpay_signature(data, signature):
            return JsonResponse({'status': 'error'}, status=401)
        
        if data['event'] == 'payment.authorized':
            order_id = data['payload']['payment']['entity']['notes']['order_id']
            order = Order.objects.get(order_id=order_id)
            order.payment_status = 'completed'
            order.status = 'confirmed'
            order.save()
            
            payment = order.payment
            payment.status = 'completed'
            payment.transaction_id = data['payload']['payment']['entity']['id']
            payment.save()
        
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

def verify_razorpay_signature(data, signature):
    # Implement signature verification
    pass
```

---

## Testing

### Unit Tests
```python
# tests.py
from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import Cart, CartItem, Product, Order, Payment

class PaymentViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_checkout_view_requires_authentication(self):
        response = self.client.get('/checkout/')
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_checkout_view_with_authentication(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/checkout/')
        self.assertEqual(response.status_code, 200)
    
    def test_process_payment(self):
        # ... test payment processing
        pass
```

---

## Performance Optimization

### Database Queries Optimization

```python
# In views.py

from django.db.models import Prefetch

def order_confirmation(request, order_id):
    order = Order.objects.select_related(
        'user',
        'shipping_address',
        'billing_address',
        'payment'
    ).prefetch_related(
        Prefetch('items', queryset=OrderItem.objects.select_related('product'))
    ).get(id=order_id, user=request.user)
    
    # ... rest of view
```

### Caching

```python
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

@cache_page(60 * 5)  # Cache for 5 minutes
def order_confirmation(request, order_id):
    # ... view code
    pass
```

---

## Versioning

For API versioning, use URL-based versioning:

```python
# urls.py
path('api/v1/process-payment/', views.process_payment, name='process_payment_v1'),
path('api/v2/process-payment/', views.process_payment_v2, name='process_payment_v2'),
```

---

## Support & Documentation

For detailed documentation, see:
- [PAYMENT_SYSTEM_DOCUMENTATION.md](./PAYMENT_SYSTEM_DOCUMENTATION.md)
- [PAYMENT_SETUP_GUIDE.md](./PAYMENT_SETUP_GUIDE.md)

For issues or questions, contact: support@flashmart.com

---

**Last Updated:** January 2025
**API Version:** 1.0
