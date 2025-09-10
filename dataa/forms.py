from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from .models import Document

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        required=True,
        help_text="Une adresse email valide est requise pour la récupération de compte"
    )

    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Le mot de passe doit contenir au moins 8 caractères"
    )
    
    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text="Entrez le même mot de passe que précédemment, pour vérification."
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Nom d’utilisateur'
        })

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if len(password1) < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caractères")
        return password1

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError("Les mots de passe ne correspondent pas")
        return password2

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise ValidationError("Un utilisateur avec cette adresse email existe déjà")
        return email


class PDFUploadForm(forms.ModelForm):
    """
    Formulaire pour le téléversement de fichiers PDF.
    """
    class Meta:
        model = Document
        fields = ['title', 'document_type', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre du document',
                'required': 'required'
            }),
            'document_type': forms.HiddenInput(),
            'file': forms.FileInput(attrs={
                'accept': '.pdf',
                'class': 'd-none',
                'aria-label': 'Téléverser un fichier PDF',
                'required': 'required'
            })
        }
        labels = {
            'title': 'Titre',
            'file': 'Fichier PDF'
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['file'].validators = [FileExtensionValidator(allowed_extensions=['pdf'])]
    
    def clean_file(self):
        """
        Valide que le fichier est bien un PDF et ne dépasse pas 10 Mo.
        """
        file = self.cleaned_data.get('file')
        if file:
            # Vérifier la taille du fichier (max 10 Mo)
            if file.size > 10 * 1024 * 1024:  # 10 Mo en octets
                raise ValidationError("La taille du fichier ne doit pas dépasser 10 Mo.")
            
            # Vérifier le type MIME du fichier
            if not file.content_type == 'application/pdf':
                raise ValidationError("Seuls les fichiers PDF sont acceptés.")
                
        return file
    
    def save(self, commit=True):
        """
        Saves the form and sets the uploaded_by field to the current user.
        """
        instance = super().save(commit=False)
        if self.user:
            instance.uploaded_by = self.user
        
        # Si aucun titre n'est fourni, utiliser le nom du fichier sans l'extension
        if not instance.title and 'file' in self.cleaned_data:
            filename = self.cleaned_data['file'].name
            instance.title = filename.rsplit('.', 1)[0]  # Enlève l'extension
        
        if commit:
            instance.save()
        return instance
class UploadTxtForm(forms.Form):
    fichier = forms.FileField(
        label='Sélectionnez un fichier .txt',
        validators=[FileExtensionValidator(allowed_extensions=['txt'])],
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'})
    )
