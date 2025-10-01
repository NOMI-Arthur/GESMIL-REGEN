from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from django.contrib.staticfiles import finders
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from django.conf import settings
import os
from PIL import Image as PILImage, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

from .models import Militaire


# Create your views here.
def index(request):
    return render(request, "REGEN/index.html")


def militaire(request):
    militaires = Militaire.objects.all()
    return render(request, "REGEN/militaire.html", {"militaires": militaires})

def add_watermark(canv, doc):
    """Ajoute un filigrane diagonale."""
    canv.saveState()
    canv.setFont("Helvetica-Bold", 80)
    canv.setFillColorRGB(0.7, 0.7, 0.7)  # gris clair
    canv.translate(A4[0] / 2, A4[1] / 2)
    canv.rotate(45)
    canv.drawCentredString(0, 0, "Génie Militaire")
    canv.restoreState()


def make_circle(image_path, size=100, name="tmp.png"):
    """Crée une image circulaire temporaire unique pour le PDF."""
    im = PILImage.open(image_path).convert("RGBA")
    im = im.resize((size, size), PILImage.LANCZOS)

    mask = PILImage.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size, size), fill=255)

    im.putalpha(mask)

    temp_path = os.path.join(settings.MEDIA_ROOT, name)
    im.save(temp_path, "PNG")
    return temp_path


def militaire_pdf(request, pk):
    from .models import Militaire
    militaire = get_object_or_404(Militaire, pk=pk)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="fiche_militaire_{militaire.pk}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()
    centered = ParagraphStyle(name="centered", parent=styles["Normal"], alignment=1)

    # === HEADER ===
    logo_path = finders.find("images/logo1.jpg")
    if logo_path and os.path.exists(logo_path):
        circle_logo = make_circle(logo_path, size=80, name="tmp_logo.png")
        logo = Image(circle_logo, width=80, height=80)
    else:
        logo = ""

    header_data = [
        [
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
        ]
    ]
    header_table = Table(header_data, colWidths=[220, 80, 220])
    header_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    elements.append(header_table)
    elements.append(Spacer(1, 20))

    # === PHOTO DE PROFIL ===
    photo_path = os.path.join(settings.MEDIA_ROOT, str(militaire.photo_de_profil)) if militaire.photo_de_profil else None
    if photo_path and os.path.exists(photo_path):
        circle_photo = make_circle(photo_path, size=120, name=f"tmp_photo_{militaire.pk}.png")
        photo = Image(circle_photo, width=120, height=120)
        photo.hAlign = "CENTER"
        elements.append(photo)

    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"<b>{militaire.nomComplet}</b>", styles["Title"]))
    elements.append(Paragraph(f"Grade : {militaire.grade}", centered))
    elements.append(Paragraph(f"Position : {militaire.positionADMIN}", centered))
    elements.append(Spacer(1, 20))

    # === TABLEAU DES AUTRES CHAMPS ===
    data = [["Champ", "Valeur"]]
    EXCLUDE = {"id", "photo_de_profil", "nomComplet", "grade", "positionADMIN", "diplome"}

    for f in militaire._meta.get_fields():
        if f.concrete and not f.many_to_many and f.name not in EXCLUDE:
            try:
                value = getattr(militaire, f.name)
            except Exception:
                value = ""
            data.append([f.verbose_name.title() if getattr(f, "verbose_name", None) else f.name, str(value)])

    # largeur dynamique
    from reportlab.pdfbase.pdfmetrics import stringWidth
    max_col1 = max([stringWidth(str(row[0]), "Helvetica", 10) for row in data]) + 20
    max_col2 = max([stringWidth(str(row[1]), "Helvetica", 10) for row in data]) + 20
    col_widths = [max_col1, max_col2]

    table = Table(data, colWidths=col_widths)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3b66")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ]
        )
    )
    elements.append(table)

    doc.build(elements, onFirstPage=add_watermark, onLaterPages=add_watermark)
    return response

def militaire_detail(request, pk):
    militaire = get_object_or_404(Militaire, pk=pk)

    EXCLUDE = {"id", "photo_de_profil"}
    details = {}
    for f in militaire._meta.get_fields():
        if f.concrete and not f.many_to_many and f.name not in EXCLUDE:
            try:
                value = getattr(militaire, f.name)
            except Exception:
                value = ""
            details[f.verbose_name.title() if getattr(f, "verbose_name", None) else f.name] = value

    return render(request, "REGEN/detail.html", {"militaire": militaire, "details": details})
