from django.core.management.base import BaseCommand
from customers.models import Product

class Command(BaseCommand):
    help = "Adds sample products to the database"

    def handle(self, *args, **options):
        products = [
            dict(name="One Tourist Pro BPO",  code="PRO100006258", version=1,
                 description="40 GB Internet, 1,000 National Minutes, 1,000 National SMS, 21 Days",
                 price_all=2600),
            dict(name="One Tourist Ultra BPO", code="PRO100006259", version=1,
                 description="100 GB Internet, 4,000 National Minutes, 3,000 National SMS, 21 Days",
                 price_all=2900),
            dict(name="One Tourist TeraPower BPO", code="PRO100006260", version=1,
                 description="1,000 GB Internet, 21 Days",
                 price_all=3200),
        ]
        for p in products:
            Product.objects.update_or_create(code=p["code"], defaults=p)
        self.stdout.write(self.style.SUCCESS("✅ Products inserted!"))
