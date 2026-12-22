from django import forms

from .models import Book


class BookSearchForm(forms.Form):
    """Inputs of the catalogue search. Every field is optional."""

    title = forms.CharField(
        required=False,
        label="Book title",
        widget=forms.TextInput(
            attrs={"type": "search", "placeholder": "e.g. The Great Gatsby"}
        ),
    )
    author = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={"type": "search", "placeholder": "e.g. Jane Austen"}
        ),
    )
    category = forms.ChoiceField(
        required=False,
        choices=[("", "All categories")] + Book.Category.choices,
    )
    availability = forms.ChoiceField(
        required=False,
        choices=[("", "All books")] + Book.Status.choices,
    )

    def filter(self, books):
        """Apply each filled-in field, one filter() at a time."""
        data = self.cleaned_data
        if data["title"]:
            books = books.filter(title__icontains=data["title"])
        if data["author"]:
            books = books.filter(author__icontains=data["author"])
        if data["category"]:
            books = books.filter(category=data["category"])
        if data["availability"]:
            books = books.filter(status=data["availability"])
        return books
