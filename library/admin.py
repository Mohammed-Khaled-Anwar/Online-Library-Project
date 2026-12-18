from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "status",
        "borrowed_by",
        "created_by",
    )
    list_filter = ("category", "status")
    search_fields = ("title", "author", "description")
