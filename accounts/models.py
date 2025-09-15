from django.contrib.auth.models import AbstractUser, UserManager as DjangoUserManager
from django.db import models

class UserManager(DjangoUserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", self.model.Roles.ADMIN)  # superuser => ADMIN
        return super().create_superuser(username, email, password, **extra_fields)

class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        SHOP_MANAGER = "SHOP_MANAGER", "Shop Manager"
        SHOP_STAFF = "SHOP_STAFF", "Shop Staff"
        ACCOUNTING = "ACCOUNTING", "Accounting"

    class ShopZone(models.TextChoices):
        TR_NORTH = "TR-North", "Tirane North"
        TR_SOUTH = "TR-South", "Tirane South"
        DR_CENTER = "DR-Center", "Durres Center"
        SHK_WEST = "SHK-West", "Shkoder West"
        VL_CENTER = "VL-Center", "Vlore Center"
        EL_EAST = "EL-East", "Elbasan East"
        KO_CENTER = "KO-Center", "Korce Center"
        FR_NORTH = "FR-North", "Fier North"
        GJ_SOUTH = "GJ-South", "Gjirokaster South"
        BR_CENTER = "BR-Center", "Berat Center"

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.SHOP_STAFF)
    shop_zone = models.CharField(max_length=20, choices=ShopZone.choices, blank=True, null=True)

    objects = UserManager()
