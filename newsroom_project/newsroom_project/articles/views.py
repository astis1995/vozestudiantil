import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ArticleForm, DonationPageForm
from .models import Article, DonationPage
from .permissions import get_user_role, writer_required


def is_editor(user):
    """Editors, admins and Django staff can manage the editorial workflow."""
    return get_user_role(user) in ("editor", "admin") or user.is_staff


def is_admin(user):
    return get_user_role(user) == "admin" or user.is_staff


def can_manage_article(user, article):
    """Writers manage their own articles; editors/admins manage all articles."""
    return article.author_id == user.id or is_editor(user)


def save_article_with_featured(form):
    with transaction.atomic():
        article = form.save(commit=False)
        if article.is_featured:
            Article.objects.filter(is_featured=True).exclude(pk=article.pk).update(
                is_featured=False
            )
        article.save()
        form.save_m2m()
    return article


def home(request):
    published = (
        Article.objects.filter(status="published", is_archived=False)
        .select_related("author", "author__account_profile")
    )
    featured_article = published.filter(is_featured=True).first()
    articles = published.exclude(is_featured=True).order_by("-published_at", "-created_at")

    return render(
        request,
        "articles/home.html",
        {
            "featured_article": featured_article,
            "articles": articles,
        },
    )


# Number of article-body characters to display before the in-article ad.
ARTICLE_AD_MIN_CHARACTERS = 1200


def normalize_ad_url(value):
    """Allow safe http(s) URLs, root-relative paths, or internal slugs."""
    value = (value or "").strip()
    if not value:
        return "", False

    if value.startswith(("https://", "http://")):
        URLValidator(schemes=["http", "https"])(value)
        return value, True

    if value.startswith("//") or "\\\\" in value or ".." in value:
        raise ValidationError(
            "Usa una URL http(s), una ruta interna o un slug válido."
        )

    if value.startswith("/"):
        if not re.fullmatch(r"/[A-Za-z0-9_/-]*", value):
            raise ValidationError(
                "La ruta interna contiene caracteres no permitidos."
            )
        return value, False

    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValidationError(
            "El slug interno solo puede contener letras, números, "
            "guiones y guiones bajos."
        )

    return f"/{value}/", False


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
        slug=slug,
        status="published",
        is_archived=False,
    )
    body_before_ad, body_after_ad = split_article_for_ad(article.body)
    ad_url, ad_url_external = normalize_ad_url(article.ad_url)

    return render(
        request,
        "articles/detail.html",
        {
            "article": article,
            "body_before_ad": body_before_ad,
            "body_after_ad": body_after_ad,
            "ad_url": ad_url,
            "ad_url_external": ad_url_external,
        },
    )


@writer_required
def dashboard(request):
    if is_editor(request.user):
        articles = Article.objects.select_related("author").all()
    else:
        articles = Article.objects.filter(author=request.user).select_related(
            "author"
        )

    articles = articles.order_by("is_archived", "status", "-updated_at")

    return render(
        request,
        "articles/dashboard.html",
        {
            "articles": articles,
            "is_editor": is_editor(request.user),
            "user_role": get_user_role(request.user),
        },
    )


@writer_required
def article_create(request):
    """
    Writers, editors and admins can create articles.
    Every newly created article starts as in_progress and is authored by
    the currently authenticated user.
    """
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                normalize_ad_url(form.cleaned_data.get("ad_url"))
            except ValidationError as exc:
                form.add_error("ad_url", exc)

            if not form.errors:
                article = form.save(commit=False)
                article.author = request.user
                article.status = "in_progress"
                article.is_featured = False

                # Save once to obtain the article ID. The model's upload_to
                # function can then store ad_image in its ID-specific folder.
                uploaded_ad = form.cleaned_data.get("ad_image")
                if uploaded_ad:
                    article.ad_image = None

                article.save()

                if uploaded_ad:
                    article.ad_image = uploaded_ad
                    article.save(update_fields=["ad_image"])

                form.save_m2m()
                messages.success(
                    request,
                    "Artículo guardado. Puedes continuar editándolo o marcarlo como listo.",
                )
                return redirect("dashboard")
    else:
        form = ArticleForm()

    return render(
        request,
        "articles/editor.html",
        {"form": form, "heading": "Nuevo artículo"},
    )


@writer_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if not can_manage_article(request.user, article):
        messages.error(request, "Solo puedes editar tus propios artículos.")
        return redirect("dashboard")

    if article.is_archived:
        messages.error(
            request,
            "No puedes editar un artículo archivado. Restáuralo primero.",
        )
        return redirect("dashboard")

    if article.status == "published" and not is_editor(request.user):
        messages.error(
            request,
            "Un artículo publicado debe ser devuelto por un editor para poder editarse.",
        )
        return redirect("dashboard")

    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)

        if form.is_valid():
            try:
                normalize_ad_url(form.cleaned_data.get("ad_url"))
            except ValidationError as exc:
                form.add_error("ad_url", exc)

            if not form.errors:
                save_article_with_featured(form)
                messages.success(request, "Cambios guardados.")
                return redirect("dashboard")
    else:
        form = ArticleForm(instance=article)

    return render(
        request,
        "articles/editor.html",
        {"form": form, "heading": "Editar artículo", "article": article},
    )


@writer_required
@require_POST
def article_mark_ready(request, pk):
    article = get_object_or_404(Article, pk=pk)

    # An editor may mark their own article as ready too. They cannot use
    # this action to mark another writer's article as ready.
    if article.author_id != request.user.id:
        messages.error(
            request,
            "Solo el autor puede marcar su artículo como listo.",
        )
    elif article.is_archived:
        messages.error(request, "Restaura el artículo antes de enviarlo a revisión.")
    elif article.status == "published":
        messages.error(request, "El artículo ya está publicado.")
    else:
        article.status = "ready"
        article.save(update_fields=["status", "updated_at"])
        messages.success(request, "Artículo marcado como listo para publicación.")

    return redirect("dashboard")


@writer_required
@require_POST
def article_reopen(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if article.author_id != request.user.id:
        messages.error(
            request,
            "Solo el autor puede cambiar el estado de trabajo de este artículo.",
        )
    elif article.is_archived or article.status == "published":
        messages.error(
            request,
            "Este artículo no se puede reabrir desde su estado actual.",
        )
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
        messages.error(
            request,
            "Solo un editor o administrador puede publicar artículos.",
        )
    elif article.is_archived:
        messages.error(
            request,
            "No puedes publicar un artículo archivado. Restáuralo primero.",
        )
    elif article.status != "ready":
        messages.error(
            request,
            "Solo puedes publicar artículos que estén marcados como listos.",
        )
    else:
        article.status = "published"
        if not article.published_at:
            article.published_at = timezone.now()
        article.save(
            update_fields=["status", "published_at", "updated_at"]
        )
        messages.success(request, "Artículo publicado.")

    return redirect("dashboard")


@writer_required
@require_POST
def article_archive(request, pk):
    article = get_object_or_404(Article, pk=pk)

    # Editors/admins can archive any article. Writers can archive only
    # articles they authored.
    if not (is_editor(request.user) or article.author_id == request.user.id):
        messages.error(request, "No puedes archivar artículos de otros escritores.")
    else:
        article.is_archived = True
        article.is_featured = False
        article.save(
            update_fields=["is_archived", "is_featured", "updated_at"]
        )
        messages.success(
            request,
            "Artículo archivado. Ya no aparece en el sitio público.",
        )

    return redirect("dashboard")


@writer_required
@require_POST
def article_unarchive(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if not (is_editor(request.user) or article.author_id == request.user.id):
        messages.error(request, "No puedes restaurar artículos de otros escritores.")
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


@writer_required
@require_POST
def article_set_featured(request, pk):
    """
    Select or remove the newspaper's single featured article.
    Only editors/admins can change the selection. Only published,
    non-archived articles can be featured.
    """
    if not is_editor(request.user):
        messages.error(
            request,
            "Solo un editor o administrador puede gestionar la portada.",
        )
        return redirect("dashboard")

    article = get_object_or_404(Article, pk=pk)

    if article.is_archived:
        messages.error(request, "No puedes destacar un artículo archivado.")
        return redirect("dashboard")

    if article.status != "published":
        messages.error(
            request,
            "Solo puedes colocar en portada un artículo publicado.",
        )
        return redirect("dashboard")

    if article.is_featured:
        article.is_featured = False
        article.save(update_fields=["is_featured", "updated_at"])
        messages.success(request, "El artículo fue retirado de la portada.")
    else:
        # Clear the previous selection and set the new one in one transaction.
        # This keeps the newspaper with at most one featured article.
        with transaction.atomic():
            Article.objects.filter(is_featured=True).update(is_featured=False)
            Article.objects.filter(pk=article.pk).update(
                is_featured=True,
                updated_at=timezone.now(),
            )
        messages.success(
            request,
            "Artículo seleccionado como noticia principal de la portada.",
        )

    return redirect("dashboard")


@login_required
def donation_page_edit(request):
    if not (is_editor(request.user) or is_admin(request.user)):
        messages.error(
            request,
            "Solo editores y administradores pueden modificar la página de donaciones.",
        )
        return redirect("home")

    page, _ = DonationPage.objects.get_or_create(pk=1)

    if request.method == "POST":
        form = DonationPageForm(request.POST, instance=page)

        if form.is_valid():
            page = form.save(commit=False)
            page.updated_by = request.user
            page.save()
            messages.success(request, "La página de donaciones fue actualizada.")
            return redirect("donation_page")
    else:
        form = DonationPageForm(instance=page)

    return render(
        request,
        "articles/donation_page_edit.html",
        {"form": form, "page": page},
    )


def donation_page(request):
    page, _ = DonationPage.objects.get_or_create(pk=1)
    return render(request, "articles/donation_page.html", {"page": page})
