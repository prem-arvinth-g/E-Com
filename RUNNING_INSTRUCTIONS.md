# FlashMart Payment System - Running Instructions

## 🎯 Quick Start (2 Minutes)

### 1. Activate Virtual Environment
```bash
# Windows
cd "d:\Data analytics\WEB project\E-com"
.\prem_server_env\Scripts\activate

# Mac/Linux
source prem_server_env/bin/activate
```

### 2. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Start Server
```bash
python manage.py runserver
```

### 4. Test Payment System

**Open browser:**
```
http://localhost:8000/
```

**Navigate:**
1. Login (or register)
2. Add products to cart
3. Click "Proceed to Checkout"
4. Follow the 3-step process
5. View order confirmation

---

## 🔍 Detailed Testing Guide

### Step 1: Add Products to Cart
```
URL: http://localhost:8000/
1. Browse products
2. Click "Add to Cart"
3. Select quantity
4. Click "Add to Cart" button
```

### Step 2: View Cart
```
URL: http://localhost:8000/cart/
1. Review items
2. Update quantities if needed
3. See price breakdown
4. Click "Proceed to Checkout"
```

### Step 3: Checkout (Select Address & Shipping)
```
URL: http://localhost:8000/checkout/
1. Select or add shipping address
2. Fill address form if adding new:
   - Full Name: John Doe
   - Phone: 9876543210
   - Street: 123 Main Street
   - City: Mumbai
   - State: Maharashtra
   - Postal Code: 400001
3. Click "Save Address"
4. Select shipping method:
   - Standard Delivery (Free/₹50)
   - Express Delivery (₹100)
   - Same-Day Delivery (₹200)
5. Review price summary
6. Click "Continue to Payment"
```

### Step 4: Payment (Select Method & Confirm)
```
URL: http://localhost:8000/payment/
1. Review delivery address
2. Review order items
3. Select payment method:
   - Credit Card
   - Debit Card
   - UPI
   - Net Banking
   - Wallet
   - Cash on Delivery
4. If card payment:
   - Cardholder Name: John Doe
   - Card Number: 4242 4242 4242 4242
   - Expiry: 12/25
   - CVV: 123
5. Optional: Add special instructions
6. Review order summary
7. Click "Place Order Securely"
```

### Step 5: Order Confirmation
```
URL: http://localhost:8000/order-confirmation/<id>/
1. View success message
2. Check order details:
   - Order ID: FMS202501101234
   - Total amount
   - Delivery address
   - Payment status
3. View order items
4. Check "What Happens Next"
5. Click "View My Orders" or "Continue Shopping"
```

### Step 6: Admin Verification
```
URL: http://localhost:8000/admin/
Login: superuser credentials
1. Go to "Orders"
2. Find your order by order_id
3. Click to view details:
   - Order information
   - Order items (inline)
   - Payment details (inline)
   - Shipping address
   - Billing address
4. Check status and payment_status
```

---

## 🧪 Test Cases

### Test Case 1: Standard Delivery (Free)
**Scenario:** Order ≥ ₹500, standard shipping
```
1. Add products totaling > ₹500
2. Checkout
3. Select standard delivery
4. Verify shipping cost = 0 (FREE)
5. Verify total = subtotal + tax
6. Complete order
7. Check confirmation
```

### Test Case 2: Standard Delivery (₹50 charge)
**Scenario:** Order < ₹500, standard shipping
```
1. Add products totaling < ₹500
2. Checkout
3. Select standard delivery
4. Verify shipping cost = ₹50
5. Verify total = subtotal + tax + 50
6. Complete order
7. Check confirmation
```

### Test Case 3: Express Delivery
**Scenario:** Express delivery selected
```
1. Add any products
2. Checkout
3. Select express delivery
4. Verify shipping cost = ₹100
5. Verify total = subtotal + tax + 100
6. Complete order
```

### Test Case 4: Same-Day Delivery
**Scenario:** Same-day delivery selected
```
1. Add any products
2. Checkout
3. Select same-day delivery
4. Verify shipping cost = ₹200
5. Verify total = subtotal + tax + 200
6. Complete order
```

### Test Case 5: Add New Address
**Scenario:** Add address during checkout
```
1. Go to checkout
2. Click "Add New Address"
3. Fill all fields
4. Click "Save Address"
5. Address should appear in list
6. Select it
7. Continue checkout
```

### Test Case 6: Credit Card Payment
**Scenario:** Pay with credit card
```
1. Select Credit Card method
2. Card details form appears
3. Fill:
   - Name: John Doe
   - Card: 4242 4242 4242 4242
   - Expiry: 12/25
   - CVV: 123
4. Check "Save for future"
5. Click "Place Order"
6. Verify success
```

### Test Case 7: Cash on Delivery
**Scenario:** COD payment
```
1. Select COD method
2. Card form disappears
3. No card details needed
4. Click "Place Order"
5. Order status = pending
6. Payment status = pending
7. Verify in admin
```

### Test Case 8: Tax Calculation
**Scenario:** Verify 18% GST calculation
```
1. Add products with total ₹1000
2. Calculate: tax = 1000 × 0.18 = ₹180
3. Checkout
4. Verify tax shows ₹180
5. Verify total = 1000 + 180 + shipping
```

### Test Case 9: Billing Address Different
**Scenario:** Use different billing address
```
1. Checkout
2. Select shipping address
3. Click "Use different address"
4. Select billing address
5. Continue to payment
6. Verify both addresses in confirmation
```

### Test Case 10: Order ID Generation
**Scenario:** Verify unique order IDs
```
1. Create order 1
2. Check order ID format: FMS202501101234
3. Create order 2
4. Check second order has different ID
5. Verify dates match current date
6. Verify random part (last 4 digits)
```

---

## 🔧 Troubleshooting

### Issue: "Please log in" message
**Solution:**
```
1. Go to http://localhost:8000/login/
2. Register or login
3. Try checkout again
```

### Issue: Checkout button not visible
**Solution:**
```
1. Verify cart.html was updated
2. Check if products in cart
3. Refresh page
```

### Issue: Address not saving
**Solution:**
```
1. Check browser console for errors
2. Verify CSRF token in form
3. Check all required fields filled
4. Try adding address via form again
```

### Issue: Order not created
**Solution:**
```
1. Check Django logs
2. Verify cart has items
3. Check payment method selected
4. Verify addresses exist
5. Check browser console for JS errors
```

### Issue: Prices not calculating
**Solution:**
```
1. Verify cart items have prices
2. Check template context variables
3. Verify shipping method calculation logic
4. Check tax rate (should be 0.18)
```

### Issue: Migration errors
**Solution:**
```bash
# Try these commands in order
python manage.py migrate --fake-initial
python manage.py makemigrations flashmart
python manage.py migrate flashmart
python manage.py showmigrations
```

### Issue: Admin not showing orders
**Solution:**
```
1. Check if migration ran: python manage.py showmigrations
2. Verify admin.py registration
3. Check if order was created (check database)
4. Clear browser cache and refresh
```

---

## 📊 Database Verification

### Check if Tables Created
```bash
python manage.py dbshell
# SQLite prompt:
.tables
# Should show: flashmart_address, flashmart_order, flashmart_orderitem, flashmart_payment
```

### Verify Order Created
```bash
python manage.py shell
>>> from flashmart.models import Order
>>> Order.objects.all()
# Should show your order with order_id
```

### Check Addresses
```bash
python manage.py shell
>>> from flashmart.models import Address
>>> Address.objects.filter(user_id=1)  # Replace 1 with your user ID
```

---

## 🎬 Demo Walkthrough (5 Minutes)

### Preparation
```
1. Activate venv
2. python manage.py runserver
3. Open http://localhost:8000
```

### Live Demo
```
Step 1 (2 min): Add products to cart
  - Browse to category
  - Add 2-3 products
  - Show price breakdown

Step 2 (2 min): Complete checkout
  - Click "Proceed to Checkout"
  - Add new address (show form validation)
  - Select shipping method
  - Show price calculation
  - Click "Continue to Payment"

Step 3 (1 min): Complete payment
  - Select payment method
  - Show card form (if card selected)
  - Click "Place Order"
  - Show confirmation page
  - Show order ID

Bonus (1 min): Admin verification
  - Go to /admin/
  - Login
  - Show order in Orders section
  - Show order items inline
  - Show payment details
```

---

## 📱 Testing on Mobile

### Using Django Development Server
```bash
# Allow all hosts (for testing only!)
# In settings.py, temporarily set:
ALLOWED_HOSTS = ['*']

# Start server
python manage.py runserver 0.0.0.0:8000

# Access from mobile on same network:
http://<your-computer-ip>:8000
```

### What to Test on Mobile
- [ ] Responsive layout (single column on mobile)
- [ ] Button sizes (tap-friendly)
- [ ] Form inputs (keyboard interaction)
- [ ] Scrolling
- [ ] Payment methods grid layout
- [ ] Order summary visibility

---

## 📈 Performance Testing

### Test Load Time
```bash
# Use Django Debug Toolbar
pip install django-debug-toolbar

# In settings.py
INSTALLED_APPS = [
    # ...
    'debug_toolbar',
]

MIDDLEWARE = [
    # ...
    'debug_toolbar.middleware.DebugToolbarMiddleware',
]

INTERNAL_IPS = ['127.0.0.1']
```

### Check Database Queries
```bash
python manage.py shell
>>> from django.test import TestCase
>>> # View SQL queries with settings.DEBUG = True
```

---

## 🔐 Security Testing

### CSRF Protection Test
```
1. Disable CSRF in settings temporarily
2. Try submitting form
3. Should fail
4. Re-enable CSRF
5. Should work
```

### Authentication Test
```
1. Logout
2. Try accessing /checkout/
3. Should redirect to login
4. Try /payment/
5. Should redirect to login
6. Login
7. Should be able to access
```

### Validation Test
```
1. Try empty card number
2. Try invalid expiry date
3. Try invalid CVV
4. Try empty address fields
5. All should show validation errors
```

---

## 📊 Sample Data

### Test Products (for reference)
```
Product 1: Wireless Headphones - ₹1,500
Product 2: USB Cable - ₹500
Product 3: Phone Case - ₹300
Product 4: Screen Protector - ₹200

Total: ₹2,500
Tax (18%): ₹450
Shipping: ₹50 or ₹100 or ₹200
Final: ₹3,000+ (depends on shipping)
```

### Test Addresses
```
Address 1:
Name: John Doe
Phone: 9876543210
Street: 123 Main Street
City: Mumbai
State: Maharashtra
Postal: 400001

Address 2:
Name: Jane Smith
Phone: 9876543211
Street: 456 Oak Avenue
City: Delhi
State: Delhi
Postal: 110001
```

---

## ✅ Pre-Launch Checklist

- [ ] Virtual environment activated
- [ ] Migrations applied
- [ ] Server running without errors
- [ ] Homepage loads
- [ ] Products display correctly
- [ ] Cart functionality works
- [ ] Checkout page displays
- [ ] Address form validation works
- [ ] Shipping methods calculate prices
- [ ] Payment page displays
- [ ] Payment methods shown
- [ ] Order confirmation appears
- [ ] Admin shows order
- [ ] Order ID formatted correctly
- [ ] No console errors
- [ ] Mobile view works
- [ ] All features tested

---

## 🚀 Next Steps

1. ✅ Follow this guide to test
2. ✅ Verify all features work
3. ✅ Test edge cases
4. ✅ Get feedback
5. ✅ Customize as needed
6. ✅ Integrate payment gateway
7. ✅ Deploy to production

---

## 📞 Need Help?

If you encounter issues:

1. **Check the logs:**
   ```bash
   # Django terminal output
   # Browser console (F12)
   # Admin panel errors
   ```

2. **Review documentation:**
   - IMPLEMENTATION_SUMMARY.md
   - PAYMENT_SYSTEM_DOCUMENTATION.md
   - PAYMENT_SETUP_GUIDE.md

3. **Check code comments:**
   - All views have comments
   - All templates have structure comments
   - All models have docstrings

4. **Get support:**
   - support@flashmart.com
   - Check Django docs
   - Check Stack Overflow

---

**Happy Testing! 🎉**

Built with ❤️ for amazing e-commerce experiences.
