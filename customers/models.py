from django.db import models
from django.db.models import Q
from django.conf import settings

class Customer(models.Model):
    # Zgjedhjet (choices)
    STATUS_CHOICES = [
        ("Registered", "Registered"),
        ("Active", "Active"),
        ("Deactivated", "Deactivated"),
    ]
    CATEGORY_CHOICES = [
        ("Local", "Local"),
        ("Foreigner", "Foreigner"),
    ]
    SEGMENT_CHOICES = [
        ("B2C", "B2C"),
        ("B2B", "B2B"),
    ]
    TYPE_SEGMENT_CHOICES = [
        ("Residential", "Residential"),
        ("Public Sector", "Public Sector"),
    ]
    SHOP_ZONE_CHOICES = [
        ("TR-North", "TR-North"),
        ("TR-Center", "TR-Center"),
        ("TR-South", "TR-South"),
        ("BR-Center", "BR-Center"),
        ("GJ-South", "GJ-South"),
        ("FR-North", "FR-North"),
        ("KO-Center", "KO-Center"),
        ("EL-East", "EL-East"),
        ("SHK-West", "SHK-West"),
        ("DR-West", "DR-West"),
        ("VL-South", "VL-South"),
    ]

    # --- Fushat bazë (si i kishe) ---
    customer_no = models.CharField(max_length=20, unique=True)   # Nr. i klientit
    nid = models.CharField("NID/VAT", max_length=30, blank=True, null=True) # NID ose VAT
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    shop_zone = models.CharField(max_length=20, choices=SHOP_ZONE_CHOICES, blank=True, null=True)  # vendose True që të mos kërkohet me patjetër
        

    customer_type_segment = models.CharField(
        max_length=50, choices=TYPE_SEGMENT_CHOICES, blank=True, null=True
    )   # Residential/Public Sector

    customer_category = models.CharField(
        max_length=50, choices=CATEGORY_CHOICES, blank=True, null=True
    )   # Local/Foreigner

    msisdn = models.CharField(max_length=15, unique=True)        # Numr i tel.
    email = models.EmailField(blank=True, null=True)

    customer_status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default="Active"
    )   # Registered/Active/Deactivated

    created_time = models.DateTimeField(auto_now_add=True)

    segment = models.CharField(
        max_length=50, choices=SEGMENT_CHOICES, blank=True, null=True
    )   # B2C/B2B

    # Kush e krijoi (për zonën/aksesin)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="customers_created",
    )

    # --- FUSHA SHTESË për "Customer Details" (opsionale) ---
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(
        max_length=10,
        choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        blank=True, null=True,
    )
    nationality = models.CharField(max_length=80, blank=True, null=True)

    id_type = models.CharField(
        max_length=30,
        choices=[("ID", "ID"), ("Passport", "Passport"), ("DrivingLicense", "DrivingLicense")],
        blank=True, null=True,
    )
    id_number = models.CharField(max_length=50, blank=True, null=True)
    id_issue_date = models.DateField(blank=True, null=True)
    id_expiry_date = models.DateField(blank=True, null=True)
    place_of_birth = models.CharField(max_length=120, blank=True, null=True)

    # Adresë / kontakt alternativ
    address_line = models.CharField(max_length=150, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    alt_contact_name = models.CharField(max_length=120, blank=True, null=True)
    alt_contact_phone = models.CharField(max_length=20, blank=True, null=True)

    # Pëlqime komunikimi / marketing
    communication_consent = models.BooleanField(default=False)
    marketing_consent = models.BooleanField(default=False)
    preferred_language = models.CharField(
        max_length=10,
        choices=[("sq", "Albanian"), ("en", "English"), ("it", "Italian")],
        blank=True, null=True,
    )

    # Për B2B (opsionale)
    company_name = models.CharField(max_length=150, blank=True, null=True)
    company_vat = models.CharField(max_length=50, blank=True, null=True)
    contact_person = models.CharField(max_length=120, blank=True, null=True)

    # Të tjera
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.customer_no} - {self.first_name} {self.last_name}"
    
    # --- PRODUCTS ---
class Product(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30, unique=True)   # p.sh. PRO100006258
    version = models.PositiveIntegerField(default=1)
    description = models.TextField(blank=True)
    price_all = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # ALL

    def __str__(self):
        return f"{self.name} ({self.code})"


class CustomerProduct(models.Model):
    customer = models.ForeignKey("customers.Customer", on_delete=models.CASCADE, related_name="customer_products")
    product = models.ForeignKey("products.Product", on_delete=models.PROTECT)
    is_esim = models.BooleanField(default=False)
    msisdn = models.CharField(max_length=20, blank=True, null=True, db_index=True)      # p.sh. +3556...
    sim_number = models.CharField(max_length=30, blank=True, null=True, db_index=True)  # p.sh. ICCID
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
     ordering = ["-id"]   # ose sipas dëshirës
     constraints = [
        models.UniqueConstraint(
            fields=["msisdn"],
            name="uniq_msisdn_when_present",
            condition=~Q(msisdn__isnull=True) & ~Q(msisdn="")
        ),
        models.UniqueConstraint(
            fields=["sim_number"],
            name="uniq_sim_when_present",
            condition=~Q(sim_number__isnull=True) & ~Q(sim_number="")
        ),
    ]


    def __str__(self):
        return f"{self.customer} -> {self.product}"

