from django import forms
from .models import Customer, CustomerProduct
from products.models import Product 
from django.core.validators import RegexValidator
import re
from customers.models import CustomerProduct




# ---------------------- 1) Customer (Add / Edit) ----------------------
class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "id_issue_date": forms.DateInput(attrs={"type": "date"}),
            "id_expiry_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Hiq fushat sistemike nëse ekzistojnë
        for name in ("created_by", "created_time", "updated_time"):
            self.fields.pop(name, None)

        # MSISDN: e bëjmë të detyrueshëm + pattern në HTML
        if "msisdn" in self.fields:
            self.fields["msisdn"].required = True
            self.fields["msisdn"].widget.attrs.update({
                "placeholder": "+355XXXXXXXXX",
                "pattern": r"\+355\d{9}",  # kontroll HTML5
                "title": "Formati duhet të jetë +355 ndjekur nga 9 shifra (p.sh. +355696237311)",
            })

        # Bootstrap styling
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
            elif isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

    # Validim server-side i MSISDN
    def clean_msisdn(self):
        value = (self.cleaned_data.get("msisdn") or "").strip().replace(" ", "")
        if not re.fullmatch(r"\+355\d{9}", value):
            raise forms.ValidationError(
                "MSISDN duhet të jetë në formatin +355 ndjekur nga 9 shifra (p.sh. +355696237311)."
            )
        return value


# ---------------------- 2) Product & Inventory (Step 2) ----------------------
class ProductSelectForm(forms.Form):
    """
    Hapi 2: zgjedh produktin dhe vendos MSISDN/SIM/ESIM.
    """
    customer_number = forms.CharField(
        disabled=True, required=False, label="Customer Number",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    product = forms.ModelChoiceField(
        queryset=Product.objects.all().order_by("name"),
        widget=forms.RadioSelect,
        label="Select Product",
        empty_label=None,
    )

    is_esim = forms.BooleanField(
        required=False, label="ESIM",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )

    msisdn = forms.CharField(
        required=True,
        label="Select MSISDN",
        widget=forms.TextInput(attrs={
            "placeholder": "+355XXXXXXXXX",
            "class": "form-control",
            "pattern": r"\+355\d{9}",
            "title": "Formati: +355 ndjekur nga 9 shifra (p.sh. +355696237311)",
        })
    )

    sim_number = forms.CharField(
        required=False,  # do të kërkohet në clean() nëse nuk është eSIM
        label="Enter SIM (ICCID)",
        widget=forms.TextInput(attrs={
            "placeholder": "p.sh. 89355012301130294358",
            "class": "form-control",
            "pattern": r"89\d{18}",  # 89 + 18 shifra = 20 gjithsej
            "title": "ICCID duhet të fillojë me 89 dhe të ketë 20 shifra (p.sh. 89355012301130294358)",
        })
    )

    def clean(self):
        cleaned = super().clean()

        # Normalizim i lehtë (hiq hapësirat)
        msisdn = (cleaned.get("msisdn") or "").strip().replace(" ", "")
        sim    = (cleaned.get("sim_number") or "").strip().replace(" ", "")
        is_esim = bool(cleaned.get("is_esim"))

        # --- MSISDN: +355 + 9 shifra (detyrueshëm) ---
        if not re.fullmatch(r"\+355\d{9}", msisdn):
            self.add_error(
                "msisdn",
                "MSISDN duhet të jetë në formatin +355 ndjekur nga 9 shifra (p.sh. +355696237311)."
            )
        else:
            cleaned["msisdn"] = msisdn

        # --- SIM (ICCID): 89 + 18 shifra (20 gjithsej) ---
        if not is_esim:
            # i detyrueshëm kur nuk është eSIM
            if not re.fullmatch(r"89\d{18}", sim):
                self.add_error(
                    "sim_number",
                    "Enter SIM (ICCID) nëse nuk është eSIM. Duhet të fillojë me 89 dhe të ketë 20 shifra (p.sh. 89355012301130294358)."
                )
            else:
                cleaned["sim_number"] = sim
        else:
            # eSIM: jo i detyrueshëm, por nëse e vendoset, validohet
            if sim and not re.fullmatch(r"89\d{18}", sim):
                self.add_error(
                    "sim_number",
                    "Nëse e vendos, ICCID duhet të fillojë me 89 dhe të ketë 20 shifra (p.sh. 89355012301130294358)."
                )
            else:
                cleaned["sim_number"] = sim

        # --- Kontroll unikiteti në DB (miqësor para constraint-it të DB) ---
        if msisdn and CustomerProduct.objects.filter(msisdn=msisdn).exists():
            self.add_error("msisdn", "Ky MSISDN është përdorur tashmë.")
        if sim and CustomerProduct.objects.filter(sim_number=sim).exists():
            self.add_error("sim_number", "Ky SIM (ICCID) është përdorur tashmë.")

        return cleaned


# ---------------------- 3) (Opsionale) CRUD me ModelForm ----------------------
class CustomerProductCreateForm(forms.ModelForm):
    """ModelForm nëse do CRUD direkt për CustomerProduct."""
    class Meta:
        model = CustomerProduct
        fields = ["product", "is_esim", "msisdn", "sim_number"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "is_esim": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "msisdn": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "+355XXXXXXXXX",
                "pattern": r"\+355\d{9}",
                "title": "Formati: +355 ndjekur nga 9 shifra (p.sh. +355696237311)",
            }),
            "sim_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "p.sh. 89355012301130294358",
                "pattern": r"89\d{18}",
                "title": "ICCID duhet të fillojë me 89 dhe të ketë 20 shifra (p.sh. 89355012301130294358)",
            }),
        }
