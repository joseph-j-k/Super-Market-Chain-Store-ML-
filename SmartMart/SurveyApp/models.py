from django.db import models
from AdminApp.models import SmartMartEcommerceSales20242025
# Create your models here.
class Survey(models.Model):
    # Connect each survey to one booking
    booking = models.OneToOneField(SmartMartEcommerceSales20242025, on_delete=models.CASCADE)
    
    # Store rating and comments
    rating = models.IntegerField()
    comments = models.TextField(blank=True, null=True)

    # Automatically store submission date
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Survey for {self.booking.customer_name} ({self.booking.product_name})"
