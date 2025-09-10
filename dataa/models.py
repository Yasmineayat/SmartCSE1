import os
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from PyPDF2 import PdfReader 

def validate_pdf_file(value):
    ext = os.path.splitext(value.name)[1]
    valid_extensions = ['.pdf']
    if not ext.lower() in valid_extensions:
        raise ValidationError('Seuls les fichiers PDF sont acceptés.')
    
    # Vérifier la taille du fichier (max 10 Mo)
    if value.size > 10 * 1024 * 1024:
        raise ValidationError('La taille du fichier ne doit pas dépasser 10 Mo.')

class Document(models.Model):
    """Modèle pour stocker les informations sur les documents PDF téléversés."""
    DOCUMENT_TYPES = [
        ('official', 'Document Officiel'),
        ('secondary', 'Document Secondaire'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField('Titre', max_length=255)
    document_type = models.CharField('Type de document', max_length=20, choices=DOCUMENT_TYPES)
    file = models.FileField('Fichier PDF', upload_to='documents/%Y/%m/%d/', validators=[validate_pdf_file])
    uploaded_at = models.DateTimeField('Date de téléversement', auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='uploaded_documents')
    content = models.TextField('Contenu extrait', blank=True, null=True)
    page_count = models.PositiveIntegerField('Nombre de pages', default=0)
    file_size = models.PositiveIntegerField('Taille du fichier (octets)', default=0)
    
    class Meta:
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Si le fichier a changé, mettre à jour les métadonnées
        if self.file:
            self.file_size = self.file.size
            
            # Extraire le contenu du PDF
            try:
                pdf_reader = PdfReader(self.file)
                self.page_count = len(pdf_reader.pages)
                
                # Extraire le texte de chaque page
                text = []
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
                
                self.content = '\n\n'.join(text)
            except Exception as e:
                print(f"Erreur lors de la lecture du PDF: {e}")
                self.content = ""
        
        super().save(*args, **kwargs)

class DocumentComparison(models.Model):
    """Modèle pour stocker les résultats de la comparaison entre deux documents."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField('Titre de la comparaison', max_length=255)
    official_document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='official_comparisons')
    secondary_document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='secondary_comparisons')
    created_at = models.DateTimeField('Date de création', auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='document_comparisons')
    similarity_score = models.FloatField('Score de similarité', null=True, blank=True)
    differences = models.JSONField('Différences', default=dict, blank=True)
    
    class Meta:
        verbose_name = 'Comparaison de documents'
        verbose_name_plural = 'Comparaisons de documents'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comparaison: {self.official_document.title} vs {self.secondary_document.title}"
    
    def compare_documents(self):
        """Compare le contenu des deux documents et met à jour les résultats."""
        from difflib import SequenceMatcher
        
        if not all([self.official_document.content, self.secondary_document.content]):
            return None
        
        # Calculer la similarité entre les deux textes
        text1 = self.official_document.content
        text2 = self.secondary_document.content
        
        # Calculer le score de similarité (0-1)
        similarity = SequenceMatcher(None, text1, text2).ratio()
        self.similarity_score = round(similarity * 100, 2)  # Convertir en pourcentage
        
        # Trouver les différences (simplifié pour l'exemple)
        # Dans une version plus avancée, on pourrait utiliser une bibliothèque comme difflib
        # pour obtenir des différences plus détaillées
        
        # Sauvegarder les résultats
        self.save()
        
        return {
            'similarity_score': self.similarity_score,
            'differences': self.differences
        }
