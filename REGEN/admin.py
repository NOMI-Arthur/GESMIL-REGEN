from django.contrib import admin
from django.db import models
from django.forms import TextInput, Textarea
from import_export.admin import ImportExportModelAdmin, ExportMixin
from django.utils.html import format_html, format_html_join
from django.urls import reverse, NoReverseMatch
from django.db.models import Case, When, Value, IntegerField
from .models import Militaire, EtatMajor, Groupement, Compagnie, Section, Bureau, Commandant, Carriere, DocumentDossier, EvenementDossier
from .resources import MilitaireResource
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper

# Définis les ordres dans une variable réutilisable (même logique que dans Militaire.grade_order)
GRADE_ORDER_MAPPING = {
    'GA': 1, 'GCA': 2, 'GD': 3, 'GB': 4, 'COL': 5, 'LCL': 6,
    'CBA': 7, 'CNE': 8, 'LT': 9, 'SS_LT': 10, 'Asp': 11,
    'Major': 12, 'AC': 13, 'AT': 14, 'SC': 15, 'SGT': 16,
    'CC': 17, 'caporal': 18, 'premier_classe': 19, 'deuxieme_classe': 20,
}

# =========================================================================
# 1. DEFINITION DES INLINES
# =========================================================================

class DocumentInline(admin.StackedInline):
    model = DocumentDossier
    extra = 1
    formfield_overrides = {
        models.CharField: {'widget': TextInput(attrs={'style': 'width: 300px;'})},
        models.TextField: {'widget': Textarea(attrs={'rows': 2, 'style': 'width: 400px;'})},
    }

class EvenementInline(admin.StackedInline):
    model = EvenementDossier
    extra = 1
    formfield_overrides = {
        models.CharField: {'widget': TextInput(attrs={'style': 'width: 300px;'})},
        models.TextField: {'widget': Textarea(attrs={'rows': 2, 'style': 'width: 400px;'})},
    }
    
class MilitaireSectionInline(admin.TabularInline):
    model = Militaire
    fk_name = 'section' 
    extra = 0
    fields = ('grade', 'nomComplet', 'positionADMIN') 
    readonly_fields = fields 
    can_delete = True
    show_change_link = True
    verbose_name_plural = "Militaires déjà rattachés"

class MilitaireBureauInline(admin.TabularInline):
    model = Militaire
    fk_name = 'bureau' 
    extra = 0
    fields = ('grade', 'nomComplet', 'positionADMIN')
    readonly_fields = fields
    can_delete = True
    show_change_link = True
    verbose_name_plural = "Militaires déjà rattachés"


# =========================================================================
# 2. DEFINITION DES ADMIN MODELS
# =========================================================================

# CORRECTION (admin.E040 pour Commandant)
@admin.register(Commandant)
class CommandantAdmin(admin.ModelAdmin):
    # Ceci est essentiel pour que Commandant puisse être utilisé dans autocomplete_fields
    search_fields = ['militaire__nomComplet', 'prime'] 
    list_display = ['afficher_profil_photo','militaire', 'prime']
    autocomplete_fields = ['militaire']

    def afficher_profil_photo(self, obj):

        militaire = obj.militaire # On accède à l'objet Militaire lié
        default_logo_url = '/static/images/logo.jpg'
        photo_url = militaire.photo_de_profil.url if militaire.photo_de_profil else default_logo_url
         
        html = format_html(
            '<div style="display: flex; align-items: center; justify-content: center;">'
            '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover; border: 1px solid #ddd;" alt="Photo"/>'
            '</div>',
            photo_url,
        )
        return html
    afficher_profil_photo.short_description = 'Photo'    
    # Cette colonne ne peut pas être triée par défaut
    afficher_profil_photo.allow_tags = True

    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related('militaire')
        grade_order = Case(
            *[When(militaire__grade=grade, then=Value(order)) for grade, order in GRADE_ORDER_MAPPING.items()],
            default=Value(999),
            output_field=IntegerField()
        )
        return qs.annotate(rank_order=grade_order).order_by('rank_order', 'militaire__nomComplet') 
        

@admin.register(Militaire)
class MilitaireAdmin(ImportExportModelAdmin):
    resource_class = MilitaireResource
    search_fields = ["nomComplet", "grade"]
    list_display = ["photo_preview", "grade", "nomComplet", "positionADMIN"]
    autocomplete_fields = ['section', 'bureau'] 

    def photo_preview(self, obj):
        if obj.photo_de_profil:
            return format_html(
                '<img src="{}" style="height:50px; width:50px; border-radius:50%;">',
                obj.photo_de_profil.url
            )
        return "—"
    photo_preview.short_description = "Photo"
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        rank_order = Case(
            *[When(grade=key, then=Value(value)) for key, value in GRADE_ORDER_MAPPING.items()],
            When(grade__in=["Major", "MP"], then=Value(12)),
            When(grade__in=["SC", "MTRE"], then=Value(15)),
            When(grade__in=["SGT", "SM"], then=Value(16)),
            When(grade='CAL', then=Value(18)),
            default=Value(999),
            output_field=IntegerField(),
        )
        return qs.annotate(rank_order=rank_order).order_by('rank_order', 'nomComplet') 


# Dé-enregistrer l'ancienne classe MilitaireAdmin (si elle existait sans décorateur)
try:
    admin.site.unregister(Militaire)
except admin.sites.NotRegistered:
    pass 
admin.site.register(Militaire, MilitaireAdmin)

# On retire l'ancienne ligne d'enregistrement si elle existe
try:
    admin.site.unregister(Commandant)
except admin.sites.NotRegistered:
    pass 
admin.site.register(Commandant, CommandantAdmin) # Utilisation de la nouvelle classe Admin

@admin.register(Carriere)
class CarriereAdmin(admin.ModelAdmin):
    list_display = ("photo_de_profil","militaire", "date_creation","voir_dossier")
    search_fields = ("militaire__nomComplet", "militaire__matricule_incorporation") 
    inlines = [DocumentInline, EvenementInline]

    def photo_de_profil(self, obj):

        militaire = obj.militaire # On accède à l'objet Militaire lié
        default_logo_url = '/static/images/logo.jpg'
        photo_url = militaire.photo_de_profil.url if militaire.photo_de_profil else default_logo_url
         
        html = format_html(
            '<div style="display: flex; align-items: center; justify-content: center;">'
            '<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover; border: 1px solid #ddd;" alt="Photo"/>'
            '</div>',
            photo_url,
        )
        return html
    photo_de_profil.short_description = 'Photo' 

    def get_queryset(self, request):
        qs = super().get_queryset(request).select_related('militaire')
        grade_order = Case(
            *[When(militaire__grade=grade, then=Value(order)) for grade, order in GRADE_ORDER_MAPPING.items()],
            default=Value(999),
            output_field=IntegerField()
        )
        return qs.annotate(rank_order=grade_order).order_by('rank_order', 'militaire__nomComplet') 
        
    class Media:
        css = {
            "all": ("css/admin_custom.css",)
        }
    def voir_dossier(self, obj):
        url = f"/carriere/{obj.pk}/"
        return format_html('<a class="button" href="{}" target="_blank" style="padding:6px 12px; background:#0f3e22; color:white; border-radius:4px; text-decoration:none; font-weight:bold;">Voir dossier</a>', url)
    voir_dossier.short_description = "Dossier de campagne"

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['dossier_url'] = f"/carriere/{object_id}/"
        return super().change_view(request, object_id, form_url, extra_context=extra_context)

# -------------------------------------------------------------------------
# FORMATIONS ADMIN
# -------------------------------------------------------------------------

@admin.register(EtatMajor)
class EtatMajorAdmin(admin.ModelAdmin):
    search_fields = ['nomFormation', 'chef_etat_major__nomComplet']
    list_display = ['nomFormation', 'chef_etat_major', 'effectif']
    readonly_fields = ['display_commandant', 'display_militaires'] 
    
    # Ajout d'autocomplétion pour faciliter la sélection
    autocomplete_fields = ['chef_etat_major']

    fieldsets = [
        ('Informations générales', {'fields': ['nomFormation', 'chef_etat_major', 'display_commandant']}),
        ('Militaires rattachés', {'fields': ['display_militaires']}),
    ]
    
    def display_commandant(self, obj):
        if obj.chef_etat_major:
            return format_html('<b>{}</b> (Prime: {} FCFA)', obj.chef_etat_major, obj.chef_etat_major.prime)
        return "Aucun chef d'état-major"

    def display_militaires(self, obj):
        militaires = obj.get_militaires().annotate(
            custom_grade_order=Case(
                *[When(grade=key, then=Value(value)) for key, value in GRADE_ORDER_MAPPING.items()],
                default=Value(999),
                output_field=IntegerField()
            )
        ).order_by('custom_grade_order', 'nomComplet')

        if not militaires.exists():
            return "Aucun militaire rattaché."

        list_html = format_html_join(
            '',
            '<li><a href="{}">{}</a></li>',
            (
                (
                    reverse(
                        'admin:%s_%s_change' % (m._meta.app_label, m._meta.model_name),
                        args=(m.pk,)
                    ),
                    str(m),
                ) for m in militaires
            )
        )
        try:
            pdf_url = reverse('REGEN:formation_militaires_pdf', kwargs={'formation_type': obj._meta.model_name, 'pk': obj.pk})
        except NoReverseMatch:
             pdf_url = '#'
        return format_html('<ul>{}</ul><br/><a class="button" href="{}" target="_blank">Imprimer PDF</a>',
                            list_html, pdf_url)

    def effectif(self, obj):
        return obj.get_effectif()

    effectif.short_description = "Effectif"
    display_commandant.short_description = "Chef d'état-major"
    display_militaires.short_description = "Liste des militaires"

@admin.register(Groupement)
class GroupementAdmin(admin.ModelAdmin):
    list_display = ['nomFormation', 'commandant_de_groupement', 'effectif']
    readonly_fields = ['display_commandant', 'display_militaires']
    autocomplete_fields = ['commandant_de_groupement'] # Ajout d'autocomplétion

    fieldsets = [
        ('Informations générales', {'fields': ['nomFormation', 'commandant_de_groupement', 'display_commandant']}),
        ('Militaires rattachés', {'fields': ['display_militaires']}),
    ]
    
    def display_commandant(self, obj):
        if obj.commandant_de_groupement:
            return format_html('<b>{}</b> (Prime: {} FCFA)', obj.commandant_de_groupement, obj.commandant_de_groupement.prime)
        return "Aucun commandant"


    def display_militaires(self, obj):
        militaires = obj.get_militaires().annotate(
            custom_grade_order=Case(
                *[When(grade=key, then=Value(value)) for key, value in GRADE_ORDER_MAPPING.items()],
                default=Value(999),
                output_field=IntegerField()
            )
        ).order_by('custom_grade_order', 'nomComplet')

        if not militaires.exists():
            return "Aucun militaire rattaché."

        list_html = format_html_join(
            '',
            '<li><a href="{}">{}</a></li>',
            (
                (
                    reverse(
                        'admin:%s_%s_change' % (m._meta.app_label, m._meta.model_name),
                        args=(m.pk,)
                    ),
                    str(m),
                ) for m in militaires
            )
        )
        try:
            pdf_url = reverse('REGEN:formation_militaires_pdf', kwargs={'formation_type': obj._meta.model_name, 'pk': obj.pk})
        except NoReverseMatch:
             pdf_url = '#'
        return format_html('<ul>{}</ul><br/><a class="button" href="{}" target="_blank">Imprimer PDF</a>',
                            list_html, pdf_url)


    def effectif(self, obj):
        return obj.get_effectif()

    effectif.short_description = "Effectif"
    display_commandant.short_description = "Commandant de groupement"
    display_militaires.short_description = "Liste des militaires"

@admin.register(Compagnie)
class CompagnieAdmin(admin.ModelAdmin):
    list_display = ['nomFormation', 'groupement', 'commandant', 'effectif']
    readonly_fields = ['display_commandant', 'display_militaires']
    autocomplete_fields = ['commandant'] # Ajout d'autocomplétion

    fieldsets = [
        ('Informations générales', {'fields': ['nomFormation', 'groupement', 'commandant', 'display_commandant']}),
        ('Militaires rattachés', {'fields': ['display_militaires']}),
    ]
    
    def display_commandant(self, obj):
        if obj.commandant:
            return format_html('<b>{}</b> (Prime: {} FCFA)', obj.commandant, obj.commandant.prime)
        return "Aucun commandant"


    def display_militaires(self, obj):
        militaires = obj.get_militaires().annotate(
            custom_grade_order=Case(
                *[When(grade=key, then=Value(value)) for key, value in GRADE_ORDER_MAPPING.items()],
                default=Value(999),
                output_field=IntegerField()
            )
        ).order_by('custom_grade_order', 'nomComplet')

        if not militaires.exists():
            return "Aucun militaire rattaché."

        list_html = format_html_join(
            '',
            '<li><a href="{}">{}</a></li>',
            (
                (
                    reverse(
                        'admin:%s_%s_change' % (m._meta.app_label, m._meta.model_name),
                        args=(m.pk,)
                    ),
                    str(m),
                ) for m in militaires
            )
        )
        try:
            pdf_url = reverse('REGEN:formation_militaires_pdf', kwargs={'formation_type': obj._meta.model_name, 'pk': obj.pk})
        except NoReverseMatch:
             pdf_url = '#'
        return format_html('<ul>{}</ul><br/><a class="button" href="{}" target="_blank">Imprimer PDF</a>',
                            list_html, pdf_url)


    def effectif(self, obj):
        return obj.get_effectif()

    effectif.short_description = "Effectif"
    display_commandant.short_description = "Commandant"
    display_militaires.short_description = "Liste des militaires"

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    search_fields = ['nomFormation', 'commandant__nomComplet', 'compagnie__nomFormation']

    list_display = ['nomFormation', 'compagnie', 'commandant', 'effectif']
    readonly_fields = ['display_commandant','display_pdf_link']

    inlines = [MilitaireSectionInline] 
    autocomplete_fields = ['commandant'] 
    filter_horizontal = ['militaires_a_rattacher']
    fieldsets = [
            ('Informations Générales', {'fields': ['nomFormation', 'compagnie', 'commandant', 'display_commandant','display_pdf_link']}),
            ('Sélection et Rattachement', {'fields': ['militaires_a_rattacher'], 'classes': ['collapse']}), 
        ]

    def display_pdf_link(self, obj):
            if obj.pk:
                try:
                    # obj._meta.model_name donne 'section' (en minuscule)
                    pdf_url = reverse(
                        'REGEN:formation_militaires_pdf', 
                        kwargs={'formation_type': obj._meta.model_name, 'pk': obj.pk}
                    )
                    return format_html('<a class="button" href="{}" target="_blank" style="padding:6px 12px; background:#0f3e22; color:white; border-radius:4px; text-decoration:none; font-weight:bold;">Imprimer PDF</a>', pdf_url)
                except NoReverseMatch:
                    return "Erreur de configuration PDF (NoReverseMatch). Vérifiez urls.py"
            return "Enregistrez la section pour activer l'impression."
        
    display_pdf_link.short_description = "Imprimer en PDF"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        militaires_selectionnes_pks = set(obj.militaires_a_rattacher.values_list('pk', flat=True))
        militaires_avant_save_pks = set(Militaire.objects.filter(section=obj).values_list('pk', flat=True))
        
        # Détacher
        militaires_a_detacher_pks = militaires_avant_save_pks - militaires_selectionnes_pks
        Militaire.objects.filter(pk__in=militaires_a_detacher_pks).update(section=None)
        
        # Attacher (détache automatiquement du Bureau)
        Militaire.objects.filter(pk__in=militaires_selectionnes_pks).update(section=obj, bureau=None)
        
        obj.militaires_a_rattacher.clear() 
        obj.save() 

    def display_commandant(self, obj):
        if obj.commandant:
            return format_html('<b>{}</b> (Prime: {} FCFA)', obj.commandant, obj.commandant.prime)
        return "Aucun chef de section"

    def effectif(self, obj):
        return obj.get_effectif()

    effectif.short_description = "Effectif"


@admin.register(Bureau)
class BureauAdmin(admin.ModelAdmin):
    search_fields = ['nomFormation', 'chef_de_bureau__nomComplet', 'etat_major__nomFormation']

    list_display = ['nomFormation', 'fonction', 'chef_de_bureau', 'get_effectif']
    readonly_fields = ['display_commandant','display_pdf_link']

    inlines = [MilitaireBureauInline]
    autocomplete_fields = ['chef_de_bureau', 'etat_major']
    filter_horizontal = ['militaires_a_rattacher']

    fieldsets = [
            ('Informations Générales', {'fields': ['etat_major', 'nomFormation', 'fonction', 'chef_de_bureau', 'display_commandant','display_pdf_link']}),
            ('Sélection et Rattachement', {'fields': ['militaires_a_rattacher'], 'classes': ['collapse']}),
        ]

    def display_pdf_link(self, obj):
            if obj.pk:
                try:
                    # obj._meta.model_name donne 'bureau' (en minuscule)
                    pdf_url = reverse(
                        'REGEN:formation_militaires_pdf', 
                        kwargs={'formation_type': obj._meta.model_name, 'pk': obj.pk}
                    )
                    return format_html('<a class="button" href="{}" target="_blank" style="padding:6px 12px; background:#0f3e22; color:white; border-radius:4px; text-decoration:none; font-weight:bold;">Imprimer PDF</a>', pdf_url)
                except NoReverseMatch:
                    return "Erreur de configuration PDF (NoReverseMatch). Vérifiez urls.py"
            return "Enregistrez le bureau pour activer l'impression."

    display_pdf_link.short_description = "Imprimer en PDF"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        militaires_selectionnes_pks = set(obj.militaires_a_rattacher.values_list('pk', flat=True))
        militaires_avant_save_pks = set(Militaire.objects.filter(bureau=obj).values_list('pk', flat=True))
        
        # Détacher
        militaires_a_detacher_pks = militaires_avant_save_pks - militaires_selectionnes_pks
        Militaire.objects.filter(pk__in=militaires_a_detacher_pks).update(bureau=None)
        
        # Attacher (détache automatiquement de la Section)
        Militaire.objects.filter(pk__in=militaires_selectionnes_pks).update(bureau=obj, section=None)

        obj.militaires_a_rattacher.clear()
        obj.save()

    def display_commandant(self, obj):
        if obj.chef_de_bureau:
            return format_html('<b>{}</b> (Prime: {} FCFA)', obj.chef_de_bureau, obj.chef_de_bureau.prime)
        return "Aucun chef"

    def get_effectif(self, obj):
        return obj.get_effectif()

    get_effectif.short_description = "Effectif"