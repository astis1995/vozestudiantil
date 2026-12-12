from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ArticleForm
from .models import Article
from .permissions import writer_required, get_user_role


def is_editor(user):
    return get_user_role(user) in ("editor", "admin") or user.is_staff


def is_admin(user):
    return get_user_role(user) == "admin" or user.is_staff


def can_manage_article(user, article):
    return article.author_id == user.id or is_editor(user)


def save_article_with_featured(form):
    with transaction.atomic():
        article = form.save(commit=False)
        if article.is_featured:
            Article.objects.filter(is_featured=True).exclude(pk=article.pk).update(is_featured=False)
        article.save()
        form.save_m2m()
    return article


def home(request):
    articles = (
        Article.objects.filter(status="published", is_archived=False)
        .select_related("author", "author__account_profile")
        .order_by("-is_featured", "-published_at", "-created_at")
    )
    return render(request, "articles/home.html", {"articles": articles})


# Number of article-body characters to display before the in-article ad.
# Change this value to adjust the ad placement threshold.
ARTICLE_AD_MIN_CHARACTERS = 1200


def split_article_for_ad(body, threshold=ARTICLE_AD_MIN_CHARACTERS):
    """
    Split the article after the first full stop at or beyond the threshold.
    If the article is too short (or has no later full stop), keep the whole
    article before the ad so the ad is displayed at the end.
    """
    body = body or ""

    if len(body) <= threshold:
        return body, ""

    sentence_end = body.find(".", threshold)

    if sentence_end == -1:
        return body, ""

    split_at = sentence_end + 1
    return body[:split_at], body[split_at:]


def article_detail(request, slug):
    article = get_object_or_404(
        Article.objects.select_related("author", "author__account_profile"),
        slug=slug, status="published", is_archived=False,
    )
    body_before_ad, body_after_ad = split_article_for_ad(article.body)

    return render(request, "articles/detail.html", {
        "article": article,
        "body_before_ad": body_before_ad,
        "body_after_ad": body_after_ad,
    })


@writer_required
def dashboard(request):
    if is_editor(request.user):
        articles = Article.objects.select_related("author").all()
    else:
        articles = Article.objects.filter(author=request.user).select_related("author")
    articles = articles.order_by("is_archived", "status", "-updated_at")
    return render(request, "articles/dashboard.html", {
        "articles": articles,
        "is_editor": is_editor(request.user),
        "user_role": get_user_role(request.user),
    })


@writer_required
def article_create(request):
    if get_user_role(request.user) == "editor":
        messages.error(request, "Los editores revisan y publican artículos; solo los escritores crean artículos.")
        return redirect("dashboard")
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.status = "in_progress"
            article.is_featured = False
            article.save()
            form.save_m2m()
            messages.success(request, "Artículo guardado. Puedes continuar editándolo o marcarlo como listo.")
            return redirect("dashboard")
    else:
        form = ArticleForm()
    return render(request, "articles/editor.html", {"form": form, "heading": "Nuevo artículo"})


@writer_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_manage_article(request.user, article):
        messages.error(request, "Solo puedes editar tus propios artículos.")
        return redirect("dashboard")
    if get_user_role(request.user) == "editor" and article.author_id != request.user.id:
        messages.error(request, "El editor puede revisar y publicar, pero la edición corresponde al escritor.")
        return redirect("dashboard")
    if article.is_archived:
        messages.error(request, "No puedes editar un artículo archivado. Restáuralo primero.")
        return redirect("dashboard")
    if article.status == "published" and not is_editor(request.user):
        messages.error(request, "Un artículo publicado debe ser devuelto por un editor para poder editarse.")
        return redirect("dashboard")
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            save_article_with_featured(form)
            messages.success(request, "Cambios guardados.")
            return redirect("dashboard")
    else:
        form = ArticleForm(instance=article)
    return render(request, "articles/editor.html", {
        "form": form, "heading": "Editar artículo", "article": article,
    })


@writer_required
@require_POST
def article_mark_ready(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if is_editor(request.user) or article.author_id != request.user.id:
        messages.error(request, "Solo el escritor propietario puede enviar este artículo a revisión.")
    elif article.is_archived:
        messages.error(request, "Restaura el artículo antes de enviarlo a revisión.")
    elif article.status == "published":
        messages.error(request, "El artículo ya está publicado.")
    else:
        article.status = "ready"
        article.save(update_fields=["status", "updated_at"])
        messages.success(request, "Artículo enviado a revisión editorial.")
    return redirect("dashboard")


@writer_required
@require_POST
def article_reopen(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if is_editor(request.user) or article.author_id != request.user.id:
        messages.error(request, "Solo el escritor propietario puede cambiar el estado de trabajo.")
    elif article.is_archived or article.status == "published":
        messages.error(request, "Este artículo no se puede reabrir desde su estado actual.")
    else:
        article.status = "in_progress"
        article.save(update_fields=["status", "updated_at"])
        messages.success(request, "Artículo marcado como en proceso.")
    return redirect("dashboard")


@writer_required
@require_POST
def article_publish(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not is_editor(request.user):
        messages.error(request, "Solo un editor o administrador puede publicar artículos.")
    elif article.is_archived:
        messages.error(request, "No puedes publicar un artículo archivado. Restáuralo primero.")
    elif article.status != "ready":
        messages.error(request, "Solo puedes publicar artículos que el escritor haya marcado como listos.")
    else:
        article.status = "published"
        if not article.published_at:
            article.published_at = timezone.now()
        article.save(update_fields=["status", "published_at", "updated_at"])
        messages.success(request, "Artículo publicado.")
    return redirect("dashboard")


@writer_required
@require_POST
def article_archive(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_manage_article(request.user, article):
        messages.error(request, "No puedes archivar artículos de otros escritores.")
    elif get_user_role(request.user) == "editor" and article.author_id != request.user.id:
        messages.error(request, "El editor no puede archivar artículos de los escritores.")
    else:
        article.is_archived = True
        article.is_featured = False
        article.save(update_fields=["is_archived", "is_featured", "updated_at"])
        messages.success(request, "Artículo archivado.")
    return redirect("dashboard")


@writer_required
@require_POST
def article_unarchive(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not can_manage_article(request.user, article):
        messages.error(request, "No puedes restaurar artículos de otros escritores.")
    elif get_user_role(request.user) == "editor" and article.author_id != request.user.id:
        messages.error(request, "El editor no puede restaurar artículos de los escritores.")
    else:
        article.is_archived = False
        article.save(update_fields=["is_archived", "updated_at"])
        messages.success(request, "Artículo restaurado.")
    return redirect("dashboard")


@writer_required
@require_POST
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if not (article.author_id == request.user.id or is_admin(request.user)):
        messages.error(request, "No puedes eliminar artículos de otros escritores.")
    else:
        article.delete()
        messages.success(request, "Artículo eliminado permanentemente.")
    return redirect("dashboard")
