import requests, random
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from AdminApp.models import Product
from GuestApp.models import Register
from .models import Admin



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from .models import District, Place, SmartMartEcommerceSales20242025, Product
import requests
from django.urls import reverse
from django.conf import settings
from django.core.mail import send_mail
from .email_utils import send_survey_email
from ml_module.predictor import predict_sales
import pandas as pd
import os 
from django.db.models import Avg, Max, Min, Sum
DATASET_PATH = os.path.join("datasets", "smartmart_ecommerce_sales_2024_2025.csv")
# Load dataset once
df = pd.read_csv(DATASET_PATH)
# --------------------------------------------------------------
# 🏠 ADMIN DASHBOARD VIEW
# --------------------------------------------------------------

def dashboard(request):
    avg_predicted = SmartMartEcommerceSales20242025.objects.aggregate(Avg('predicted_sales'))['predicted_sales__avg']
    max_predicted = SmartMartEcommerceSales20242025.objects.aggregate(Max('predicted_sales'))['predicted_sales__max']
    min_predicted = SmartMartEcommerceSales20242025.objects.aggregate(Min('predicted_sales'))['predicted_sales__min']

    
    avg_predicted = round(avg_predicted, 2) if avg_predicted else 0
    max_predicted = round(max_predicted, 2) if max_predicted else 0
    min_predicted = round(min_predicted, 2) if min_predicted else 0
    
    
    # ======= PIE CHART (Total Predicted Sales by Category) =======
     # ====== TOP 10 CATEGORIES ======
    pie_data = (
        SmartMartEcommerceSales20242025.objects
        .values("category")
        .annotate(total_predicted=Sum("predicted_sales"))
        .order_by("-total_predicted")[:10]
    )

    pie_labels = [item["category"] for item in pie_data]
    pie_values = [float(item["total_predicted"] or 0) for item in pie_data]

    # ====== PERCENTAGE CALCULATION ======
    total = sum(pie_values)
    pie_percentages = [
        round((v / total) * 100, 2) if total > 0 else 0 
        for v in pie_values
    ]
    
    # ======= Combine labels + percentages =======
    legend_data = list(zip(pie_labels, pie_percentages))

    # ======= Map loop index → Chartist letters =======
    series_letters = ['a','b','c','d','e','f','g','h','i','j']
    legend_series = list(zip(series_letters[:len(legend_data)], legend_data))

    context = {
        "avg_predicted": avg_predicted,
        "max_predicted": max_predicted,
        "min_predicted": min_predicted,

        "pie_labels": pie_labels,
        "pie_values": pie_values,
        "legend_series": legend_series,
    }

    return render(request, "admin/dashboard.html", context)


# ============================================================== #
# 🌍 DISTRICT MANAGEMENT SECTION                                 #
# ============================================================== #
def district(request):
    """Handles adding new districts and viewing all existing ones."""
    if request.method == "POST":
        district_name = request.POST.get("txt_district")

        if district_name:
            new_district = District(district_name=district_name)
            new_district.save()
            messages.success(request, f"✅ District '{district_name}' added successfully!")
            return redirect('adminapp:district')

    all_districts = District.objects.all().order_by('district_name')
    context = {
        'districts': all_districts,
        'district': None,
        'title': 'SmartMart | District Management',
    }
    return render(request, 'admin/District.html', context)


def edit_district(request, id):
    """Edits the name of an existing district."""
    district = get_object_or_404(District, id=id)

    if request.method == "POST":
        new_name = request.POST.get("txt_district")
        if new_name:
            district.district_name = new_name
            district.save()
            messages.success(request, f"✏️ District updated to '{new_name}' successfully!")
            return redirect('adminapp:district')

    all_districts = District.objects.all().order_by('district_name')
    context = {
        'district': district,
        'districts': all_districts,
        'title': 'SmartMart | Edit District',
    }
    return render(request, 'admin/District.html', context)


def delete_district(request, id):
    """Deletes a district by ID."""
    district = get_object_or_404(District, id=id)
    messages.success(request, f"🗑️ District '{district.district_name}' deleted successfully!")
    district.delete()
    return redirect('adminapp:district')


# ============================================================== #
# 🏘️ PLACE MANAGEMENT SECTION                                   #
# ============================================================== #
def place(request):
    """Adds new places (under districts) and displays all existing ones."""
    all_places = Place.objects.select_related('district').all().order_by('place_name')
    all_districts = District.objects.all().order_by('district_name')

    if request.method == "POST":
        place_name = request.POST.get("txt_place")
        district_id = request.POST.get("district_id")

        if place_name and district_id:
            district = get_object_or_404(District, id=district_id)
            new_place = Place(place_name=place_name, district=district)
            new_place.save()
            messages.success(request, f"✅ Place '{place_name}' added successfully under '{district.district_name}'!")
            return redirect('adminapp:place')

    context = {
        'places': all_places,
        'districts': all_districts,
        'place': None,
        'title': 'SmartMart | Place Management',
    }
    return render(request, 'admin/Place.html', context)


def edit_place(request, id):
    """Allows editing of an existing place."""
    place = get_object_or_404(Place, id=id)
    all_districts = District.objects.all().order_by('district_name')

    if request.method == "POST":
        place_name = request.POST.get("txt_place")
        district_id = request.POST.get("district_id")

        if place_name and district_id:
            district = get_object_or_404(District, id=district_id)
            place.place_name = place_name
            place.district = district
            place.save()
            messages.success(request, f"✏️ Place updated to '{place_name}' successfully!")
            return redirect('adminapp:place')

    all_places = Place.objects.select_related('district').all().order_by('place_name')
    context = {
        'place': place,
        'places': all_places,
        'districts': all_districts,
        'title': 'SmartMart | Edit Place',
    }
    return render(request, 'admin/Place.html', context)


def delete_place(request, id):
    """Deletes a place permanently."""
    place = get_object_or_404(Place, id=id)
    messages.success(request, f"🗑️ Place '{place.place_name}' deleted successfully!")
    place.delete()
    return redirect('adminapp:place')



# ============================================================== #
# 🏘️ SALES MANAGEMENT SECTION                                   #
# ============================================================== #
def ecommerce_sales_list(request):
    """
    SmartMart E-commerce Sales Dashboard — filters and pagination via AJAX.
    Filters: customer_name, product_name, date_from, date_to
    """
    try:
        # --------- Read filters ---------
        customer_name = request.GET.get('customer_name', '').strip()
        product = request.GET.get('product', '').strip()
        date_from = request.GET.get('date_from', '').strip()
        date_to = request.GET.get('date_to', '').strip()

        qs = SmartMartEcommerceSales20242025.objects.all().order_by('-order_date')

        if customer_name:
            qs = qs.filter(customer_name__icontains=customer_name)

        if product:
            # match either product_name or sub_category helpfully
            qs = qs.filter(Q(product_name__icontains=product) | Q(sub_category__icontains=product))

        # Handle date range flexibly: accept either bound or both
        if date_from and date_to:
            qs = qs.filter(order_date__range=[date_from, date_to])
        elif date_from:
            qs = qs.filter(order_date__gte=date_from)
        elif date_to:
            qs = qs.filter(order_date__lte=date_to)

        # --------- Pagination ---------
        paginator = Paginator(qs, 50)
        page = request.GET.get('page', 1)
        page_obj = paginator.get_page(page)  # safe: handles bad/missing page

        # --------- AJAX partials ---------
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            table_html = render(
                request,
                'admin/includes/sales_table.html',
                {'page_obj': page_obj}
            ).content.decode('utf-8')

            pagination_html = render(
                request,
                'admin/includes/sales_pagination.html',
                {'page_obj': page_obj}
            ).content.decode('utf-8')

            return JsonResponse({
                'table_html': table_html,
                'pagination_html': pagination_html,
            })

        # --------- Full page render ---------
        return render(request, 'admin/SalesControlCenter.html', {
            'page_obj': page_obj,
            'title': 'SmartMart — E-commerce Sales Control Center',
        })

    except Exception as e:
        print("❌ Django view error:", e)
        return JsonResponse({'error': str(e)}, status=500)
    
    

# ============================================================== #
# 🏘️ Product MANAGEMENT SECTION                                   #
# ============================================================== #   
def add_product(request):
    """Handles adding new products and viewing all existing ones."""
    if request.method == "POST":
        category_name = request.POST.get("category")
        sub_category_name = request.POST.get("sub_category")
        product_name = request.POST.get("product_name")
        stock = request.POST.get("stock")
        unit_price = request.POST.get("unit_price")
        
        if category_name and sub_category_name and product_name and stock and unit_price:
            Product.objects.create(
                category=category_name,
                sub_category=sub_category_name,
                name=product_name,
                quantity=stock,
                unit_price=unit_price
            )
            messages.success(request, f"✅ Product '{product_name}' added successfully!")
            return redirect('adminapp:add_product')
        
    all_products = Product.objects.all().order_by('name')
    context = {
        'products': all_products,
        'product': None,
        'title': 'SmartMart | Product Management',
    }
    return render(request, 'admin/ProductManagement.html', context)



def edit_product(request, id):
    """Edits the name of an existing product."""
    product = get_object_or_404(Product, id=id)
    
    if request.method == "POST":
        new_category_name = request.POST.get("category")
        new_sub_category_name = request.POST.get("sub_category")
        new_product_name = request.POST.get("product_name")
        new_stock = request.POST.get("stock")
        new_unit_price = request.POST.get("unit_price")
        
        if new_category_name and new_sub_category_name and new_product_name and new_stock and new_unit_price:
            product.name = new_product_name
            product.category = new_category_name
            product.sub_category = new_sub_category_name
            product.quantity = new_stock
            product.unit_price = new_unit_price
            product.save()
            
            messages.success(request, f"✏️ Product updated to '{new_product_name}' successfully!")
            return redirect('adminapp:add_product')
    
    all_products = Product.objects.all().order_by('name')
    context = {
        'product': product,
        'products': all_products,
        'title': 'SmartMart | Edit Product',
    }
    return render(request, 'admin/ProductManagement.html', context)
        
        

def delete_product(request, id):
    """deletes a product permanently."""
    product = get_object_or_404(Product, id=id)
    messages.success(request, f"🗑️ Product '{product.name}' deleted successfully!")
    product.delete()
    return redirect('adminapp:add_product')


# 1️⃣ Renders the HTML page (static shell)
def search_product(request):
    return render(request, 'admin/SearchProduct.html')

# 2️⃣ Handles AJAX requests (returns JSON only)
def search_data(request):
    query = request.GET.get('q', '').strip()
    
    product_data = Product.objects.all()
    sales_data = SmartMartEcommerceSales20242025.objects.all()

    if query:
        product_data = product_data.filter(name__icontains=query)
        sales_data = sales_data.filter(product_name__icontains=query)

    combined_data = []

    # Live products
    for p in product_data:
        combined_data.append({
            'name': p.name,
            'category': p.category,
            'sub_category': p.sub_category,
            'unit_price': p.unit_price,
            'quantity': p.quantity,
            'type': 'Live Product'
        })

    # Historical data
    for s in sales_data:
        combined_data.append({
            'name': s.product_name,
            'category': s.category,
            'sub_category': s.sub_category,
            'unit_price': s.unit_price,
            'quantity': s.quantity,
            'type': 'Historical Data'
        })

    return JsonResponse({'data': combined_data})


def gotobook(request):
    """
    Admin books a product for a customer.
    Automatically predicts sales using trained ML model (only for this new record).
    """
    if request.method == "POST":
        customer_name = request.POST.get("customer_name")
        customer_email = request.POST.get("customer_email")
        customer_phone = request.POST.get("customer_contact")
        product_name = request.POST.get("product_name")
        category = request.POST.get("category")
        sub_category = request.POST.get("sub_category")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        payment_mode = request.POST.get("payment_mode")

        try:
            price = float(price)
            quantity = int(quantity)
        except (TypeError, ValueError):
            messages.error(request, "Invalid price or quantity format.")
            return redirect("adminapp:gotobook")

        discount = 0
        sales = round(price * quantity, 2)
        profit = 0

        # ✅ Create booking first
        booking = SmartMartEcommerceSales20242025.objects.create(
            order_date=timezone.now().date(),
            customer_name=customer_name,
            category=category,
            sub_category=sub_category,
            product_name=product_name,
            quantity=quantity,
            unit_price=price,
            discount=discount,
            sales=sales,
            profit=profit,
            payment_mode=payment_mode
        )

        # ✅ Predict sales only for this new booking
        try:
            input_data = {
                "category": category,
                "sub_category": sub_category,
                "product_name": product_name,
                "unit_price": price,
                "quantity": quantity,
                "discount": discount,
                "payment_mode": payment_mode,
            }

            predicted_value = predict_sales(input_data)
            booking.predicted_sales = round(predicted_value, 2)
            booking.save()

            print(f"✅ Predicted sales for {product_name}: ₹{predicted_value:.2f}")

        except Exception as e:
            print(f"⚠️ Prediction failed for {product_name}: {e}")

        # ✅ Send survey mail after booking
        survey_link = request.build_absolute_uri(
            reverse('adminapp:attend_survey') + f"?id={booking.id}"
        )

        try:
            send_survey_email(
                to_email=customer_email,
                customer_name=customer_name,
                product_name=product_name,
                quantity=quantity,
                sales=sales,
                survey_link=survey_link
            )
        except Exception as e:
            messages.warning(request, f"Booking saved but failed to send email: {e}")
            return redirect("adminapp:view_booking")

        messages.success(request, f"✅ Booking confirmed, predicted sales saved, and survey sent to {customer_email}.")
        return redirect("adminapp:view_booking")

    # -----------------------------------------------------------
    # GET request → show booking confirmation form
    # -----------------------------------------------------------
    else:
        name = request.GET.get("name")
        category = request.GET.get("category")
        sub_category = request.GET.get("sub")
        price = request.GET.get("price")
        qty = request.GET.get("qty")

        context = {
            "name": name,
            "category": category,
            "sub": sub_category,
            "price": price,
            "qty": qty,
        }
        return render(request, "admin/confirm_booking.html", context)




    
# --------------------- ATTEND SURVEY ---------------------
def attend_survey(request):
    """
    Customer opens survey link and submits answers.
    After submission: calculate score -> determine discount -> update sales & profit.
    """

    sale_id = request.GET.get("id")
    sale = get_object_or_404(SmartMartEcommerceSales20242025, id=sale_id)

    if request.method == "POST":
        # Example: Survey with 5 questions each scored 0..2 (adjust per your template)
        # We'll collect answers named q1..q5 in the form.
        q_keys = ['q1', 'q2', 'q3', 'q4', 'q5']
        total_score = 0
        max_possible = 0
        for k in q_keys:
            val = request.POST.get(k)
            try:
                v = int(val)
            except (TypeError, ValueError):
                v = 0
            # assume each question max 2 points; adjust if your form differs
            total_score += v
            max_possible += 2

        # Normalize score into percentage (0..100)
        score_pct = 0
        if max_possible > 0:
            score_pct = (total_score / max_possible) * 100

        # Map score_pct to discount tiers — adjust tiers as you want
        # Example tiers:
        # 0-29% -> 0% discount
        # 30-39% -> 5% discount
        # 40-59% -> 10% discount
        # 60-79% -> 15% discount
        # 80-100% -> 20% discount
        if score_pct >= 90:
            discount_percent = 20
        elif score_pct >= 80:
            discount_percent = 15
        elif score_pct >= 60:
            discount_percent = 10
        elif score_pct >= 40:
            discount_percent = 5
        else:
            discount_percent = 0

        # Calculate discounted_sales and profit:
        # If the sale model has a cost or cost_price field, use that for precise profit;
        # otherwise, fall back to a default margin percentage (e.g., 20%).
        discounted_sales = round(sale.unit_price * sale.quantity * (1 - discount_percent / 100), 2)

        # Determine profit:
        profit = None
        # if model has cost or cost_price use it
        if hasattr(sale, 'cost_price') and sale.cost_price is not None:
            # assume cost_price is per unit
            total_cost = sale.cost_price * sale.quantity
            profit = round(discounted_sales - total_cost, 2)
        elif hasattr(sale, 'unit_cost') and sale.unit_cost is not None:
            total_cost = sale.unit_cost * sale.quantity
            profit = round(discounted_sales - total_cost, 2)
        else:
            # fallback: assume a default gross margin percent (e.g., 20%) on sales before discount
            # profit = discounted_sales * margin_percent
            margin_percent = getattr(settings, 'DEFAULT_MARGIN_PERCENT', 0.20)  # 20% default
            profit = round(discounted_sales * margin_percent, 2)

        # Update sale record
        sale.discount = discount_percent
        sale.sales = discounted_sales
        sale.profit = profit
        sale.save()

        messages.success(request, f"Thank you {sale.customer_name}! Your discount of {discount_percent}% has been applied.")
        return render(request, "admin/survey_thankyou.html", {"sale": sale, "score_pct": score_pct, "discount": discount_percent})

    # GET -> show survey form
    return render(request, "admin/attend_survey.html", {"sale": sale})


# -- simple view_booking fallback --
def view_booking(request):
    bookings = SmartMartEcommerceSales20242025.objects.all().order_by('-id')
    return render(request, 'admin/view_booking.html', {'bookings': bookings})



from ml_module.predictor import predict_sales
import pandas as pd, os
from django.shortcuts import render, get_object_or_404
from AdminApp.models import Product
# ________________________________________________________________________________________
def predict_product_sales(request, product_id):
    """
    Forecasts unique sales per product using the ML model.
    """
    import os, pandas as pd
    from ml_module.predictor import predict_sales

    product = get_object_or_404(Product, id=product_id)

    # Load dataset to detect feature structure
    data_path = os.path.join('datasets', 'smartmart_ecommerce_sales_2024_2025.csv')
    df = pd.read_csv(data_path)
    feature_columns = [c for c in df.columns if c != 'Item_Outlet_Sales']

    # Create a dynamic input sample
    input_data = {col: 0 for col in feature_columns}

    # Map from product fields to dataset
    if 'Item_MRP' in input_data:
        input_data['Item_MRP'] = float(product.unit_price)
    if 'Item_Type' in input_data:
        input_data['Item_Type'] = product.sub_category
    if 'Outlet_Type' in input_data:
        input_data['Outlet_Type'] = product.category
    if 'Item_Weight' in input_data:
        input_data['Item_Weight'] = float(product.quantity)
    if 'Item_Visibility' in input_data:
        input_data['Item_Visibility'] = round(product.quantity / 100, 4)
    if 'Outlet_Location_Type' in input_data:
        input_data['Outlet_Location_Type'] = (
            "Tier 1" if product.unit_price > 200 else "Tier 3"
        )
    if 'Outlet_Size' in input_data:
        input_data['Outlet_Size'] = (
            "Medium" if product.quantity > 50 else "Small"
        )
    if 'Item_Fat_Content' in input_data:
        input_data['Item_Fat_Content'] = "Low Fat" if product.unit_price < 200 else "Regular"
    if 'Outlet_Establishment_Year' in input_data:
        input_data['Outlet_Establishment_Year'] = 2009

    # Run the ML prediction
    predicted_value = predict_sales(input_data)
    predicted_value = round(float(predicted_value), 2)

    # Save (optional)
    if hasattr(product, 'predicted_sales'):
        product.predicted_sales = predicted_value
        product.save()

    return render(request, "admin/predict_product_sales.html", {
        "product": product,
        "predicted_sales": predicted_value
    })
    
#  ____________________________________________________________________________________   

from django.shortcuts import render
from django.db.models import Sum
from django.db.models.functions import ExtractWeekDay, ExtractMonth
from .models import SmartMartEcommerceSales20242025


def charts(request):

    # ============================
    # TOP 10 PRODUCTS BY TOTAL SALES
    # ============================
    top10_products = (
        SmartMartEcommerceSales20242025.objects
        .values("product_name")
        .annotate(total_sales=Sum("sales"))
        .order_by("-total_sales")[:10]
    )

    top10_names = [item["product_name"] for item in top10_products]

    # ============================
    # CHART 1 — WEEKLY BAR CHART
    # ============================
    weekday_sales = (
        SmartMartEcommerceSales20242025.objects
        .filter(product_name__in=top10_names)
        .annotate(day=ExtractWeekDay("order_date"))
        .values("day")
        .annotate(total_sales=Sum("sales"))
        .order_by("day")
    )

    weekly_labels = []
    weekday_values = []
    weekend_values = []
    legend_data = []

    day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

    for item in weekday_sales:
        day = item["day"]
        total = float(item["total_sales"] or 0)

        # ⭐ Show day names instead of numbers
        weekly_labels.append(day_names[day - 1])

        if day in [2, 3, 4, 5, 6]:
            weekday_values.append(total)
            weekend_values.append(0)
            color = "blue"
            day_type = "Weekday"
        else:
            weekend_values.append(total)
            weekday_values.append(0)
            color = "green"
            day_type = "Weekend"

        legend_data.append({
            "day": day_names[day - 1],
            "type": day_type,
            "sales": total,
            "color": color
        })

    # ============================
    # CHART 2 — PIE CHART (CATEGORY SALES)
    # ============================
    category_sales = (
        SmartMartEcommerceSales20242025.objects
        .filter(product_name__in=top10_names)
        .values("category")
        .annotate(total=Sum("sales"))
        .order_by("-total")
    )

    pie_labels = [item["category"] for item in category_sales]
    pie_values = [float(item["total"] or 0) for item in category_sales]

    # ============================
    # CHART 3 — LINE CHART (DATE-WISE SALES)
    # ============================
    daily_sales = (
        SmartMartEcommerceSales20242025.objects
        .filter(product_name__in=top10_names)
        .values("order_date")
        .annotate(total_sales=Sum("sales"))
        .order_by("order_date")
    )

    line_labels = [item["order_date"].strftime("%Y-%m-%d") for item in daily_sales]
    line_values = [float(item["total_sales"] or 0) for item in daily_sales]

    # ============================
    # CONTEXT
    # ============================
    context = {
        # BAR CHART
        "weekly_labels": weekly_labels,
        "weekday_values": weekday_values,
        "weekend_values": weekend_values,
        "legend_data": legend_data,

        # PIE CHART
        "pie_labels": pie_labels,
        "pie_values": pie_values,

        # LINE CHART
        "line_labels": line_labels,
        "line_values": line_values,

        "top10_names": top10_names,
    }

    return render(request, "admin/Chart.html", context)





def my_profile(request):
    admin = Admin.objects.first()   # Since only 1 admin
    return render(request, 'admin/my_profile.html', {'admin': admin})


def logout(request):
    del request.session["aid"]
    return redirect("guestapp:login")