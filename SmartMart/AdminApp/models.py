from django.db import models
from django.utils import timezone
import uuid

class Admin(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    
    class Meta:
        db_table = 'tbl_admin'

    def __str__(self):
        return self.name
    
    
    
class District(models.Model):
    district_name = models.CharField(max_length=100, unique=True)
    
    class Meta:
        db_table = 'tbl_district'

    def __str__(self):
        return self.district_name


class Place(models.Model):
    place_name = models.CharField(max_length=100)
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='places')
    
    class Meta:
        db_table = 'tbl_place'

    def __str__(self):
        return self.place_name
  
    
# -------------------------------
# Historical Data (From CSV)
# -------------------------------
class SmartMartEcommerceSales20242025(models.Model):
    order_date = models.DateField(db_column='Order Date')                        
    customer_name = models.CharField(max_length=100, db_column='Customer Name')   
    category = models.CharField(max_length=100, db_column='Category')             
    sub_category = models.CharField(max_length=100, db_column='Sub-Category')     
    product_name = models.CharField(max_length=255, db_column='Product Name')     
    quantity = models.IntegerField(db_column='Quantity')                          
    unit_price = models.IntegerField(db_column='Unit Price')                      
    discount = models.IntegerField(db_column='Discount')                          
    sales = models.FloatField(db_column='Sales')                                  
    profit = models.FloatField(db_column='Profit')                                
    payment_mode = models.CharField(max_length=50, db_column='Payment Mode')
    predicted_sales = models.FloatField(null=True, blank=True)

    
    class Meta:
        db_table = 'tbl_historical_sales'

    def __str__(self):
        return self.product_name
    
    

# -------------------------------
# Live Product Data (Admin Adds)
# -------------------------------
class Product(models.Model):
    category = models.CharField(max_length=100, db_column='Category')
    sub_category = models.CharField(max_length=100, db_column='Sub-Category')
    name = models.CharField(max_length=255, db_column='Product Name')
    quantity = models.IntegerField(default=0, db_column='Quantity')
    unit_price = models.IntegerField(db_column='Unit Price')

    class Meta:
        db_table = 'tbl_product'

    def __str__(self):
        return self.name
    
