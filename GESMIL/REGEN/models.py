import datetime
from django.db import models
from django.utils import timezone

class Militaire(models.Model):
    
    #Les dropdown....
    GENDER = [
        ('homme','homme'),
        ('femme','femme'),
        ('autres','autres'),
        ]
    REGION = [
        ('Adamaoua','Adamaoua'),
        ('Centre','Centre'),
        ('Est','Est'),
        ('ExtremeNord','Extreme-Nord'),
        ('Littoral','Littoral'),
        ('Nord','Nord'),
        ('NordOuest','Nord-Ouest'),
        ('Ouest','Ouest'),
        ('SudOuest','Sud-Ouest'),
        ('Sud','Sud'),
    ]
    MATRIMONIALE = [
        ('marie','Marié(e)'),
        ('celibataire','célibataire'),
        ('divorce','Divorcé'),
        ('veuf','veuf(ve)'),
        ('autre','autres'),
    ]
    CATEGORIES = [
        ('officier','Officier'),
        ('sous_officier','Sous-Officier'),
        ('MDR','Militaire du rang'),
    ]
    RANK = [
        ('Genarale_armee','Genarale armée'),
        ('Generale_corps_armee','Generale de corps armée'),
        ('Generale_division','Generale de Division'),
        ('Generale_Brigade','Generale de Brigade'),
        ('Colonel','Colonel'),
        ('LCL','Lieutenant-Colonel'),
        ('CBA','Chef de Bataillon'),
        ('Capitaine','Capitaine'),
        ('lieutenant','Lieutenant'),
        ('Sous_Lieutenant','Sous Lieutenant'),
        ('Aspirant','Aspirant'),
        ('major','Adjudant-Chef Major'),
        ('Adjudant_chef','Adjudant-Chef'),
        ('Adjudant','Adjudant'),
        ('sergent_chef','Sergent-Chef'),
        ('sergent','Sergent'),
        ('cc','Caporal chef'),
        ('caporal','Caporal'),
        ('premier_classe','Soldat de 1e classe'),
        ('deuxieme_classe','Soldat de 2e classe'),
    ]
    POSITION = [
        ('present','Present'),
        ('absent','Absent'),
        ('mission','Mission'),
        ('evasan','Evasan'),
        ('malade','Malade'),
        ('permission','Permission'),
        ('stage','Stage'),
        ('Detachement','Detachement'),
        ('Deserteur','Deserteur'),
        ('Repos','Repos'),
        ('Locaux_discipline','Locaux Disciplinaire/Prison'),
        ('Subsistant','Subsistant'),
        ('ops','Opération'),
        ('ad','AD'),
        ('autres','autres'),
    ]
    NIVEAU_FONCTIONNEL = [
        ('division','DIVISION'),
        ('brigade','BRIGADE'),
        ('regiment','REGIMENT'),
        ('groupement','GROUPEMENT/BATAILLON'),
        ('compagnie','COMPAGNIE/ESCADRON/BATTERIE'),
        ('section','SECTION/PELETON'),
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
    dateNaissance = models.DateField("Date de naissance")
    lieuNaissance = models.CharField(max_length=150, verbose_name="Lieu de Naissance", blank=True,null=True)
    regionOrigine = models.CharField(max_length=150, verbose_name="Région d'origine", choices=REGION, blank=True,null=True)
    departementOrigine = models.CharField(max_length=100, verbose_name="Département d'origine", blank=True,null=True)
    arrondissement = models.CharField(max_length=100,name="Arrondissement d'Origine", null=True)
    situation_matrimoniale = models.CharField(max_length=100,choices=MATRIMONIALE, verbose_name="Situation Matrimoniale", null=True)
    categorie = models.CharField(max_length=100, choices=CATEGORIES, name="Catégorie",  blank=True, null=True)
    matricule_incorporation = models.CharField(max_length=100,verbose_name="Matricule d'incorporation", null=True, blank=True)
    matricule_solde = models.CharField(max_length=100,name="Matricule solde", null=True, blank=True)
    numCIM = models.CharField(max_length=100,verbose_name="Numéro de CIM", null=True, blank=True)
    dateDernierReangagement = models.DateField(verbose_name="Date dernier réangagement", blank=True,null=True)
    dateProchainReangagement = models.DateField(verbose_name="Date prochain réangagement", blank=True,null=True)
    positionADMIN = models.CharField(verbose_name="Position Administrative", choices=POSITION, blank=True, null=True)
    dateEntreeService = models.DateField(verbose_name="Date d'entrée en service", blank=True,null=True)
    dateDepartRetraite = models.DateField(verbose_name="Date d'estimation de départ à la retraite", blank=True,null=True)
    #anciennete = models.CharField(max_length=100, name="Ancienneté", verbose_name="AA-MM-JJ", blank=True,null=True)
    echelon = models.CharField(max_length=100, verbose_name="Echelon de grade", blank=True,null=True)
    datenominationEchelon = models.DateField(verbose_name="Date de nomination à l'échélon", blank=True,null=True)
    avancement = models.CharField(max_length=100, verbose_name="Avancement Attendu", blank=True,null=True)
    compter = models.DateField(verbose_name="Pour compter du", blank=True,null=True)
    diplome_civile = models.CharField(max_length=100, verbose_name="Diplôme Civile plus élévé", blank=True,null=True)
    diplome = models.FileField(upload_to='diplome/', blank=True,null=True)
    domaine = models.CharField(max_length=100, verbose_name="Domaine", blank=True,null=True)
    formationInitiale = models.CharField(max_length=100, verbose_name="Ecole Militaire ou CI de Formation Initiale", blank=True,null=True)
    specialiteMilitaire = models.CharField(max_length=100, verbose_name="Spécialité Militaire", blank=True,null=True)
    diplomeMilitaire = models.CharField(max_length=100, verbose_name="Diplôme Militaire le plus élévé", blank=True,null=True)
    obtentionDiplome = models.DateField(verbose_name="Date d'obtention du dipôme", blank=True,null=True)
    stageMilitaireOBLIG = models.CharField(max_length=100, verbose_name="Prochain stage Militaire obligatoire", blank=True,null=True)
    compterStageOBLIG = models.DateField(verbose_name="Pour compter du", blank=True,null=True)
    autreFormations = models.CharField(max_length=150, verbose_name="Autres formations", blank=True,null=True)
    emploiActuelle = models.CharField(max_length=150, verbose_name="Emploi actuelle", blank=True,null=True)
    niveauFonct = models.CharField(max_length=150, verbose_name="Niveau Fonctionnel", choices=NIVEAU_FONCTIONNEL, blank=True,null=True)
    #compagnie =
    #bataillon =
    #dateAffectation = models.DateField(verbose_name="Date d'affectation", blank=True,null=True)
    regionMilitaire = models.CharField(max_length=150,verbose_name="RMIA",choices=RMIA,blank=True,null=True)
    p_Emploi = models.CharField(max_length=150,verbose_name="Pôle d'emploi",blank=True,null=True,default="REGIMENT")
    garnison = models.CharField(max_length=150,verbose_name="Garnison",blank=True,null=True,default="Douala")
    pays = models.CharField(max_length=150,verbose_name="PAYS",blank=True,null=True,default="CAMEROUN")
    emploi_precedent = models.CharField(max_length=150,verbose_name="Emploi précédent",blank=True,null=True,default="SERVICE GENERALE")
    formation = models.CharField(max_length=150,verbose_name="Formation",blank=True,null=True,default="21e REGEN")
    garnison_Emploi_precedent = models.CharField(max_length=150,verbose_name="Garnison Emploi Précédent",blank=True,null=True)
    aptitude_ops = models.CharField(max_length=150,choices=APTITUDE_OPS,verbose_name="Aptitude Opérationnelle",blank=True,null=True)
    ops_encours = models.CharField(max_length=150,verbose_name="Opération en cours",blank=True,null=True)
    date_Engagement = models.DateField(verbose_name="Date d'engagement'", blank=True,null=True)
    ops_effectue_precedemment = models.CharField(max_length=150,verbose_name="Dernière Opération effectuer",blank=True,null=True)
    periode_ops_effectue_precedemment = models.CharField(max_length=150,verbose_name="Dernière Opération effectuer (période)",blank=True,null=True)
    decoration_obtenue = models.CharField(max_length=150,verbose_name="Décoration obtenue",blank=True,null=True)
    decoration_sollicite= models.CharField(max_length=150,verbose_name="Décoration sollicitées",blank=True,null=True)
    Punition_active = models.CharField(max_length=150,verbose_name="Punition active",blank=True,null=True)
    
    
    
    def __str__(self):
        return self.nomComplet