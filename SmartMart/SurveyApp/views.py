from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from AdminApp.models import SmartMartEcommerceSales20242025
from .models import Survey

# Create your views here.


def survey_form(request, booking_id):
    # Get the booking using its ID
    booking = get_object_or_404(SmartMartEcommerceSales20242025, id=booking_id)

    if request.method == "POST":
        # Get rating and comment
        rating = request.POST.get("rating")
        comments = request.POST.get("comments")

        # Save data to Survey table
        Survey.objects.create(
            booking=booking,
            rating=rating,
            comments=comments
        )

        messages.success(request, "✅ Thank you for your feedback!")
        return redirect('/')  # or go to a thank-you page

    return render(request, 'survey/survey_form.html', {'booking': booking})
