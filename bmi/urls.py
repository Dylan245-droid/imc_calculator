from django.urls import path

from . import views

urlpatterns = [
    path("", views.bmi_calculator, name="bmi_calculator"),
    path("info/", views.bmi_info, name="bmi_info"),
    path("delete/<int:pk>/", views.delete_record, name="bmi_delete"),
    path("clear/", views.clear_history, name="bmi_clear"),
]
