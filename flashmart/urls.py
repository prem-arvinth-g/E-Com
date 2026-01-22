from django.urls import path
from .import views

urlpatterns = [
    path('',views.home,name='home'),
    path('register/',views.register,name='register'),
    path('orders/',views.orders,name='orders'),
    path('cart/',views.cart,name='cart'),
    path('login/',views.login,name='login'),
    path('logout/',views.logout_page,name='logout'),
    path('profile/',views.profile,name='profile'),
    path('product/<int:product_id>/',views.product_detail,name='product_detail'),
    path('add-to-cart/<int:product_id>/',views.add_to_cart,name='add_to_cart'),
    path('remove-from-cart/<int:item_id>/',views.remove_from_cart,name='remove_from_cart'),
    path('update-cart/<int:item_id>/',views.update_cart_quantity,name='update_cart'),
    path('returns/', views.returns, name='returns'),
    path('category/<int:category_id>/', views.category_products, name='category_products'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment_page, name='payment_page'),
    path('process-payment/', views.process_payment, name='process_payment'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('save-checkout-data/', views.save_checkout_data, name='save_checkout_data'),
    path('add-address/', views.add_address, name='add_address'),
]

