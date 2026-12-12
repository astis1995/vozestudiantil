from django import forms
from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article

        fields = [
            "title",
            "subtitle",
            "category",
            "cover",
            "body",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Título del artículo",
            }),

            "subtitle": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Resumen breve que aparece bajo el título",
            }),

            "category": forms.Select(attrs={
                "class": "form-select",
            }),

            "cover": forms.ClearableFileInput(attrs={
                "class": "form-control",
            }),

            "body": forms.Textarea(attrs={
                "class": "form-control editor-body",
                "rows": 18,
                "placeholder": "Escribe aquí el artículo. Separa cada párrafo con una línea en blanco.",
            }),
        }
