from django.urls import path
from .views import start_order_from_product, order_create, order_detail, order_list
from . import views



urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("", order_list, name="order_list"),  
    path("from-product/<int:product_id>/customer/<int:customer_id>/", start_order_from_product, name="start_order_from_product"),
   
    path("create/<int:customer_id>/<int:product_id>/",order_create, name="order_create"),
    path("<int:pk>/", order_detail, name="order_detail")
     
]


