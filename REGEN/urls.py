from django.urls import path
from . import views

app_name = "REGEN"
urlpatterns = [
    path("", views.index, name="index"),
    path("Militaire/", views.militaire, name="Militaire"),
    path("Profil", views.Modifier_mon_profil, name="Profil"),
    path("Profil/upload/", views.profil_upload_process, name="profil_upload_process"),
    path("Militaire/<int:pk>/pdf/", views.militaire_pdf, name="PDF"),
    path("militaire/<int:pk>/", views.militaire_detail, name="militaire_detail"),
    path('formation/<str:formation_type>/<int:pk>/pdf/', views.formation_militaires_pdf, name='formation_militaires_pdf'),
    path("carriere/<int:militaire_id>/", views.carriere_detail, name="carriere_detail"),
    path("carriere/pdf/<int:militaire_id>/", views.carriere_pdf, name="carriere_pdf"),
]
