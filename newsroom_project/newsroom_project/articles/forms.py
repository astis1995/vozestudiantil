from django import forms
from .models import Article, DonationPage


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article

        fields = [
            "title",
            "subtitle",
            "category",
            "cover",
            "body",
            "ad_image",
            "ad_url",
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

            "ad_image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),

            "ad_url": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "https://... o donaciones (opcional)",
            }),

            "body": forms.Textarea(attrs={
                "class": "form-control editor-body",
                "rows": 18,
                "placeholder": "Escribe aquí el artículo. Separa cada párrafo con una línea en blanco.",
            }),
        }


class DonationPageForm(forms.ModelForm):
    class Meta:
        model = DonationPage
        fields = ["title", "body"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "body": forms.Textarea(attrs={
                "class": "form-control editor-body", "rows": 12,
            }),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("El título no puede estar vacío.")
        return title

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if not body:
            raise forms.ValidationError("El contenido no puede estar vacío.")
        return body
