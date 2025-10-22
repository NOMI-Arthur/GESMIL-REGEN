import datetime
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Militaire(models.Model):
    #Les dropdown....
    GENDER = [
        ('Masculin','M'),
        ('Feminin','F'),
        ('autres','Autres'),
        ]
    REGION = [
        ('Adamaoua','ADAMAOUA'),
        ('Centre','CENTRE'),
        ('Est','EST'),
        ('ExtremeNord','EXTREME-NORD'),
        ('Littoral','LITTORAL'),
        ('Nord','NORD'),
        ('NordOuest','NORD-OUEST'),
        ('Ouest','OUEST'),
        ('SudOuest','SUD-OUEST'),
        ('Sud','SUD'),
    ]
    MATRIMONIALE = [
        ('marie','MARIE'),
        ('celibataire','C'),
        ('divorce','D'),
        ('veuf','VEUF'),
        ('autre','autres'),
    ]
    CATEGORIES = [
        ('officier','OFF'),
        ('sous_officier','S/OFF'),
        ('MDR','MDR'),
    ]
    RANK = [
        ('GA','Genarale d''armée'),
        ('GCA','Generale de corps d''armée'),
        ('GD','Generale de Division'),
        ('GB','Generale de Brigade'),
        ('COL','Colonel'),
        ('LCL','Lieutenant-Colonel'),
        ('CBA','Chef de Bataillon'),
        ('CNE','Capitaine'),
        ('LT','Lieutenant'),
        ('SS_LT','Sous Lieutenant'),
        ('Asp','Aspirant'),
        ('Major','Adjudant-Chef Major'),
        ('MP','Maitre Principale Major'),
        ('AC','Adjudant-Chef'),
        ('AT','Adjudant'),
        ('SC','Sergent-Chef'),
        ('MTRE','Maitre'),
        ('SGT','Sergent'),
        ('SM','Second Maitre'),
        ('CC','Caporal chef'),
        ('CAL','Caporal'),
        ('premier_classe','Soldat de 1ère classe'),
        ('deuxieme_classe','Soldat de 2ème classe'),
    ]
    POSITION = [
        ('present','PRESENT'),
        ('absent','ABSENT'),
        ('mission','MISSION'),
        ('mission_onu','MISSION ONU'),
        ('mission_rca','MISSION RCA'),
        ('mission_munisco','MISSION MUNISCO'),
        ('evasan','EVASAN'),
        ('malade','MALADE'),
        ('permission','PERMISSION'),
        ('stage','STAGE'),
        ('Detachement','DETACHEMENT'),
        ('Deserteur','DESERTEUR'),
        ('Repos','REPOS'),
        ('Locaux_discipline','PRISON'),
        ('Subsistant','SUBSISTANT'),
        ('ops','OPERATION'),
        ('ad','AD'),
        ('autres','autres'),
    ]
    NIVEAU_FONCTIONNEL = [
        ('division','DIVISION'),
        ('brigade','BRIGADE'),
        ('regiment','REGIMENT'),
        ('groupement','BATAILLON'),
        ('compagnie','COMPAGNIE'),
        ('section','SECTION'),
    ]
    APTITUDE_OPS = [
        ('apte','APTE'),
        ('inapte','INAPTE'),
    ]
    RMIA = [
        ('RMIA1','RMIA1'),
        ('RMIA2','RMIA2'),
        ('RMIA3','RMIA3'),
        ('RMIA4','RMIA4'),
        ('RMIA5','RMIA5'),
    ]
    
    photo_de_profil = models.ImageField(upload_to='photos_de_profil/', blank=True, null=True)
    nomComplet = models.CharField(max_length=150, verbose_name="Nom et prénom")
    grade = models.CharField(max_length=100, verbose_name="Grade", choices=RANK)
    sexe = models.CharField(max_length=10, choices=GENDER)
    dateNaissance = models.DateField(verbose_name="Date de naissance", blank=True, null=True)
    lieuNaissance = models.CharField(max_length=150, verbose_name="Lieu de Naissance", blank=True,null=True)
    regionOrigine = models.CharField(max_length=150, verbose_name="Région d'origine", choices=REGION, blank=True,null=True)
    departementOrigine = models.CharField(max_length=100, verbose_name="Département d'origine", blank=True,null=True)
    arrondissement = models.CharField(max_length=100,verbose_name="Arrondissement d'Origine", blank=True, null=True)
    situation_matrimoniale = models.CharField(max_length=100,choices=MATRIMONIALE, verbose_name="Situation Matrimoniale", blank=True, null=True)
    categorie = models.CharField(max_length=100, choices=CATEGORIES, verbose_name="Catégorie",  blank=True, null=True)
    matricule_incorporation = models.CharField(max_length=100,verbose_name="Matricule d'incorporation", null=True, blank=True)
    matricule_solde = models.CharField(max_length=100,verbose_name="Matricule solde", null=True, blank=True)
    numCIM = models.CharField(max_length=100,verbose_name="Numéro de CIM", null=True, blank=True)
    dateDernierReangagement = models.CharField(max_length=10, verbose_name="Date dernier réangagement", blank=True,null=True)
    dateProchainReangagement = models.CharField(max_length=10, verbose_name="Date prochain réangagement", blank=True,null=True)
    positionADMIN = models.CharField(verbose_name="Position Administrative", choices=POSITION, blank=True, null=True)
    dateEntreeService = models.DateField(verbose_name="Date d'entrée en service", blank=True,null=True)
    dateDepartRetraite = models.DateField(verbose_name="Date d'estimation de départ à la retraite", blank=True,null=True)
    anciennete = models.CharField(verbose_name="Ancienneté", blank=True,null=True,max_length=29)
    echelon = models.CharField(verbose_name="Echelon au grade", blank=True,null=True)
    datenominationEchelon = models.DateField(verbose_name="Date de nomination à l'échélon", blank=True,null=True)
    avancement = models.CharField(max_length=100, default="Néant", verbose_name="Avancement Attendu", blank=True,null=True)
    compter = models.CharField(verbose_name="Pour compter du", blank=True,null=True,max_length=30)
    diplome_civile = models.CharField(max_length=100, verbose_name="Diplôme Civile plus élévé", blank=True,null=True)
    domaine = models.CharField(max_length=100, verbose_name="Domaine", blank=True,null=True)
    formationInitiale = models.CharField(max_length=100, verbose_name="Ecole Militaire ou CI de Formation Initiale", blank=True,null=True)
    specialiteMilitaire = models.CharField(max_length=100, verbose_name="Spécialité Militaire", blank=True,null=True)
    diplomeMilitaire = models.CharField(max_length=100, verbose_name="Diplôme Militaire le plus élévé", blank=True,null=True)
    obtentionDiplome = models.DateField(verbose_name="Date d'obtention du dipôme", blank=True,null=True)
    stageMilitaireOBLIG = models.CharField(max_length=100, verbose_name="Prochain stage Militaire obligatoire", blank=True,null=True)
    compterStageOBLIG = models.DateField(verbose_name="Pour compter du", blank=True,null=True)
    autreFormations = models.CharField(max_length=150, verbose_name="Autres formations", blank=True,null=True)
    emploiActuelle = models.CharField(max_length=150, default="SERVICE GENERALE", verbose_name="Emploi actuelle", blank=True,null=True)
    niveauFonct = models.CharField(max_length=150, verbose_name="Niveau Fonctionnel", choices=NIVEAU_FONCTIONNEL, blank=True,null=True)
    dateNominationEmploi = models.DateField(verbose_name="Date de nomination à l'emploi", blank=True,null=True)

    section = models.ForeignKey(
        'Section',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Section"
    )
    bureau = models.ForeignKey(
        'Bureau',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Bureau"
    )

    dateAffectation  = models.CharField(verbose_name="Date d'Affectation", blank=True,null=True,max_length=15)
    regionMilitaire = models.CharField(max_length=150,verbose_name="RMIA",choices=RMIA,blank=True,null=True)
    p_Emploi = models.CharField(max_length=150,verbose_name="Pôle d'emploi",blank=True,null=True,default="REGIMENT")
    garnison = models.CharField(max_length=150,verbose_name="Garnison",blank=True,null=True,default="Douala")
    pays = models.CharField(max_length=150,verbose_name="PAYS",blank=True,null=True,default="CAMEROUN")
    emploi_precedent = models.CharField(max_length=150,verbose_name="Emploi précédent",blank=True,null=True,default="SERVICE GENERALE")
    formations = models.CharField(max_length=30,verbose_name="Formation",blank=True,null=True,default="21°REGEN")
    garnison_Emploi_precedent = models.CharField(max_length=150,verbose_name="Garnison Emploi Précédent", default="Douala",blank=True,null=True)
    aptitude_ops = models.CharField(max_length=150,choices=APTITUDE_OPS,verbose_name="Aptitude Opérationnelle",blank=True,null=True)
    ops_encours = models.CharField(max_length=150,verbose_name="Opération en cours", default="EMERGENCE 2",blank=True,null=True)
    date_Engagement = models.CharField(verbose_name="Date d'engagement", blank=True,null=True,max_length=15)
    ops_effectue_precedemment = models.CharField(max_length=150,verbose_name="Dernière Opération effectuer", default="EMERGENCE 2",blank=True,null=True)
    periode_ops_effectue_precedemment = models.CharField(max_length=150,verbose_name="Dernière Opération effectuer (période)",blank=True,null=True)
    decoration_obtenue = models.CharField(max_length=150, default="Néant",verbose_name="Décoration obtenue",blank=True,null=True)
    decoration_sollicite= models.CharField(max_length=150, default="Néant",verbose_name="Décoration sollicitées",blank=True,null=True)
    Punition_active = models.CharField(max_length=150, default="Néant",verbose_name="Punition active",blank=True,null=True)

    class Meta:
        app_label = 'REGEN'
        verbose_name_plural = 'Militaires'
        verbose_name = 'Militaire'
    
    
    def __str__(self): 
        nom = self.nomComplet   
        reponse = str(self.grade) + " " + str( nom if len(nom) <= 21 else nom[:20] ) + " position: " + str(self.positionADMIN)
        return reponse
    
    def grade_order(self):
        order = {
            'GA': 1, 'GCA': 2, 'GD': 3, 'GB': 4, 'COL': 5, 'LCL': 6,
            'CBA': 7, 'CNE': 8, 'LT': 9, 'SS_LT': 10, 'Asp': 11,
            'Major': 12, 'AC': 13, 'AT': 14, 'SC': 15, 'SGT': 16,
            'CC': 17, 'caporal': 18, 'premier_classe': 19, 'deuxieme_classe': 20,
            }
        return order.get(self.grade, 999)

    def clean(self):
        Validation: "un militaire ne peut être attaché qu'à UN niveau bas (section OU bureau)"
        if self.section and self.bureau:
            raise ValidationError("Un militaire ne peut pas être attaché à la fois à une section et à un bureau.")
        #if not self.section and not self.bureau:
            #   raise ValidationError("Un militaire doit être attaché à une section ou un bureau.")

    @property
    def formation_calculee(self):
        # Propriété calculée pour remplacer le field 'formation' (plus dynamique)
        if self.section:
            return self.section.compagnie.groupement.nomFormation  # Ou adapte selon besoin
        elif self.bureau:
            return self.bureau.etat_major.nomFormation
        return "Non attaché"

    # Méthodes helpers pour hiérarchie (utiles pour queries)
        @property
        def compagnie_calculee(self):
            return self.section.compagnie if self.section else None

        @property
        def groupement_calcule(self):
            return self.compagnie_calculee.groupement if self.compagnie_calculee else None

        @property
        def etat_major_calcule(self):
            return self.bureau.etat_major if self.bureau else None

class Commandant(models.Model):
    militaire = models.ForeignKey(
        Militaire,
        on_delete=models.CASCADE,
        verbose_name="Militaire concerné"
    )
    prime = models.IntegerField(verbose_name="Prime de présence",default=10000,null=True,blank=True)
    class Meta:
        app_label = 'REGEN'
        verbose_name_plural = 'Commandant'
        verbose_name = 'Commandants'
    #Comment afficher mon Commandant
    def __str__(self):
        return f"{self.militaire.grade} {self.militaire.nomComplet[:20]}"


class Formation(models.Model):
    nomFormation = models.CharField(max_length=150, verbose_name="Baptême", default="ETAT-MAJOR 21°REGEN")

    class Meta:
        abstract = True
    # Méthode abstraite à overrider pour calculer l'effectif
    def get_effectif(self):
        raise NotImplementedError("Sous-classes doivent implémenter get_effectif")

    # Méthode abstraite pour get_militaires (utilisée dans admin)
    def get_militaires(self):
        raise NotImplementedError("Sous-classes doivent implémenter get_militaires")

    # Save override pour updater effectif auto (appelle get_effectif)
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.effectif = self.get_effectif()  # Calcule après save
        super().save(*args, **kwargs)  # Resave avec effectif

    def __str__(self):
        return self.nomFormation[:25]

class EtatMajor(Formation):
    chef_etat_major = models.ForeignKey(
        Commandant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chef_etat_major",
        verbose_name="Chef d'état-major"
    )

    def get_effectif(self):
        return self.get_militaires().count()

    def get_militaires(self):
        return Militaire.objects.filter(bureau__etat_major=self)

    class Meta:
        app_label = 'REGEN'
        verbose_name = "État-major"
        verbose_name_plural = "États-majors"

class Groupement(Formation):
    commandant_de_groupement = models.ForeignKey(
        Commandant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commandant_de_groupement",
        verbose_name="Commandant de Groupement"
    )

    def get_effectif(self):
        return self.get_militaires().count()

    def get_militaires(self):
        return Militaire.objects.filter(section__compagnie__groupement=self)

    def __str__(self):
        return f"{self.nomFormation} ({self.commandant_de_groupement or 'Aucun commandant'})"

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Groupement"
        verbose_name_plural = "Groupements"
        ordering = ['nomFormation']

class Compagnie(Formation):
    commandant = models.ForeignKey(
        Commandant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="commandant_des_compagnies"
    )
    groupement = models.ForeignKey(Groupement, on_delete=models.CASCADE, related_name="compagnies")

    def get_effectif(self):
        return self.get_militaires().count()

    def get_militaires(self):
        return Militaire.objects.filter(section__compagnie=self)

    def __str__(self):
        return f"{self.nomFormation} - {self.groupement.nomFormation}"

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Compagnie"
        verbose_name_plural = "Compagnies"
        ordering = ['nomFormation']

class Section(Formation):
    commandant = models.ForeignKey(
        Commandant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chef_de_section"
    )
    compagnie = models.ForeignKey(Compagnie, on_delete=models.CASCADE, related_name="sections")
    # CHAMP TEMPORAIRE POUR LA SÉLECTION DANS L'ADMIN
    militaires_a_rattacher = models.ManyToManyField('Militaire',blank=True,verbose_name="Sélectionner les militaires à ajouter",related_name='+')
    def get_effectif(self):
        return self.get_militaires().count()

    def get_militaires(self):
        return Militaire.objects.filter(section=self)

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Section"
        verbose_name_plural = "Sections"
        ordering = ['nomFormation']

class Bureau(models.Model):
    BAPTEME_CHOICES = [
        ('B1', 'B1'),
        ('B2', 'B2'),
        ('B3', 'B3'),
        ('B4', 'B4'),
        ('B5', 'B5'),
    ]

    FONCTION_CHOICES = [
        ('Personnel','PERSONNEL'),
        ('Renseignement','RENSEIGNEMENT'),
        ('Operations','OPERATIONS'),
        ('Logistiques','LOGISTIQUES'),
        ('Transmissions','TRANSMISSIONS'),
    ]

    etat_major = models.ForeignKey(EtatMajor, on_delete=models.CASCADE, related_name="bureaux")
    chef_de_bureau = models.ForeignKey(Commandant, on_delete=models.SET_NULL, null=True,blank=True)
    nomFormation = models.CharField(max_length=2, choices=BAPTEME_CHOICES, verbose_name="Bureau")
    fonction = models.CharField(max_length=150, choices=FONCTION_CHOICES, verbose_name="Fonction")
   
    militaires_a_rattacher = models.ManyToManyField('Militaire',blank=True,verbose_name="Sélectionner les militaires à ajouter",related_name='+')

    def get_effectif(self):
            return Militaire.objects.filter(bureau=self).count()

    def get_militaires(self):
        return Militaire.objects.filter(bureau=self)

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Bureau"
        verbose_name_plural = "Bureaux"
        ordering = ['nomFormation']
    def __str__(self):
        return f"{self.get_nomFormation_display()} - {self.fonction}"


class Carriere(models.Model):

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Dossier de campagne"
        verbose_name_plural = "Dossiers de campagne"

    militaire = models.OneToOneField(
        "Militaire", on_delete=models.CASCADE, related_name="dossier_campagne"
    )
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dossier de campagne - {self.militaire.nomComplet}"

class DocumentDossier(models.Model):

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Numérisation de Document"
        verbose_name_plural = "Numérisation de Document"

    dossier = models.ForeignKey(
        Carriere, on_delete=models.CASCADE, related_name="documents"
    )
    fichier = models.FileField(upload_to="media/dossier_campagne/")
    description = models.CharField(max_length=255, blank=True, null=True)
    date_obtention = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"{self.description or 'Document'} ({self.dossier.militaire.nomComplet})"

class EvenementDossier(models.Model):

    class Meta:
        app_label = 'REGEN'
        verbose_name = "Evènementielle"
        verbose_name_plural = "Evènementielle"

    TYPE_CHOICES = [
        ("prise_service", "Prise de service militaire"),
        ("retraite", "Départ à la retraite"),
        ("promotion", "Promotion"),
        ("mariage", "Mariage"),
        ("distinction", "Distinction - Acte méritoire"),
        ("punition", "Punition"),
        ("affectation", "Affectation"),
        ("nomination", "Nomination"),
        ("mission", "Mission"),
        ("autre", "Autre"),
    ]

    dossier = models.ForeignKey(
        Carriere, on_delete=models.CASCADE, related_name="evenements"
    )
    type_evenement = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField()
    date_evenement = models.DateField()

    def __str__(self):
        return f"{self.get_type_evenement_display()} - {self.dossier.militaire.nomComplet}"