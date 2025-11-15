from django.db import models
from AdminApp.models import Place

# Create your models here.
class Register(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    contact = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    place = models.ForeignKey(Place, on_delete=models.CASCADE, related_name='places')
    address = models.CharField(max_length=100)
    password = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='user/photo/', blank=True, null=True)
    
    class Meta:
        db_table = 'tbl_registration'
    
    def __str__(self):
        return self.username
    
    
    