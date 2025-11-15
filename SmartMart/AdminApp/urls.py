from django.urls import path
from . import views

app_name = "adminapp"


urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # manage district
    path('district/', views.district, name='district'),
    path('district/edit/<int:id>/', views.edit_district, name='edit_district'),
    path('district/delete/<int:id>/', views.delete_district, name='delete_district'),
    
    # manage place
    path('place/', views.place, name="place"),
    path('place/edit/<int:id>/', views.edit_place, name="edit_place"),
    path('place/delete/<int:id>/', views.delete_place, name="delete_place"),
    
    # Sales Control Center
    path('sales_control/', views.ecommerce_sales_list, name="ecommerce_sales_list"),
    
    # Product Management
    path('add_product/', views.add_product, name='add_product'),  
    path('edit_product/edit/<int:id>/', views.edit_product, name='edit_product'),  
    path('delete_product/delete/<int:id>/', views.delete_product, name='delete_product'), 
    
    # Search 
    path('search_product/', views.search_product, name='search_product'),  # loads HTML
    path('search_data/', views.search_data, name='search_data'),  # JSON data endpoint  
    
    # Book
    path('gotobook/', views.gotobook, name='gotobook'), 
    path('attend_survey/', views.attend_survey, name='attend_survey'),
    path('view_booking/', views.view_booking, name='view_booking'),
    
    # predict
    path('predict_product_sales/<int:product_id>/', views.predict_product_sales, name='predict_product_sales'),
    
    # Chart
    path('charts/', views.charts, name='charts'),
    
    path('my_profile/', views.my_profile, name='my_profile'),
    
    path("logout/",views.logout,name="logout"),
   
]