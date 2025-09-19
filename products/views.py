# products/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product
from customers.models import Customer
from customers.forms import ProductSelectForm 

@login_required
def product_list_for_customer(request, customer_id):
    """Tregon të gjithë produktet për një customer të caktuar."""
    customer = get_object_or_404(Customer, pk=customer_id)
    products = Product.objects.all()
    return render(request, "products/product_list.html",
                  {"customer": customer, "products": products})

@login_required
def select_product_for_customer(request, customer_id, product_id):
    """
    Kur klikon 'Zgjidh', NUK kthehemi te customer.
    Ridrejto direkt te krijimi i Order-it me të dy ID-të.
    """
    # verifikime minimale
    get_object_or_404(Customer, pk=customer_id)
    get_object_or_404(Product, pk=product_id)
    # shko te forma Create Order (orders.views.order_create)
    return redirect("order_create", customer_id=customer_id, product_id=product_id)

def product_list_all(request):
    products = Product.objects.all().order_by("name")  # ← të gjitha nga DB
    return render(request, "products/products_all.html", {"products": products})
