from django.shortcuts import render

# 🏠 Homepage view (Global)
def index(request):
    return render(request, 'main/index.html')