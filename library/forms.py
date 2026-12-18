from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ("title", "author", "category", "description")
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "Enter book title",
                    "minlength": 2,
                    "maxlength": 100,
                }
            ),
            "author": forms.TextInput(
                attrs={
                    "placeholder": "Enter author name",
                    "pattern": r"[A-Za-z .-]+",
                    "title": "Use letters, spaces, periods, or hyphens.",
                    "maxlength": 100,
                }
            ),
            "category": forms.Select(),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Enter book description",
                    "rows": 4,
                    "minlength": 20,
                    "maxlength": 500,
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        for field_name in ("title", "author", "description"):
            value = cleaned_data.get(field_name)
            if value is not None:
                cleaned_data[field_name] = value.strip()
        return cleaned_data
