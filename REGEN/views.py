from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.conf import settings
from django.contrib.staticfiles import finders

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth
from .admin import GRADE_ORDER_MAPPING
from django.db.models import Case, When, Value, IntegerField
from django.contrib import messages
import os
from PIL import Image as PILImage, ImageDraw
from django.views.decorators.http import require_http_methods
from .models import Militaire, EtatMajor, Groupement, Compagnie, Section, Bureau, Carriere


# ============================================================
# UTILITAIRES PDF
# ============================================================

def add_watermark(canv, doc):
    canv.saveState()
    canv.setFont("Helvetica-Bold", 80)
    canv.setFillColorRGB(0.7, 0.7, 0.7)
    canv.translate(A4[0] / 2, A4[1] / 2)
    canv.rotate(45)
    canv.drawCentredString(0, 0, "21e Régiment du Génie")
    canv.restoreState()

def make_circle(image_path, size=100, name="tmp.png"):
    im = PILImage.open(image_path).convert("RGBA")
    im = im.resize((size, size), PILImage.LANCZOS)
    mask = PILImage.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)
    im.putalpha(mask)
    temp_path = os.path.join(settings.MEDIA_ROOT, name)
    im.save(temp_path, "PNG")
    return temp_path

def build_header():
    styles = getSampleStyleSheet()
    logo_path = finders.find("images/logo1.jpg")
    logo = ""
    if logo_path and os.path.exists(logo_path):
        circle_logo = make_circle(logo_path, size=80, name="tmp_logo.png")
        logo = Image(circle_logo, width=80, height=80)

    header_data = [[
        Paragraph(
            "<b>REPUBLIQUE DU CAMEROUN</b><br/><font size=9>Paix - Travail - Patrie</font><br/><br/>"
            "<b>MINISTERE DE LA DEFENSE</b><br/>"
            "REGION MILITAIRE INTERARMEES N°2<br/>"
            "<b>21ème REGIMENT DU GENIE</b>",
            styles["Normal"],
        ),
        logo,
        Paragraph(
            "<para align=right>"
            "<b>REPUBLIC OF CAMEROON</b><br/><font size=9>Peace - Work - Fatherland</font><br/><br/>"
            "<b>MINISTRY OF DEFENSE</b><br/>"
            "JOINT MILITARY REGION N°2<br/>"
            "<b>21st ENGINEERING REGIMENT</b>"
            "</para>",
            styles["Normal"],
        ),
    ]]
    header_table = Table(header_data, colWidths=[220, 80, 220])
    header_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return header_table

def styled_table(data, colWidths, header_bg="#0f2a15"):
    table = Table(data, colWidths=colWidths)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ]))
    return table


# ============================================================
# VUES CLASSIQUES
# ============================================================

def index(request):
    return render(request, "REGEN/index.html")

def Modifier_mon_profil(request):
    #Cette vue sera semblable à militaire(request) juste en dessous à la différence qu'elle va appeler un autre template du même nom
    militaires = sorted(Militaire.objects.all(), key=lambda m: m.grade_order())
    return render(request, "REGEN/Modifier_mon_profil.html", {"militaires": militaires})

@require_http_methods(["POST"])
def profil_upload_process(request):
    militaire_pk = request.POST.get('militaire_pk')
    
    if not militaire_pk:
        # Gérer l'erreur si l'ID est manquant
        messages.error(request, "Erreur : Veuillez sélectionner votre nom avant d'enregistrer.")
        return redirect('REGEN:Profil') 

    try:
        militaire = get_object_or_404(Militaire, pk=militaire_pk)
        action_performed = False

        if request.POST.get('delete_photo') == 'true':
            if militaire.photo_de_profil:
                militaire.photo_de_profil.delete(save=False) 
                militaire.photo_de_profil = None
                militaire.save()
                messages.success(request, f"Photo de profil supprimée avec succès pour {militaire.nomComplet}.")
                action_performed = True
        
        elif 'photo_de_profil' in request.FILES:
            # Supprimer l'ancienne photo (optionnel)
            if militaire.photo_de_profil:
                militaire.photo_de_profil.delete(save=False) 
                
            militaire.photo_de_profil = request.FILES['photo_de_profil']
            militaire.save()
            messages.success(request, f"Photo de profil mise à jour avec succès pour {militaire.nomComplet}.")
            action_performed = True
        
        if not action_performed:
            messages.info(request, "Aucune modification n'a été enregistrée.")

    except Militaire.DoesNotExist:
        messages.error(request, "Erreur : Militaire non trouvé.")
    except Exception as e:
        # Gérer toute autre erreur (ex: problème de sauvegarde, d'upload)
        messages.error(request, f"Une erreur inattendue est survenue lors de l'enregistrement : {e}")

    return redirect('REGEN:Profil')

def militaire(request):
    militaires = sorted(Militaire.objects.all(), key=lambda m: m.grade_order())
    return render(request, "REGEN/militaire.html", {"militaires": militaires})

def militaire_detail(request, pk):
    militaire = get_object_or_404(Militaire, pk=pk)
    EXCLUDE = {"id", "photo_de_profil", "nomComplet", "grade", "positionADMIN", "diplome"}
    details = {}
    for f in militaire._meta.get_fields():
        if f.concrete and not f.many_to_many and f.name not in EXCLUDE:
            try:
                value = getattr(militaire, f.name)
            except Exception:
                value = ""
            label = f.verbose_name.title() if getattr(f, "verbose_name", None) else f.name
            details[label] = value
    return render(request, "REGEN/detail.html", {"militaire": militaire, "details": details})

def carriere_detail(request, militaire_id):
    carriere = get_object_or_404(Carriere, militaire__id=militaire_id)
    return render(request, "REGEN/dossier_campagne.html", {"carriere": carriere})


# ============================================================
# VUES PDF
# ============================================================

def formation_militaires_pdf(request, formation_type, pk):
    formation_map = {
        'etatmajor': EtatMajor,
        'groupement': Groupement,
        'compagnie': Compagnie,
        'section': Section,
        'bureau': Bureau,
    }
    FormationModel = formation_map.get(formation_type.lower())
    if not FormationModel:
        raise ValueError("Type de formation invalide")

    formation = get_object_or_404(FormationModel, pk=pk)
    militaires_qs = formation.get_militaires()
    if not hasattr(militaires_qs, 'annotate'):
        militaires_qs = militaires_qs.all()

    militaires = militaires_qs.annotate(
        custom_grade_order=Case(
            *[When(grade=key, then=Value(value)) for key, value in GRADE_ORDER_MAPPING.items()],
            default=Value(999),
            output_field=IntegerField()
        )
    ).order_by('custom_grade_order', 'nomComplet')

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="militaires_{formation.nomFormation}_{pk}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()
    centered = ParagraphStyle(name="centered", parent=styles["Normal"], alignment=1)

    elements.append(build_header())
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"<b>{formation.nomFormation}</b>", styles["Title"]))
    commandant_label = getattr(formation, "commandant", getattr(formation, "chef_de_bureau", "Non défini"))
    elements.append(Paragraph(f"Commandant : {commandant_label}", centered))
    elements.append(Spacer(1, 20))

    data = [["Grade", "Nom Complet", "Position"]]
    for m in militaires:
        data.append([m.grade, m.nomComplet, m.positionADMIN or "Inconnu"])
    elements.append(styled_table(data, [100, 200, 150], header_bg="#0b3b66"))

    doc.build(elements, onFirstPage=add_watermark, onLaterPages=add_watermark)
    return response

def militaire_pdf(request, pk):
    militaire = get_object_or_404(Militaire, pk=pk)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="fiche_militaire_{militaire.pk}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()
    centered = ParagraphStyle(name="centered", parent=styles["Normal"], alignment=1)

    # === HEADER ===
    elements.append(build_header())
    elements.append(Spacer(1, 20))

    # === PHOTO DE PROFIL ===
    photo_path = os.path.join(settings.MEDIA_ROOT, str(militaire.photo_de_profil)) if militaire.photo_de_profil else None
    if photo_path and os.path.exists(photo_path):
        circle_photo = make_circle(photo_path, size=120, name=f"tmp_photo_{militaire.pk}.png")
        photo = Image(circle_photo, width=120, height=120)
        photo.hAlign = "CENTER"
        elements.append(photo)

    # === INFOS PRINCIPALES ===
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"<b>{militaire.nomComplet}</b>", styles["Title"]))
    elements.append(Paragraph(f"Grade : {militaire.grade}", centered))
    elements.append(Paragraph(f"Position : {militaire.positionADMIN}", centered))
    elements.append(Spacer(1, 20))

    # === TABLEAU DES AUTRES CHAMPS ===
    data = [["Renseignement", "Information"]]
    EXCLUDE = {"id", "photo_de_profil", "nomComplet", "grade", "positionADMIN", "diplome"}

    for f in militaire._meta.get_fields():
        if f.concrete and not f.many_to_many and f.name not in EXCLUDE:
            try:
                value = getattr(militaire, f.name)
            except Exception:
                value = ""
            label = f.verbose_name.title() if getattr(f, "verbose_name", None) else f.name
            data.append([label, str(value)])

    max_col1 = max([stringWidth(str(row[0]), "Helvetica", 10) for row in data]) + 20
    max_col2 = max([stringWidth(str(row[1]), "Helvetica", 10) for row in data]) + 20
    col_widths = [max_col1, max_col2]

    table = styled_table(data, col_widths, header_bg="#0b3b66")
    table.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "LEFT")]))
    elements.append(table)

    # === BUILD PDF ===
    doc.build(elements, onFirstPage=add_watermark, onLaterPages=add_watermark)
    return response

def carriere_pdf(request, militaire_id):
    carriere = get_object_or_404(Carriere, militaire__id=militaire_id)
    militaire = carriere.militaire

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="dossier_campagne_{militaire.pk}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()
    centered = ParagraphStyle(name="centered", parent=styles["Normal"], alignment=1)

    # === HEADER ===
    elements.append(build_header())
    elements.append(Spacer(1, 20))

    # === TITRE ===
    elements.append(Paragraph("<b>Dossier de campagne</b>", styles["Title"]))
    elements.append(Spacer(1, 10))

    # === PHOTO DE PROFIL ===
    photo_path = os.path.join(settings.MEDIA_ROOT, str(militaire.photo_de_profil)) if militaire.photo_de_profil else None
    if photo_path and os.path.exists(photo_path):
        circle_photo = make_circle(photo_path, size=120, name=f"tmp_photo_{militaire.pk}.png")
        photo = Image(circle_photo, width=120, height=120)
        photo.hAlign = "CENTER"
        elements.append(photo)

    # === INFOS MILITAIRE ===
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"<b>{militaire.grade} {militaire.nomComplet}</b>", centered))
    elements.append(Paragraph(f"Position administrative : {militaire.positionADMIN}", centered))
    elements.append(Spacer(1, 20))

    # === DOCUMENTS ===
    elements.append(Paragraph("📑 Documents", styles["Heading2"]))
    docs_data = [["Description", "Date d'ajout"]]
    documents = carriere.documents.all()
    if documents.exists():
        for document in documents:
            docs_data.append([document.description, document.date_obtention.strftime("%d/%m/%Y")])
    else:
        docs_data.append(["Aucun document ajouté.", ""])
    elements.append(styled_table(docs_data, [300, 150]))
    elements.append(Spacer(1, 20))

    # === ÉVÉNEMENTS ===
    elements.append(Paragraph("📜 Événements", styles["Heading2"]))
    evt_data = [["Date", "Type", "Description"]]
    evenements = carriere.evenements.all()
    if evenements.exists():
        for evt in evenements:
            desc = evt.description or ""
            desc = desc[:40] + "..." if len(desc) > 40 else desc
            evt_data.append([
                evt.date_evenement.strftime("%d/%m/%Y"),
                evt.get_type_evenement_display(),
                desc
            ])
    else:
        evt_data.append(["—", "—", "Aucun événement enregistré"])
    elements.append(styled_table(evt_data, [100, 150, 200]))

    # === BUILD PDF ===
    doc.build(elements, onFirstPage=add_watermark, onLaterPages=add_watermark)
    return response
