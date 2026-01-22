from django.db import models
import datetime
import os
import random
from django.contrib.auth.models import User

def getFileName(instance,filename):
    now_time=datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    new_filename="%s%s"%(now_time,filename)
    return os.path.join('uploads/',new_filename)

class Category(models.Model):
    name=models.CharField(max_length=150,null=False,blank=False)
    
    image=models.ImageField(upload_to=getFileName,null=False,blank=False)

    description=models.TextField(max_length=500,null=False, blank=False)

    status=models.BooleanField(default=False,help_text="0-show,1-hidden")

    created=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    category=models.ForeignKey(Category,on_delete=models.CASCADE )

    name=models.CharField(max_length=150,null=False,blank=False)

    vendor=models.CharField(max_length=150,null=False,blank=False)

    prodect_image=models.ImageField(upload_to=getFileName,null=False,blank=False)

    quantity=models.IntegerField(null=False,blank=False)

    original_prize=models.FloatField(null=False,blank=False)

    selling_prize=models.FloatField(null=False,blank=False)

    description=models.TextField(max_length=500,null=False, blank=False)

    status=models.BooleanField(default=False,help_text="0-show,1-hidden")

    trending=models.BooleanField(default=False,help_text="0-default,1-trending")

    created=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    @property
    def discount_percentage(self):
        if self.original_prize > 0:
            return int(((self.original_prize - self.selling_prize) / self.original_prize) * 100)
        return 0


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart of {self.user.username}"
    
    def get_total_price(self):
        return sum(item.get_item_total() for item in self.items.all())
    
    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1, null=False, blank=False)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} (x{self.quantity})"
    
    def get_item_total(self):
        return self.product.selling_prize * self.quantity


class Address(models.Model):
    ADDRESS_TYPES = [
        ('shipping', 'Shipping Address'),
        ('billing', 'Billing Address'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    address_type = models.CharField(max_length=20, choices=ADDRESS_TYPES)
    full_name = models.CharField(max_length=150, null=False, blank=False)
    phone = models.CharField(max_length=20, null=False, blank=False)
    street = models.CharField(max_length=255, null=False, blank=False)
    city = models.CharField(max_length=100, null=False, blank=False)
    state = models.CharField(max_length=100, null=False, blank=False)
    postal_code = models.CharField(max_length=20, null=False, blank=False)
    country = models.CharField(max_length=100, default='India')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Addresses"
        ordering = ['-is_default', '-updated_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.street}, {self.city}"


class Order(models.Model):
    ORDER_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('returned', 'Returned'),
    ]
    
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    order_id = models.CharField(max_length=50, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    
    # Shipping Details
    shipping_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='shipped_orders')
    shipping_method = models.CharField(max_length=100, default='Standard Delivery')
    shipping_cost = models.FloatField(default=0)
    
    # Billing Details
    billing_address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, related_name='billed_orders', blank=True)
    
    # Order Summary
    subtotal = models.FloatField(default=0)
    tax = models.FloatField(default=0)
    total_amount = models.FloatField(default=0)
    
    # Order Status
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    
    # Order Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    estimated_delivery = models.DateField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order {self.order_id}"
    
    def save(self, *args, **kwargs):
        if not self.order_id:
            import random
            import string
            self.order_id = f"FMS{datetime.datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.IntegerField(default=1)
    price_at_purchase = models.FloatField()
    item_total = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


class Payment(models.Model):
    PAYMENT_METHODS = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('upi', 'UPI'),
        ('netbanking', 'Net Banking'),
        ('wallet', 'Digital Wallet'),
        ('cod', 'Cash on Delivery'),
    ]
    
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    amount = models.FloatField()
    status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')], default='pending')
    transaction_id = models.CharField(max_length=100, blank=True, unique=True)
    
    # Card Details (encrypted in production)
    card_last_four = models.CharField(max_length=4, blank=True)
    card_type = models.CharField(max_length=20, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Payment {self.order.order_id} - {self.get_payment_method_display()}"
