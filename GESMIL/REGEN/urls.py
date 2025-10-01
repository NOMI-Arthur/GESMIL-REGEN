from django.urls import path
from . import views

app_name = "REGEN"
urlpatterns = [
    path("", views.index, name="index"),
    path("Militaire/", views.militaire, name="Militaire"),
    path("Militaire/<int:pk>/pdf/", views.militaire_pdf, name="PDF"),
    path("militaire/<int:pk>/", views.militaire_detail, name="militaire_detail"),
]
