from django.contrib import admin
from django import forms
from .models import Customer


# ---------------- Form me datepicker ----------------
class CustomerAdminForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "id_issue_date": forms.DateInput(attrs={"type": "date"}),
            "id_expiry_date": forms.DateInput(attrs={"type": "date"}),
        }


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    form = CustomerAdminForm
    empty_value_display = "-"   # boshët shfaqen si "-"

    # -------- Pamja në listë --------
    list_display = (
        "customer_no", "first_name", "last_name",
        "msisdn", "email",
        "customer_status", "segment", "customer_category",
        "nid",
        "gender", "nationality", "preferred_language", "date_of_birth",  # ⇦ kolonat e reja
        "created_by", "created_by_zone", "created_time",
    )
    ordering = ("-created_time",)
    list_per_page = 50
    date_hierarchy = "created_time"
    list_select_related = ("created_by",)

    # -------- Kërkim + Filtra --------
    search_fields = (
        "customer_no", "first_name", "last_name",
        "msisdn", "email", "nid", "id_number",
        "company_name", "company_vat",
    )
    list_filter = (
        "customer_status", "segment", "customer_category", "customer_type_segment",
        "gender", "nationality", "preferred_language",
        ("date_of_birth", admin.DateFieldListFilter),
        ("created_time", admin.DateFieldListFilter),
        "created_by__shop_zone",
    )

    # -------- Fusha read-only --------
    readonly_fields = ("created_time",)

    # -------- Seksionet në form --------
    fieldsets = (
        ("Core", {
            "fields": (
                "customer_no", "first_name", "last_name",
                "customer_status", "segment",
                "customer_category", "customer_type_segment",
                "nid",
            )
        }),
        ("Contact", {
            "fields": ("msisdn", "email", "preferred_language",
                       "communication_consent", "marketing_consent")
        }),
        ("Identity (optional)", {
            # hiq "classes":("collapse",) nëse do ta kesh gjithmonë të hapur
            "classes": ("collapse",),
            "fields": (
                "date_of_birth", "gender", "nationality",
                "id_type", "id_number", "id_issue_date", "id_expiry_date",
                "place_of_birth",
            )
        }),
        ("Address (optional)", {
            "classes": ("collapse",),
            "fields": ("address_line", "city", "postal_code",
                       "alt_contact_name", "alt_contact_phone")
        }),
        ("B2B (optional)", {
            "classes": ("collapse",),
            "fields": ("company_name", "company_vat", "contact_person")
        }),
        ("Meta", {"fields": ("created_by", "created_time", "notes")}),
    )

    # -------- Kolonë ndihmëse për zonën e krijuesit --------
    def created_by_zone(self, obj):
        if getattr(obj, "created_by", None) and hasattr(obj.created_by, "shop_zone"):
            return obj.created_by.shop_zone
        return "-"
    created_by_zone.short_description = "Shop zone"

    # -------- Vendos automatikisht created_by kur krijohet --------
    def save_model(self, request, obj, form, change):
        if not change and not getattr(obj, "created_by_id", None):
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    # -------- Kufizo dataset-in sipas zonës (jo për Admin) --------
    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related("created_by")
        user = request.user
        if getattr(user, "is_superuser", False) or getattr(user, "role", "") == "ADMIN":
            return qs
        zone = getattr(user, "shop_zone", None)
        return qs.filter(created_by__shop_zone=zone) if zone else qs.none()

    # -------- Lejet standarde --------
    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.has_perm("customers.view_customer")

    def has_add_permission(self, request):
        return request.user.is_superuser or request.user.has_perm("customers.add_customer")

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.has_perm("customers.change_customer")

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser or request.user.has_perm("customers.delete_customer")
