from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["avatar", "alias", "bio"]

        widgets = {
            "avatar": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
            "alias": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Nombre que aparecerá en tus artículos",
                    "maxlength": 80,
                }
            ),
            "bio": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "maxlength": 299,
                    "placeholder": "Cuéntales a los lectores un poco sobre ti.",
                }
            ),
        }

    def clean_bio(self):
        bio = self.cleaned_data.get("bio", "")
        if len(bio) > 299:
            raise forms.ValidationError(
                "La biografía no puede superar los 299 caracteres."
            )
        return bio