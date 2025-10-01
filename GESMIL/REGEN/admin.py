from django.contrib import admin
from .models import Militaire
# Register your models here.

admin.site.register(Militaire)

#Désormais on pourra effectuer des recherches en fonction du nom, grade, position, et du niveau fontionnelle
class MilitaireAdmin(admin.ModelAdmin):
    search_fields = ["nomComplet", "grade", "positionADMIN", "niveauFonct"]