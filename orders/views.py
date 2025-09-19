from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from customers.models import Customer
from products.models import Product
from .models import Order
from .forms import OrderForm

@login_required
def start_order_from_product(request, product_id, customer_id):
    get_object_or_404(Product, id=product_id)
    get_object_or_404(Customer, id=customer_id)
    return redirect("order_create", customer_id=customer_id, product_id=product_id)

@login_required
def order_create(request, customer_id=None, product_id=None):
    initial = {}

    if customer_id:
        initial["customer"] = customer_id

    product = None
    if product_id:
        product = Product.objects.filter(id=product_id).first()
        if product and hasattr(product, "service_type"):
            initial["service_type"] = product.service_type

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.save()
            # ➜ PAS SAVE: shko te faqja e order-it
            return redirect("order_detail", pk=order.pk)
    else:
        form = OrderForm(initial=initial)

    return render(request, "orders/order_form.html", {"form": form})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, "orders/order_detail.html", {"order": order})

def order_list(request):
    # nëse s’ke model, mund të kalosh queryset bosh
    orders = Order.objects.select_related("customer").order_by("-id")
    return render(request, "orders/order_list.html", {"orders": orders})