from django.urls import path
from . import views

app_name = 'eCommerce'

urlpatterns = [

    path('', views.list_stores, name='stores_list'),

    path('stores/<int:pk>', views.view_store_page, name='store_detail'),

    path('change_store/<int:pk>', views.update_store,
         name='change_store'),

    path('store/<int:pk>/delete/',
         views.confirm_delete_store, name='confirm_delete_store'),

    path('add-store/', views.add_store, name='add_store'),

    path('products_list/', views.list_products, name='products_list'),

    path('product/<int:pk>/delete/',
         views.confirm_delete_product, name='confirm_delete_product'),

    path('change_price/<int:pk>',
         views.update_product, name='change_price'),

    path('add-product/<int:pk>', views.add_product, name='add_product'),

    path('reviews_list/', views.list_reviews, name='reviews_list'),

    path('add_review/<int:pk>', views.add_product_review, name='add_review'),

    path('add-to-cart/', views.add_item_to_cart, name='add_to_cart'),

    path('cart/', views.show_user_cart, name='main_cart_page'),

    path('clear-cart/', views.clear_cart, name='clear_cart'),

    path('checkout-cart/', views.checkout_cart, name='checkout_cart')
]
