from django.urls import path

from .views_core import book_create, book_edit, home


urlpatterns = [
    path("", home, name="home"),
    path("manage/books/new/", book_create, name="book_create"),
    path("manage/books/<int:pk>/edit/", book_edit, name="book_edit"),
]
