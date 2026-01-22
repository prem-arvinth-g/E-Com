# FlashMart Payment System Documentation

## Overview
A complete, professional e-commerce payment system built with Django, inspired by Amazon's checkout experience. It includes order management, address handling, multiple payment methods, and secure checkout flow.

---

## Features

### 1. **Shopping Cart Management**
- Add/remove products
- Update quantities
- Real-time price calculations
- Cart persistence per user

### 2. **Checkout Page** (`/checkout/`)
- **Multi-step checkout process**
  - Step 1: Checkout (Select Shipping Address)
  - Step 2: Delivery (Select Shipping Method)
  - Step 3: Payment

- **Address Management**
  - Save multiple addresses
  - Set default address
  - Add new addresses during checkout
  - Shipping and billing address options

- **Shipping Methods**
  - Standard Delivery: Free (5-7 days) for orders ≥ ₹500
  - Express Delivery: ₹100 (2-3 days)
  - Same-Day Delivery: ₹200 (24 hours)

### 3. **Payment Page** (`/payment/`)
- **Multiple Payment Methods**
  - Credit Card
  - Debit Card
  - UPI
  - Net Banking
  - Digital Wallet
  - Cash on Delivery

- **Security Features**
  - SSL encryption indicators
  - PCI DSS compliance badges
  - Secure card input validation
  - Card detail masking

- **Order Review**
  - Product details review
  - Price breakdown (Subtotal, Tax, Shipping)
  - Estimated delivery information
  - 30-day money-back guarantee

### 4. **Order Confirmation** (`/order-confirmation/<order_id>/`)
- Order number and details
- Delivery address display
- Billing address display
- Payment method and status
- Order items breakdown
- Price summary
- Shipping tracking info

---

## Database Models

### 1. **Address Model**
```python
class Address(models.Model):
    user = ForeignKey(User)
    address_type = CharField('shipping' or 'billing')
    full_name = CharField
    phone = CharField
    street = CharField
    city = CharField
    state = CharField
    postal_code = CharField
    country = CharField (default: 'India')
    is_default = BooleanField
    created_at = DateTimeField
    updated_at = DateTimeField
```

### 2. **Order Model**
```python
class Order(models.Model):
    order_id = CharField (unique, auto-generated)
    user = ForeignKey(User)
    shipping_address = ForeignKey(Address)
    billing_address = ForeignKey(Address)
    shipping_method = CharField
    shipping_cost = FloatField
    subtotal = FloatField
    tax = FloatField (GST 18%)
    total_amount = FloatField
    status = CharField (pending/confirmed/shipped/delivered/cancelled/returned)
    payment_status = CharField (pending/completed/failed/refunded)
    notes = TextField (special instructions)
    created_at = DateTimeField
    updated_at = DateTimeField
    estimated_delivery = DateField
```

### 3. **OrderItem Model**
```python
class OrderItem(models.Model):
    order = ForeignKey(Order)
    product = ForeignKey(Product)
    quantity = IntegerField
    price_at_purchase = FloatField (fixed price at order time)
    item_total = FloatField
    created_at = DateTimeField
```

### 4. **Payment Model**
```python
class Payment(models.Model):
    order = OneToOneField(Order)
    payment_method = CharField (credit_card/debit_card/upi/netbanking/wallet/cod)
    amount = FloatField
    status = CharField (pending/completed/failed)
    transaction_id = CharField
    card_last_four = CharField (masked)
    card_type = CharField
    created_at = DateTimeField
    updated_at = DateTimeField
```

---

## URL Routes

| Route | Method | View | Purpose |
|-------|--------|------|---------|
| `/checkout/` | GET | `checkout` | Display checkout page |
| `/payment/` | GET | `payment_page` | Display payment page |
| `/process-payment/` | POST | `process_payment` | Process payment & create order |
| `/order-confirmation/<id>/` | GET | `order_confirmation` | Display order confirmation |
| `/save-checkout-data/` | POST | `save_checkout_data` | Save checkout data to session |
| `/add-address/` | POST | `add_address` | Add new address via AJAX |

---

## Views Implementation

### 1. **checkout() View**
- Verifies user authentication
- Checks if cart is not empty
- Retrieves user's shipping addresses
- Calculates subtotal, tax, and shipping cost
- Renders checkout template

### 2. **payment_page() View**
- Retrieves order data from session
- Gets shipping and billing addresses
- Calculates final totals
- Renders payment template with payment methods

### 3. **process_payment() View (AJAX)
- Validates request (POST, authenticated user)
- Retrieves cart items
- Creates Order record with auto-generated order_id
- Creates OrderItem records for each cart item
- Creates Payment record
- Clears cart after successful order
- Returns JSON with order_id and redirect URL

**NOTE:** In production, integrate with actual payment gateway APIs (Razorpay, Stripe, etc.)

### 4. **order_confirmation() View**
- Verifies user owns the order
- Retrieves order, items, and payment details
- Renders confirmation template

### 5. **save_checkout_data() View (AJAX)
- Stores checkout data in session
- Returns redirect URL to payment page

### 6. **add_address() View (AJAX)
- Validates address fields
- Creates Address record
- Returns JSON response with address ID

---

## Frontend Features

### JavaScript Functionality

1. **Payment Method Selection**
   - Shows/hides card details form based on selection
   - Validates card information
   - Formats card number (groups of 4)
   - Formats expiry date (MM/YY)
   - Validates CVV (numeric only)

2. **Address Management**
   - Toggle add address form
   - Validate required fields
   - Add address via AJAX
   - Select billing address option

3. **Order Submission**
   - Validates payment method selection
   - Validates card details if card payment
   - Submits order via AJAX
   - Shows loading state
   - Redirects to confirmation page

4. **Shipping Methods**
   - Dynamic price calculation
   - Real-time total update
   - Display free shipping threshold

---

## Pricing Calculation

### Tax (GST)
- **18% GST** applied on subtotal
- Formula: `tax = subtotal × 0.18`

### Shipping Cost
- **Free shipping** for orders ≥ ₹500 (Standard)
- **₹50** for orders < ₹500 (Standard)
- **₹100** for Express (2-3 days)
- **₹200** for Same-Day Delivery

### Total Amount
```
total = subtotal + tax + shipping_cost
```

---

## Session Management

### Order Data in Session
```python
request.session['order_data'] = {
    'shipping_address_id': int,
    'billing_address_id': int,
    'shipping_method': str,
    'shipping_cost': float,
    'special_instructions': str,
}
```

---

## Order ID Generation

**Format:** `FMS{YYYYMMDD}{4-digit-random}`

Example: `FMS202501101234`

```python
def save(self, *args, **kwargs):
    if not self.order_id:
        self.order_id = f"FMS{datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"
    super().save(*args, **kwargs)
```

---

## Templates

### 1. **checkout.html**
- Progress indicator (Step 1/3)
- Shipping address selection
- Add new address form
- Shipping method selection
- Order summary sidebar
- Trust badges

### 2. **payment.html**
- Progress indicator (Step 3/3)
- Delivery address review
- Order review (items list)
- Payment method selection (6 options)
- Card details form (dynamic)
- Billing address selection
- Special instructions textarea
- Order summary with totals
- Security badges
- Money-back guarantee

### 3. **order_confirmation.html**
- Success message with checkmark
- Order details grid
- "What Happens Next" section
- Shipping address display
- Billing address display
- Payment information
- Order items breakdown
- Price summary
- Action buttons (View Orders, Continue Shopping)
- Support contact information

---

## Integration Points for Payment Gateways

### Razorpay Integration Example

```python
# In process_payment view, before saving Payment:

import razorpay

client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

razorpay_order = client.order.create({
    'amount': int(total * 100),  # Amount in paisa
    'currency': 'INR',
    'payment_capture': '1'  # Auto-capture
})

payment.transaction_id = razorpay_order['id']
payment.save()
```

### Stripe Integration Example

```python
import stripe

stripe.api_key = STRIPE_SECRET_KEY

intent = stripe.PaymentIntent.create(
    amount=int(total * 100),  # Amount in cents
    currency='inr',
    metadata={'order_id': order.order_id}
)

payment.transaction_id = intent.id
payment.save()
```

---

## Security Considerations

1. **CSRF Protection**
   - All forms include `{% csrf_token %}`
   - CSRF token sent with AJAX requests

2. **User Authentication**
   - All payment views require `@login_required` or equivalent
   - Order access restricted to order owner

3. **Card Data**
   - Never store full card numbers in production
   - Store only last 4 digits
   - Use tokenization from payment gateways
   - Implement PCI DSS compliance

4. **HTTPS/SSL**
   - All payment pages must use HTTPS
   - Security badges displayed

5. **Input Validation**
   - Server-side validation for all inputs
   - Card details validated before submission
   - Address fields required and validated

---

## Admin Interface Features

Customized Django admin with:

1. **Order Admin**
   - Inline OrderItem display
   - Inline Payment display
   - Custom fieldsets
   - Search by order_id, username
   - Filter by status, payment_status, date

2. **Payment Admin**
   - List display of key fields
   - Search by order_id, transaction_id
   - Filter by payment_method, status

3. **Address Admin**
   - List display with user and address type
   - Search and filters

---

## Testing Checklist

- [ ] Add product to cart
- [ ] View cart and update quantities
- [ ] Navigate to checkout
- [ ] Add new shipping address
- [ ] Select shipping method
- [ ] Verify price calculations
- [ ] Navigate to payment page
- [ ] Select payment method
- [ ] Enter card details (if card payment)
- [ ] Submit order
- [ ] View order confirmation
- [ ] Check order in admin panel
- [ ] Verify address saved to user account
- [ ] Verify order_id format
- [ ] Test COD payment flow
- [ ] Test different shipping methods
- [ ] Test form validations
- [ ] Test AJAX calls
- [ ] Test session data handling

---

## Future Enhancements

1. **Payment Gateway Integration**
   - Razorpay/Stripe/PayU integration
   - Real-time payment verification
   - Webhook handling for payment updates

2. **Order Tracking**
   - Real-time tracking updates
   - SMS/Email notifications
   - Delivery updates

3. **Inventory Management**
   - Stock deduction on order
   - Low stock alerts
   - Backorder handling

4. **Returns & Refunds**
   - Return management system
   - Refund processing
   - Return tracking

5. **Email Notifications**
   - Order confirmation email
   - Payment receipt
   - Shipping notification
   - Delivery confirmation

6. **Analytics**
   - Sales reports
   - Payment success rate
   - Order metrics
   - Revenue tracking

7. **Coupons & Discounts**
   - Coupon code system
   - Promotional codes
   - Discount application

8. **Multi-language Support**
   - Regional language support
   - Currency selection
   - Localization

---

## Troubleshooting

### Issue: "Your cart is empty" error
**Solution:** Ensure user is logged in and has items in cart before checkout

### Issue: Cart clears unexpectedly
**Solution:** Check session timeout settings, ensure session middleware is enabled

### Issue: Order ID not generating
**Solution:** Verify `datetime` import in models.py, check for database errors

### Issue: Address not saving
**Solution:** Check form validation, verify CSRF token, check user authentication

### Issue: Payment method not showing
**Solution:** Ensure JavaScript is enabled, check browser console for errors

---

## Support & Contact

For integration support or custom development:
- Email: support@flashmart.com
- Phone: +91-1234567890
- Documentation: https://docs.flashmart.com

---

**Last Updated:** January 2025
**Version:** 1.0.0
