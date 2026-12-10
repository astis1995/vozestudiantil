
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ArticleForm
from .models import Article
from .permissions import writer_required


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def get_user_role(user):
    """Obtiene el rol del usuario desde su perfil."""
    profile = getattr(user, "account_profile", None)
    return getattr(profile, "role", "reader")


def can_manage_article(user, article):
    """Determina si el usuario puede gestionar un artículo."""
    return (
        article.author_id == user.id
        or get_user_role(user) == "admin"
        or user.is_staff
    )


def save_article_with_featured(form):
    """
    Guarda el artículo y garantiza que solo exista
    un artículo seleccionado para portada.
    """
    with transaction.atomic():
        article = form.save(commit=False)

        if article.is_featured:
            Article.objects.filter(
                is_featured=True
            ).exclude(
                pk=article.pk
            ).update(is_featured=False)

        article.save()
        form.save_m2m()

    return article


# =========================================================
# PORTADA PÚBLICA
# =========================================================

def home(request):
    articles = (
        Article.objects
        .filter(
            status="published",
            is_archived=False,
        )
        .select_related("author", "author__account_profile")
        .order_by(
            "-is_featured",
            "-published_at",
            "-created_at",
        )
    )

    return render(
        request,
        "articles/home.html",
        {"articles": articles},
    )


# =========================================================
# DETALLE DE ARTÍCULO
# =========================================================

def article_detail(request, slug):
    article = get_object_or_404(
        Article.objects.select_related(
            "author",
            "author__account_profile",
        ),
        slug=slug,
        status="published",
        is_archived=False,
    )

    return render(
        request,
        "articles/detail.html",
        {"article": article},
    )


# =========================================================
# PANEL DE REDACCIÓN
# =========================================================

@writer_required
def dashboard(request):
    if request.user.is_staff or get_user_role(request.user) == "admin":
        articles = Article.objects.select_related("author").all()
    else:
        articles = Article.objects.filter(
            author=request.user
        ).select_related("author")

    articles = articles.order_by(
        "is_archived",
        "-updated_at",
    )

    return render(
        request,
        "articles/dashboard.html",
        {"articles": articles},
    )


# =========================================================
# CREAR ARTÍCULO
# =========================================================

@writer_required
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user

            if article.is_featured:
                with transaction.atomic():
                    Article.objects.filter(
                        is_featured=True
                    ).update(is_featured=False)

                    article.save()
                    form.save_m2m()
            else:
                article.save()
                form.save_m2m()

            messages.success(
                request,
                "Artículo guardado como borrador.",
            )

            return redirect("dashboard")

    else:
        form = ArticleForm()

    return render(
        request,
        "articles/editor.html",
        {
            "form": form,
            "heading": "Nuevo artículo",
        },
    )


# =========================================================
# EDITAR ARTÍCULO
# =========================================================

@writer_required
def article_edit(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
    )

    if not can_manage_article(request.user, article):
        messages.error(
            request,
            "Solo puedes editar tus propios artículos.",
        )
        return redirect("dashboard")

    if article.is_archived:
        messages.error(
            request,
            "No puedes editar un artículo archivado. Restáuralo primero.",
        )
        return redirect("dashboard")

    if request.method == "POST":
        form = ArticleForm(
            request.POST,
            request.FILES,
            instance=article,
        )

        if form.is_valid():
            save_article_with_featured(form)

            messages.success(
                request,
                "Cambios guardados.",
            )

            return redirect("dashboard")

    else:
        form = ArticleForm(instance=article)

    return render(
        request,
        "articles/editor.html",
        {
            "form": form,
            "heading": "Editar artículo",
            "article": article,
        },
    )


# =========================================================
# PUBLICAR ARTÍCULO
# =========================================================

@writer_required
@require_POST
def article_publish(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
    )

    if not can_manage_article(request.user, article):
        messages.error(
            request,
            "No puedes publicar artículos de otros escritores.",
        )
        return redirect("dashboard")

    if article.is_archived:
        messages.error(
            request,
            "No puedes publicar un artículo archivado. Restáuralo primero.",
        )
        return redirect("dashboard")

    article.status = "published"

    if not article.published_at:
        article.published_at = timezone.now()

    article.save(
        update_fields=[
            "status",
            "published_at",
            "updated_at",
        ]
    )

    messages.success(
        request,
        "Artículo publicado.",
    )

    return redirect("dashboard")


# =========================================================
# ARCHIVAR ARTÍCULO
# =========================================================

@writer_required
@require_POST
def article_archive(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
    )

    if not can_manage_article(request.user, article):
        messages.error(
            request,
            "No puedes archivar artículos de otros escritores.",
        )
        return redirect("dashboard")

    article.is_archived = True
    article.is_featured = False

    article.save(
        update_fields=[
            "is_archived",
            "is_featured",
            "updated_at",
        ]
    )

    messages.success(
        request,
        "Artículo archivado.",
    )

    return redirect("dashboard")


# =========================================================
# RESTAURAR ARTÍCULO
# =========================================================

@writer_required
@require_POST
def article_unarchive(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
    )

    if not can_manage_article(request.user, article):
        messages.error(
            request,
            "No puedes restaurar artículos de otros escritores.",
        )
        return redirect("dashboard")

    article.is_archived = False

    article.save(
        update_fields=[
            "is_archived",
            "updated_at",
        ]
    )

    messages.success(
        request,
        "Artículo restaurado.",
    )

    return redirect("dashboard")


# =========================================================
# ELIMINAR ARTÍCULO
# =========================================================

@writer_required
@require_POST
def article_delete(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
    )

    if not can_manage_article(request.user, article):
        messages.error(
            request,
            "No puedes eliminar artículos de otros escritores.",
        )
        return redirect("dashboard")

    article.delete()

    messages.success(
        request,
        "Artículo eliminado permanentemente.",
    )

    return redirect("dashboard")
