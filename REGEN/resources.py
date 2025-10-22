import os
from datetime import datetime, date, timedelta

from import_export import resources, fields
from import_export.widgets import DateWidget
from django.conf import settings
from django.core.files import File as DjangoFile
from .models import Militaire

# Widget tolérant et robuste pour dates
class DotDateWidget(DateWidget):
    """
    Retourne toujours un objet datetime.date ou None.
    Accepte :
      - datetime.datetime, datetime.date
      - chaînes 'JJ.MM.AAAA', 'JJ-MM-AAAA', 'JJ/MM/AAAA', 'AAAA-MM-JJ'
      - valeurs numériques Excel serial (tentative)
    Lève ValueError si aucun format accepté.
    """
    def clean(self, value, row=None, *args, **kwargs):
        if value is None or (isinstance(value, str) and value.strip() == ''):
            return None

        # Déjà un date/datetime natif
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value

        # Normaliser la valeur en chaîne
        s = str(value).strip()

        # Formats acceptés (priorité aux formats locaux demandés)
        fmts = ['%d.%m.%Y', '%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d']
        for fmt in fmts:
            try:
                return datetime.strptime(s, fmt).date()
            except Exception:
                continue

        # Tentative : valeur numérique Excel serial
        try:
            n = float(s)
            base = datetime(1899, 12, 30)  # baseline Excel
            parsed = base + timedelta(days=n)
            return parsed.date()
        except Exception:
            pass

        raise ValueError(f"Date invalide: « {s} ». Formats acceptés: JJ.MM.AAAA, JJ-MM-AAAA, JJ/MM/AAAA, AAAA-MM-JJ")

# Mapping minimum entre libellés Excel possibles et codes RANK du modèle
GRADE_VARIANTS = {
    "GA": ["Génaral d'armée", "Genarale d'armée", "GA"],
    "GCA": ["Général de corps d'armée", "GCA"],
    "GD": ["Général de Division", "GD"],
    "GB": ["Général de Brigade", "GB"],
    "COL": ["Colonel", "COL"],
    "LCL": ["Lieutenant-Colonel", "LCL"],
    "CBA": ["Chef de Bataillon", "CBA"],
    "CNE": ["Capitaine", "CNE"],
    "LT": ["Lieutenant", "LT"],
    "SS_LT": ["Sous Lieutenant", "S/LT"],
    "Asp": ["Aspirant", "Asp"],
    "Major": ["Adjudant-Chef Major", "ACM", "Major"],
    "MP": ["Maitre Principale Major", "MP"],
    "AC": ["Adjudant-Chef", "AC"],
    "AT": ["Adjudant", "ADJT", "AT"],
    "SC": ["Sergent-Chef", "SC"],
    "SGT": ["Sergent", "SGT"],
    "MTRE": ["Maitre", "MTRE"],
    "SM": ["Second Maitre", "SM"],
    "CC": ["Caporal chef", "CC"],
    "CAL": ["Caporal", "CAL"],
    "premier_classe": ["Soldat de 1ère classe", "SLDT 1"],
    "deuxieme_classe": ["Soldat de 2ème classe", "SLDT 2"],
}
# construction du mapping plat (variante -> code)
GRADE_LABEL_TO_CODE = {variant: code for code, variants in GRADE_VARIANTS.items() for variant in variants}

############################# faisons pareil pour nos autres champs à dropdown   #############################
#1) commençons par le sexe
SEXE_VARIANTS = {'M': ['m','masculin','m.','M'], 'F': ['f','feminin','f.','F']}
SEXE_MAP = {v.lower(): k for k, variants in SEXE_VARIANTS.items() for v in variants}
#2) Puis la situation matrimoniale
SITUATION_VARIANTS = {'M': ['m','marié','marie','mariée'], 'C': ['c','celibataire','célibataire']}
SITUATION_MAP = {v.lower(): k for k, variants in SITUATION_VARIANTS.items() for v in variants}

#Une fonction pour normaliser les valeurs des dropdowns
def normalize_choice(value, mapping):
    if value is None: return None
    v = str(value).strip().lower()
    return mapping.get(v, value)

class MilitaireResource(resources.ModelResource):
    nomComplet = fields.Field(attribute='nomComplet', column_name='NOMS ET PRENOMS')
    grade = fields.Field(attribute='grade', column_name='GRADE')
    sexe = fields.Field(attribute='sexe', column_name='SEXE')

    #dateNaissance = fields.Field(attribute='dateNaissance',column_name='DATE NAISSANCE',widget=DotDateWidget())

    lieuNaissance = fields.Field(attribute='lieuNaissance', column_name='LIEU DE NAISSANCE')
    regionOrigine = fields.Field(attribute='regionOrigine', column_name="REGION D'ORIGINE")
    departementOrigine = fields.Field(attribute='departementOrigine', column_name="DEPARTEMENT D'ORIGINE")
    arrondissement = fields.Field(attribute='arrondissement', column_name="ARRONDISSEMENT D'ORIGINE")
    situation_matrimoniale = fields.Field(attribute='situation_matrimoniale', column_name="SITUATION MATRIMONIALE")
    categorie = fields.Field(attribute='categorie', column_name="CATEGORIE")
    matricule_incorporation = fields.Field(attribute='matricule_incorporation', column_name="MATRICULE INCORPORATION")
    matricule_solde = fields.Field(attribute='matricule_solde', column_name='MATRICULE SOLDE')
    numCIM = fields.Field(attribute='numCIM', column_name='N° CIM')

    # Les autres champs date sont volontairement commentés / désactivés ici
    # pour suivre ta demande "comment toute les dates excepté la date de naissance".
    # Si tu veux les réactiver plus tard, décommente et ajoute widget=DotDateWidget().

    # dateDernierReangagement = fields.Field(attribute='dateDernierReangagement', column_name='DATE DERNIER RENGAGEMENT', widget=DotDateWidget())
    # dateProchainReangagement = fields.Field(attribute='dateProchainReangagement', column_name='DATE PROCHAIN RENGAGEMENT', widget=DotDateWidget())
    positionADMIN = fields.Field(attribute='positionADMIN', column_name='POSITION ADMINISTRATIVE')
    # dateEntreeService = fields.Field(attribute='dateEntreeService', column_name='DATE ENTREE EN SERVICE', widget=DotDateWidget())
    # dateDepartRetraite = fields.Field(attribute='dateDepartRetraite', column_name='DATE ESTIMEE DE MISE A LA RETRAITE', widget=DotDateWidget())
    # anciennete = fields.Field(attribute='anciennete', column_name='ANCIENNETE DE SERVICE', widget=DotDateWidget())
    echelon = fields.Field(attribute='echelon', column_name='ECHELON DE GRADE')
    # datenominationEchelon = fields.Field(attribute='datenominationEchelon', column_name='DATE DE NOMINATION A ECHELON', widget=DotDateWidget())
    avancement = fields.Field(attribute='avancement', column_name='AVANCEMENT ATTENDU')
    # compter = fields.Field(attribute='compter', column_name='POUR COMPTER DU', widget=DotDateWidget())
    diplome_civile = fields.Field(attribute='diplome_civile', column_name='DIPLÔME CIVIL LE PLUS ELEVE')
    domaine = fields.Field(attribute='domaine', column_name='DOMAINE')
    formationInitiale = fields.Field(attribute='formationInitiale', column_name='ECOLE OU CI DE FORMATION INITIALE')
    specialiteMilitaire = fields.Field(attribute='specialiteMilitaire', column_name='SPECIALITE MILITAIRE')
    diplomeMilitaire = fields.Field(attribute='diplomeMilitaire', column_name=' DIPLÔME MILITAIRE LE PLUS ELEVE')
    # obtentionDiplome = fields.Field(attribute='obtentionDiplome', column_name='DATE OBTENTION DIPLÔME MILITAIRE', widget=DotDateWidget())
    stageMilitaireOBLIG = fields.Field(attribute='stageMilitaireOBLIG', column_name='PROCHAIN STAGE MILITAIRE OBLIGATOIRE')
    # compterStageOBLIG = fields.Field(attribute='compterStageOBLIG', column_name='A COMPTER DU', widget=DotDateWidget())
    autreFormations = fields.Field(attribute='autreFormations', column_name='AUTRES FORMATIONS')
    emploiActuelle = fields.Field(attribute='emploiActuelle', column_name='EMPLOI ACTUEL')
    niveauFonct = fields.Field(attribute='niveauFonct', column_name='NIVEAU FONCTIONNEL')
    # dateNominationEmploi = fields.Field(attribute='dateNominationEmploi', column_name="DATE NOMINATION A L'EMPLOI", widget=DotDateWidget())
    # compagnie = fields.Field(attribute='compagnie', column_name='COMPAGNIE')
    # bataillon = fields.Field(attribute='bataillon', column_name='BATAILLON')
    # dateAffectation = fields.Field(attribute='dateAffectation', column_name="DATE D'AFFECTATION DANS LA FORMATION", widget=DotDateWidget())
    regionMilitaire = fields.Field(attribute='regionMilitaire', column_name='RMIA')
    p_Emploi = fields.Field(attribute='p_Emploi', column_name="POLE D'EMPLOI")
    garnison = fields.Field(attribute='garnison', column_name='GARNISON')
    pays = fields.Field(attribute='pays', column_name='PAYS')
    emploi_precedent = fields.Field(attribute='emploi_precedent', column_name='EMPLOI PRECEDENT')
    formations = fields.Field(attribute='formation', column_name='FORMATION')
    garnison_Emploi_precedent = fields.Field(attribute='garnison_Emploi_precedent', column_name="GARNISON D'EMPLOI  PRECEDENTE")
    aptitude_ops = fields.Field(attribute='aptitude_ops', column_name='APTITUDE OPERATIONNELLE')
    ops_encours = fields.Field(attribute='ops_encours', column_name='OPERATION EN COURS')
    # date_Engagement = fields.Field(attribute='date_Engagement', column_name="DATE D'ENGAGEMENT", widget=DotDateWidget())
    ops_effectue_precedemment = fields.Field(attribute='ops_effectue_precedemment', column_name='DERNIERE OPERATION EFFECTUEE')
    # periode_ops_effectue_precedemment = fields.Field(attribute='periode_ops_effectue_precedemment', column_name='PERIODE')
    decoration_obtenue = fields.Field(attribute='decoration_obtenue', column_name='DECORATIONS OBTENUES')
    decoration_sollicite = fields.Field(attribute='decoration_sollicite', column_name='DECORATIONS SOLLICITEES')
    Punition_active = fields.Field(attribute='Punition_active', column_name='PUNITIONS ACTIVES')

    class Meta:
        model = Militaire
        skip_unchanged = True
        report_skipped = True
        use_transactions = True
        import_id_fields = ('nomComplet',)
        exclude = ('id', 'photo_de_profil',)

    def before_import_row(self, row, **kwargs):
        row['sexe'] = normalize_choice(row.get('SEXE'), SEXE_MAP) or ''
        row['situation_matrimoniale'] = normalize_choice(row.get('SITUATION MATRIMONIALE'), SITUATION_MAP) or ''

        """
        Normalise certains champs avant import :
         - normalise GRADE en code
         - convertit les valeurs datetime natives en objets date pour toutes les clés
           de type date SAUF 'DATE NAISSANCE' (on laisse la valeur brute pour dateNaissance,
           afin que le widget DotDateWidget() la gère comme tu le souhaites).
        """
        # Normaliser grade (colonne 'GRADE')
        g = row.get("GRADE") or row.get("Grade") or row.get("grade") or ""
        if g:
            g = str(g).strip()
            code = GRADE_LABEL_TO_CODE.get(g)
            row["GRADE"] = code if code else g

        # Liste de fragments d'en-têtes considérés comme champs date
        date_key_fragments = [
            'DATE ENTREE', 'DATE ESTIMEE', 'DATE DERNIER', 'DATE PROCHAIN',
            'DATE OBTENTION', 'DATE DE NOMINATION', 'POUR COMPTER', 'A COMPTER',
            "DATE NOMINATION A L'EMPLOI", "DATE D'AFFECTATION", "DATE D'ENGAGEMENT",
            'ANCIENNETE'
        ]
        for k in list(row.keys()):
            if not k:
                continue
            key_upper = k.upper()
            if key_upper == 'DATE NAISSANCE':
                # On ne touche pas à DATE NAISSANCE ici (user request)
                continue

            if any(fragment.upper() in key_upper for fragment in date_key_fragments):
                v = row.get(k)
                if isinstance(v, datetime):
                    row[k] = v.date()
                elif isinstance(v, date):
                    row[k] = v
                elif isinstance(v, str):
                    row[k] = v.strip()

    def import_row(self, row, instance_loader, **kwargs):
        # debug rapide: afficher la valeur brute reçue pour DATE NAISSANCE si besoin
        raw_dn = row.get('DATE NAISSANCE') or row.get('dateNaissance') or row.get('DATE NAISSANCE'.lower())
        # print("DEBUG dateNaissance raw:", repr(raw_dn), type(raw_dn))
        return super().import_row(row, instance_loader, **kwargs)

    def _norm(self, v):
        return v.strip() if isinstance(v, str) else v or ''

    def _composite_lookup(self, row):
        return {
            'nomComplet__iexact': self._norm(row.get('NOMS ET PRENOMS') or row.get('nomComplet') or row.get('nom')),
            'grade__iexact': self._norm(row.get('GRADE') or row.get('grade')),
            'lieuNaissance__iexact': self._norm(row.get('LIEU DE NAISSANCE') or row.get('lieuNaissance')),
            'regionOrigine__iexact': self._norm(row.get("REGION D'ORIGINE") or row.get('regionOrigine')),
            'departementOrigine__iexact': self._norm(row.get("DEPARTEMENT D'ORIGINE") or row.get('departementOrigine')),
            'arrondissement__iexact': self._norm(row.get("ARRONDISSEMENT D'ORIGINE") or row.get('arrondissement')),
        }

    def get_instance(self, instance_loader, row):
        # 1) tentative par nomComplet (import_id_fields)
        nom = self._norm(row.get('NOMS ET PRENOMS') or row.get('nomComplet') or row.get('nom'))
        if nom:
            qs = Militaire.objects.filter(nomComplet__iexact=nom)
            if qs.exists():
                return qs.first()

        # 2) fallback : recherche par clé composite (les mêmes champs personnels)
        lookup = {k: v for k, v in self._composite_lookup(row).items() if v not in (None, '')}
        if lookup:
            try:
                return Militaire.objects.get(**lookup)
            except Militaire.DoesNotExist:
                return None
            except Militaire.MultipleObjectsReturned:
                return Militaire.objects.filter(**lookup).order_by('pk').first()

        return None
