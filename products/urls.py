# products/urls.py
from django.urls import path
from .views import product_list_for_customer, select_product_for_customer, product_list_all

urlpatterns = [
    path("", product_list_all, name="product_list"),  # për menunë
    path("for-customer/<int:customer_id>/", product_list_for_customer,
         name="product_list_for_customer"),
    path("select/<int:customer_id>/<int:product_id>/", select_product_for_customer,
         name="select_product_for_customer"),
]
    