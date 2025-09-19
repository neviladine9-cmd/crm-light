from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from .models import Customer
from .forms import CustomerForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from django.db import IntegrityError
from .forms import ProductSelectForm
from .models import CustomerProduct
from django.contrib.auth.decorators import login_required
from django.urls import reverse  



# --- test ---
def ping(request):
    return HttpResponse("OK /crmlight/ is reachable")

# --- READ ---
def customer_list(request):
    qs = Customer.objects.all().order_by("-created_time")
    q = request.GET.get("q", "").strip()
    status  = request.GET.get("status", "").strip()
    segment = request.GET.get("segment", "").strip()
    if q:
        
        qs = qs.filter(
            Q(customer_no__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(email__icontains=q)
        )
    # Filtra opsionalë (nëse i ke si choices/CharField)
    
    if status:
        qs = qs.filter(customer_status=status)
 
    if segment:
        qs = qs.filter(segment=segment)
    # Pagination (10 per faqe)
    paginator = Paginator(qs, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    status_choices  = [("", "All statuses")]  + list(getattr(Customer, "STATUS_CHOICES", []))
    segment_choices = [("", "All segments")] + list(getattr(Customer, "SEGMENT_CHOICES", []))


    ctx = {
        "page_obj": page_obj,
        "q": q,
        "status_selected": status,
        "segment_selected": segment,
        "status_choices": status_choices,
        "segment_choices": segment_choices,
    }
    return render(request, "customers/customer_list.html", ctx)

def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return render(request, "customers/customer_detail.html", {"customer": customer})

# --- CREATE ---
def customer_create(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            # nëse ke fushë created_by dhe user-i është i loguar:
            if hasattr(obj, "created_by") and request.user.is_authenticated:
                obj.created_by = request.user
            obj.save()
            return redirect("customer_product_select", pk=obj.pk)
    else:
        form = CustomerForm()
    return render(request, "customers/customer_form.html", {"form": form, "title": "Add Customer"})

# --- UPDATE ---
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            return redirect("customer_detail", pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, "customers/customer_form.html", {"form": form, "title": "Edit Customer"})

# --- DELETE ---
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        customer.delete()
        return redirect("customer_list")
    return render(request, "customers/customer_confirm_delete.html", {"customer": customer})

@login_required
def customer_product_select(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == "POST":
        form = ProductSelectForm(request.POST)
        # ri-shto customer_number në form, thjesht për display
        form.fields["customer_number"].initial = getattr(customer, "customer_no", str(customer.pk))
        if form.is_valid():
            cp = CustomerProduct.objects.create(
                customer=customer,
                product=form.cleaned_data["product"],
                is_esim=form.cleaned_data["is_esim"],
                msisdn=form.cleaned_data.get("msisdn", ""),
                sim_number=form.cleaned_data.get("sim_number", ""),
            )
            messages.success(request, "Product u lidh me klientin.")
            # këtu mund të vazhdosh me “Next” → p.sh. tek “Order Details” ose te detaji i klientit
            product = form.cleaned_data["product"]
            return redirect("order_create", customer_id=customer.pk, product_id=cp.product.pk)
    else:
        form = ProductSelectForm()
        form.fields["customer_number"].initial = getattr(customer, "customer_no", str(customer.pk))

    context = {
        "customer": customer,
        "form": form,
    }
    return render(request, "customers/customer_product_select.html", context)

