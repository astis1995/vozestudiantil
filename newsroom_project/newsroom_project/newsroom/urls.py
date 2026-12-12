from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from articles import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", views.home, name="home"),
    path("articulo/<slug:slug>/", views.article_detail, name="article_detail"),
    path("donaciones/", views.donation_page, name="donation_page"),
    path("redaccion/donaciones/", views.donation_page_edit, name="donation_page_edit"),
    path("redaccion/", views.dashboard, name="dashboard"),
    path("redaccion/nuevo/", views.article_create, name="article_create"),
    path("redaccion/<int:pk>/editar/", views.article_edit, name="article_edit"),
    path("redaccion/<int:pk>/listo/", views.article_mark_ready, name="article_mark_ready"),
    path("redaccion/<int:pk>/reabrir/", views.article_reopen, name="article_reopen"),
    path("redaccion/<int:pk>/publicar/", views.article_publish, name="article_publish"),
    path("redaccion/<int:pk>/portada/", views.article_set_featured, name="article_set_featured"),
    path("redaccion/<int:pk>/eliminar/", views.article_delete, name="article_delete"),
    path("redaccion/<int:pk>/archivar/", views.article_archive, name="article_archive"),
    path("redaccion/<int:pk>/restaurar/", views.article_unarchive, name="article_unarchive"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
