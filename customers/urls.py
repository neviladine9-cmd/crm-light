from django.urls import path
from . import views

urlpatterns = [
    path("ping/", views.ping, name="ping"),
    path("", views.customer_list, name="customer_list"),
    path("create/", views.customer_create, name="customer_create"),         # NEW
    path("<int:pk>/", views.customer_detail, name="customer_detail"),
    path("<int:pk>/edit/", views.customer_update, name="customer_update"),  # NEW
    path("<int:pk>/delete/", views.customer_delete, name="customer_delete"),# NEW
    path("<int:pk>/products/select/", views.customer_product_select, name="customer_product_select"),
    
]
