import os
import pdfplumber
from .forms import UploadTxtForm
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Document, DocumentComparison
from django.core.files.storage import FileSystemStorage
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
import csv
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, Http404
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.db.models import Q
from .forms import CustomUserCreationForm, PDFUploadForm
from .models import Document, DocumentComparison
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
import csv
@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, 'Déconnexion réussie !')
        return redirect('dataa:home')
    return redirect('dataa:home')

def signup_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Inscription réussie ! Vous pouvez maintenant vous connecter.')
            return redirect('dataa:login')
        else:
            messages.error(request, 'Erreur lors de l\'inscription')
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {
        'form': form,
        'form_errors': form.errors
    })

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Connexion réussie !')
            return redirect('dataa:dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {
        'form': form,
        'form_errors': form.errors
    })

def home(request):
    return render(request, 'index.html')

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
import csv
import os

from django.shortcuts import render
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
import os
import csv
from django.shortcuts import render
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
import os

@login_required
def dashboard_view(request):
    context = {
        'current_date': timezone.now(),
        'doublons': [],
        'message_doublon': '',
        'download_url': None,
    }

    if request.method == 'POST' and 'metier_file' in request.FILES:
        uploaded_file = request.FILES['metier_file']

        # Sauvegarde temporaire du fichier txt
        file_path = default_storage.save('temp/metier_uploaded.txt', uploaded_file)
        full_path = os.path.join(default_storage.location, file_path)

        # Lecture du fichier ligne par ligne
        seen = set()
        uniques = []
        doublons = []

        with open(full_path, 'r', encoding='utf-8') as infile:
            for line in infile:
                cleaned_line = line.strip()
                if cleaned_line:
                    if cleaned_line not in seen:
                        seen.add(cleaned_line)
                        uniques.append(cleaned_line)
                    else:
                        doublons.append(cleaned_line)

        # Sauvegarde du fichier nettoyé
        cleaned_file_name = 'temp/metier_cleaned.txt'
        cleaned_file_path = os.path.join(default_storage.location, cleaned_file_name)

        with open(cleaned_file_path, 'w', encoding='utf-8') as outfile:
            for line in uniques:
                outfile.write(line + '\n')

        # Mise à jour du contexte
        if doublons:
            context["doublons"] = doublons
            context["message_doublon"] = f"{len(doublons)} doublon(s) détecté(s) et supprimé(s)."
        else:
            context["message_doublon"] = "✅ Aucun doublon détecté dans le fichier."

        context["download_url"] = '/dashboard/download_cleaned/'

    return render(request, 'dashboard.html', context)

@login_required
def download_cleaned(request):
    cleaned_file_name = 'temp/metier_cleaned.txt'
    cleaned_file_path = os.path.join(default_storage.location, cleaned_file_name)

    if default_storage.exists(cleaned_file_name):
        return FileResponse(open(cleaned_file_path, 'rb'), as_attachment=True, filename='metier_cleaned.txt')
    else:
        raise Http404("Le fichier nettoyé n'existe pas.")

# 🔹 Vue : Upload AJAX d’un fichier PDF
@login_required
def upload_pdf_view(request):
    if request.method == 'POST':
        fichier_pdf = request.FILES.get('fichier')
        document_type = request.POST.get('document_type') 

        if fichier_pdf and document_type in ['official', 'secondary']:
            # Supprimer l'ancien document s'il existe
            Document.objects.filter(uploaded_by=request.user, document_type=document_type).delete()

            # Sauvegarde du nouveau fichier
            doc = Document.objects.create(
                file=fichier_pdf,
                uploaded_by=request.user,
                document_type=document_type,
                title=fichier_pdf.name
            )
            return JsonResponse({'success': True, 'message': 'Fichier téléchargé avec succès', 'doc_id': doc.id})
        else:
            return JsonResponse({'success': False, 'message': 'Données manquantes ou type invalide'}, status=400)

    return JsonResponse({'success': False, 'message': 'Méthode non autorisée'}, status=405)


# 🔹 Vue : Récupérer les documents de l’utilisateur
@login_required
def get_documents_view(request):
    documents = Document.objects.filter(uploaded_by=request.user)
    data = [
        {
            'id': doc.id,
            'title': doc.title,
            'uploaded_at': doc.uploaded_at.strftime('%d/%m/%Y %H:%M'),
            'document_type': doc.document_type
        }
        for doc in documents
    ]
    return JsonResponse(data, safe=False)
import os
import csv
import json
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse, FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.storage import default_storage
from django.views.decorators.http import require_http_methods
from .forms import CustomUserCreationForm, PDFUploadForm
from .models import Document, DocumentComparison
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
import re
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
import pdfplumber
from .models import Document, DocumentComparison
from django.conf import settings
def extract_pdf_names_from_metier(lines):
    pdf_names = set()
    reader = csv.DictReader(lines, delimiter='|')  # anciennement ;
    for row in reader:
        nom_pdf = row.get('Nom du PDF', '').strip()
        if nom_pdf.endswith('.pdf'):
            pdf_names.add(nom_pdf)
    return pdf_names





def compare_documents_view(request):
    if request.method == 'POST' and 'fichier1' in request.FILES and 'fichier2' in request.FILES:
        fichier1 = request.FILES['fichier1']
        fichier2 = request.FILES['fichier2']

        # Lire les fichiers en tant que lignes
        lignes1 = fichier1.read().decode('utf-8').splitlines()
        lignes2 = fichier2.read().decode('utf-8').splitlines()



        # Déterminer quel fichier contient les chemins et lequel contient le tableau CSV
        if lignes1 and lignes1[0].startswith('/'):
            noms1 = extract_pdf_names_from_chemin(lignes1) 
            noms2 = extract_pdf_names_from_metier(lignes2)
        else:
            noms1 = extract_pdf_names_from_metier(lignes1)
            noms2 = extract_pdf_names_from_metier(lignes2)

        if noms1 == noms2:
            return JsonResponse({
                'success': True,
                'message': ' Les deux fichiers contiennent exactement les mêmes noms de fichiers PDF.',
                'differences': {}
            })

        # Identifier les différences
        diff1 = sorted(noms1 - noms2)
        diff2 = sorted(noms2 - noms1)

        differences = {}
        if diff1:
            differences['Présents dans fichier1 mais pas dans fichier2'] = diff1
        if diff2:
            differences['Présents dans fichier2 mais pas dans fichier1'] = diff2

        return JsonResponse({
            'success': True,
            'message': ' Des différences ont été détectées entre les noms de fichiers PDF.',
            'differences': differences
        })

    return JsonResponse({'success': False, 'message': 'Veuillez fournir deux fichiers .txt valides.'})
import os
import json
from django.http import JsonResponse

def extract_pdf_names_from_chemin_txt(lignes_txt):
    """
    Extrait uniquement les noms de fichiers PDF à partir des chemins complets.
    Exemple : '/data/tgr/2024/T1/bulletin_paie_AYACHY_001.pdf'
    => 'bulletin_paie_AYACHY_001.pdf'
    """
    return {os.path.basename(ligne.strip()) for ligne in lignes_txt if ligne.strip()}

def extract_pdf_names_from_recap_json(json_data):
    """
    Extrait les noms de fichiers PDF depuis recap.json
    """
    data = json.loads(json_data)
    noms = set()

    # parcours récursif du JSON (selon ta structure recapitulatif > trimestres > attendus)
    for trimestre, contenu in data.get("recapitulatif", {}).get("trimestres", {}).items():
        attendus = contenu.get("attendus", [])
        noms.update(attendus)

    return noms


def compare_chemin_with_json_view(request):
    if request.method == 'POST' and 'chemin_file' in request.FILES and 'recap_file' in request.FILES:
        chemin_file = request.FILES['chemin_file']
        recap_file = request.FILES['recap_file']

        # Lecture chemin.txt
        lignes_txt = chemin_file.read().decode('utf-8').splitlines()
        noms_chemin = extract_pdf_names_from_chemin_txt(lignes_txt)

        # Lecture recap.json
        json_data = recap_file.read().decode('utf-8')
        noms_recap = extract_pdf_names_from_recap_json(json_data)

        print("PDFs dans chemin.txt :", noms_chemin)
        print("PDFs dans recap.json :", noms_recap)

        if noms_chemin == noms_recap:
            return JsonResponse({
                'success': True,
                'message': 'Tous les fichiers attendus sont présents dans chemin.txt.',
                'differences': {}
            })

        only_in_chemin = sorted(noms_chemin - noms_recap)
        only_in_recap = sorted(noms_recap - noms_chemin)

        differences = {}
        if only_in_chemin:
            differences['Présents dans chemin.txt mais pas dans recap.json'] = only_in_chemin
        if only_in_recap:
            differences['Attendus dans recap.json mais absents de chemin.txt'] = only_in_recap

        return JsonResponse({
            'success': True,
            'message': 'Des différences ont été détectées entre les fichiers.',
            'differences': differences
        })

    return JsonResponse({'success': False, 'message': 'Veuillez fournir un fichier chemin.txt et un recap.json valides.'})


@login_required
def profile_view(request):
    return render(request, 'profile.html', {'user': request.user})
def extract_pdf_names_from_chemin(lines):
    return set(os.path.basename(line.strip()) for line in lines if line.strip().endswith('.pdf'))


