from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.http import JsonResponse
from django.contrib import messages
from AdminApp.models import District, Place, Admin
from .models import Register
# Create your views here.

# ------------------------------------------------------------
# 🌍 Dynamic Place Dropdown (used in Register form)
# ------------------------------------------------------------
def get_places(request):
    district_id = request.GET.get('district_id')
    places = Place.objects.filter(district_id=district_id)
    
    # make simple HTML option tags
    html = '<option value="">Select Place</option>'
    for p in places:
        html += f'<option value="{p.id}">{p.place_name}</option>'
    return HttpResponse(html)
    

# ------------------------------------------------------------
# 🧾 Registration Page + Logic
# ------------------------------------------------------------
def register(request):
    districts = District.objects.all()
    if request.method == "POST":
        full_name = request.POST.get('fullname').strip()
        email = request.POST.get('email').strip().lower()
        contact = request.POST.get('phone').strip()
        user_name = request.POST.get('username').strip()
        address = request.POST.get('address')
        selPlace = request.POST.get('selPlace')
        password = request.POST.get('password').strip()
        photo = request.FILES.get('photo')
        
        if full_name and email and contact and user_name and address and selPlace and password and photo:
            Register.objects.create(
                name = full_name,
                email = email,
                contact = contact, 
                username = user_name,
                place_id = selPlace,
                address = address,
                password = password,
                photo = photo 
            )
            messages.success(request, f"✅ '{full_name}' registered successfully!")
    
            return redirect('guestapp:register')
        
    context = {
        'districts': districts,
        'title': 'SmartMart | Registration',
    }
            
    return render(request, 'guest/register.html', context)



# ------------------------------------------------------------
# 💬 AJAX: Email Validation (Live Check)
# ------------------------------------------------------------
def validate_email(request):
    email = request.GET.get('email', None)
    user_exists = Register.objects.filter(email=email).exists()
    admin_exists = Admin.objects.filter(email=email).exists()
    return JsonResponse({'exists': user_exists or admin_exists})


# ------------------------------------------------------------
# 💬 AJAX: Password Validation (Linked with Email)
# ------------------------------------------------------------
def validate_password(request):
    email = request.GET.get('email', None)
    password = request.GET.get('password', None)
    user = Register.objects.filter(email=email, password=password).first()
    admin = Admin.objects.filter(email=email).first()
    return JsonResponse({'valid': bool(user or admin)})


# ------------------------------------------------------------
# ⚡ AJAX: Login (Dynamic DB Check + Session)
# ------------------------------------------------------------
def ajax_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = Register.objects.filter(email=email, password=password).first()
        admin = Admin.objects.filter(email=email, password=password).first()

        if user:
            request.session["uid"] = user.id
            request.session["uname"] = user.username
            return JsonResponse({"status": "success", "name": user.username, "role": "user"})
        
        elif admin:
            request.session['aid'] = admin.id
            request.session['aname'] = admin.name
            messages.success(request, f"Welcome, {admin.name}!")
            return JsonResponse({"status": "success", "name": admin.name, "role": "admin"})
        
        else:
            return JsonResponse({"status": "error"})


# ------------------------------------------------------------
# 🚪 Normal Login Page (renders the form)
# ------------------------------------------------------------
def login(request):
    if request.method == "POST":
        email = request.POST.get("email").strip().lower()
        password = request.POST.get("password").strip()

        user = Register.objects.filter(email=email, password=password).first()
        admin = Admin.objects.filter(email=email, password=password).first()

        if user:
            request.session['uid'] = user.id
            request.session['uname'] = user.username
            messages.success(request, f"Welcome, {user.name}!")
            return redirect('userapp:home_page')
        
        elif admin:
            request.session['aid'] = admin.id
            request.session['aname'] = admin.name
            messages.success(request, f"Welcome, {admin.name}!")
            return redirect('adminapp:dashboard')
        else:
            messages.error(request, "❌ Invalid username or password")
            return redirect('guestapp:login')

    # ✅ Important: ensure the template path matches your directory
    return render(request, 'guest/Login.html', {'title': 'SupermartTK | Login'})