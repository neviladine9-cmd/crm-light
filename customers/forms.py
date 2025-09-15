from django import forms
from .models import Customer, Product, CustomerProduct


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

        # Bootstrap styling
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({"class": "form-check-input"})
            elif isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})


# ---------------------- 2) Product & Inventory (Step 2) ----------------------
class ProductSelectForm(forms.Form):
    """
    Form i hapit 2: zgjedh produktin dhe vendos MSISDN/SIM/ESIM.
    E shfaqim si tabelë me radio (si në CRM Lite).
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
        required=False, label="Select MSISDN",
        widget=forms.TextInput(attrs={"placeholder": "Enter MSISDN", "class": "form-control"})
    )

    sim_number = forms.CharField(
        required=False, label="Enter SIM",
        widget=forms.TextInput(attrs={"placeholder": "Enter SIM (ICCID)", "class": "form-control"})
    )

    def clean(self):
        cleaned = super().clean()

        # Nëse nuk është eSIM → kërko SIM (ICCID)
        if not cleaned.get("is_esim"):
            if not cleaned.get("sim_number"):
                self.add_error("sim_number", "Enter SIM (ICCID) nëse nuk është eSIM.")

        # Kontroll MSISDN opsional
        msisdn = (cleaned.get("msisdn") or "").strip()
        if msisdn and not msisdn.replace("+", "").isdigit():
            self.add_error("msisdn", "MSISDN duhet të përmbajë vetëm shifra (+ opsional).")

        return cleaned


class CustomerProductCreateForm(forms.ModelForm):
    """
    Nëse do të përdorësh ModelForm direkt për krijimin e lidhjes Customer-Product.
    (Aktualisht ne po përdorim ProductSelectForm; kjo është e dobishme për CRUD nga admin ose ekrane të tjera.)
    """
    class Meta:
        model = CustomerProduct
        fields = ["product", "is_esim", "msisdn", "sim_number"]

        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "is_esim": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "msisdn": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter MSISDN"}),
            "sim_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter SIM (ICCID)"}),
        }
