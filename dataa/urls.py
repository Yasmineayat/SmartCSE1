from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .views import dashboard_view, download_cleaned

app_name = 'dataa'

urlpatterns = [
    # Pages principales
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('compare-json/', views.compare_chemin_with_json_view, name='compare_chemin_with_json_view'),

    path('compare/', views.compare_documents_view, name='compare_documents_view'),
    # Upload & API
    path('upload/', views.upload_pdf_view, name='upload_pdf'),
    path('documents/', views.get_documents_view, name='get_documents'),
    path('download_cleaned/', views.download_cleaned, name='download_cleaned'),
    # API (optionnel si tu veux séparer les routes front/API)
    path('profile/', views.profile_view, name='profile'),  # ← ajoute ceci
    path('compare-json-old/', views.compare_chemin_with_json_view, name='compare_metier_with_json_view'),

]

# Pour servir les fichiers uploadés (PDFs)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
