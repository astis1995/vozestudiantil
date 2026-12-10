from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import ArticleForm
from .models import Article
from .permissions import writer_required

def home(request):
    articles = Article.objects.filter(status="published").select_related("author")
    return render(request, "articles/home.html", {"articles": articles})

def article_detail(request, slug):
    article = get_object_or_404(Article.objects.select_related("author"), slug=slug, status="published")
    return render(request, "articles/detail.html", {"article": article})

@writer_required
def dashboard(request):
    role = getattr(getattr(request.user, "profile", None), "role", "reader")
    if request.user.is_staff or role == "admin":
        articles = Article.objects.select_related("author").all()
    else:
        articles = Article.objects.filter(author=request.user)
    return render(request, "articles/dashboard.html", {"articles": articles})

@writer_required
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, "Artículo guardado como borrador.")
            return redirect("dashboard")
    else:
        form = ArticleForm()
    return render(request, "articles/editor.html", {"form": form, "heading": "Nuevo artículo"})

@writer_required
def article_edit(request, pk):
    article = get_object_or_404(Article, pk=pk)
    role = getattr(getattr(request.user, "profile", None), "role", "reader")
    if article.author_id != request.user.id and role != "admin" and not request.user.is_staff:
        messages.error(request, "Solo puedes editar tus propios artículos.")
        return redirect("dashboard")
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, "Cambios guardados.")
            return redirect("dashboard")
    else:
        form = ArticleForm(instance=article)
    return render(request, "articles/editor.html", {"form": form, "heading": "Editar artículo", "article": article})

@writer_required
def article_publish(request, pk):
    article = get_object_or_404(Article, pk=pk)
    role = getattr(getattr(request.user, "profile", None), "role", "reader")
    if article.author_id != request.user.id and role != "admin" and not request.user.is_staff:
        messages.error(request, "No puedes publicar artículos de otros escritores.")
    else:
        article.status = "published"
        if not article.published_at:
            article.published_at = timezone.now()
        article.save()
        messages.success(request, "Artículo publicado.")
    return redirect("dashboard")

@writer_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk)
    role = getattr(getattr(request.user, "profile", None), "role", "reader")
    if article.author_id != request.user.id and role != "admin" and not request.user.is_staff:
        messages.error(request, "No puedes eliminar artículos de otros escritores.")
    elif request.method == "POST":
        article.delete()
        messages.success(request, "Artículo eliminado.")
    return redirect("dashboard")
