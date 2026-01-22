from django.contrib import admin
from .models import *

class Categoryadmin(admin.ModelAdmin):
    list_display=('name','image','description')

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'selling_prize', 'original_prize', 'quantity', 'vendor')
    search_fields = ('name', 'vendor')
    list_filter = ('category', 'status', 'trending')

class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at')
    search_fields = ('user__username',)

class CartItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'cart', 'quantity', 'added_at')
    search_fields = ('product__name', 'cart__user__username')

class AddressAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'address_type', 'city', 'is_default')
    search_fields = ('full_name', 'user__username', 'city')
    list_filter = ('address_type', 'city', 'is_default')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price_at_purchase', 'item_total')

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ('created_at', 'updated_at')

class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'user', 'total_amount', 'status', 'payment_status', 'created_at')
    search_fields = ('order_id', 'user__username')
    list_filter = ('status', 'payment_status', 'created_at')
    readonly_fields = ('order_id', 'created_at', 'updated_at')
    inlines = [OrderItemInline, PaymentInline]
    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'status', 'payment_status', 'notes')
        }),
        ('Addresses', {
            'fields': ('shipping_address', 'billing_address')
        }),
        ('Shipping', {
            'fields': ('shipping_method', 'shipping_cost', 'estimated_delivery')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax', 'total_amount')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'payment_method', 'amount', 'status', 'created_at')
    search_fields = ('order__order_id', 'transaction_id')
    list_filter = ('payment_method', 'status', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

admin.site.register(Category, Categoryadmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Cart, CartAdmin)
admin.site.register(CartItem, CartItemAdmin)
admin.site.register(Address, AddressAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
admin.site.register(Payment, PaymentAdmin)
