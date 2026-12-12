from django.contrib import admin
from .models import Article, DonationPage


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "is_archived", "updated_at")
    list_filter = ("status", "is_archived", "category")
    search_fields = ("title", "body", "author__username")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(DonationPage)
class DonationPageAdmin(admin.ModelAdmin):
    list_display = ("title", "updated_at", "updated_by")
    readonly_fields = ("updated_at", "updated_by")

    def save_model(self, request, obj, form, change):
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
