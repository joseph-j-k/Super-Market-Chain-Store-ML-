from django.urls import path
from SurveyApp import views as survey_views


app_name = "surveyapp"


urlpatterns = [
    path('<int:booking_id>/', survey_views.survey_form, name='survey_form'),
]