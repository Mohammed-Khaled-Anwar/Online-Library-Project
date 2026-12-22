from django.urls import path

from . import views_books


urlpatterns = [
    path("books/", views_books.catalogue, name="catalogue"),
    path("books/<int:pk>/", views_books.book_detail, name="book_detail"),
    path("books/<int:pk>/borrow/", views_books.borrow, name="borrow"),
    path("books/<int:pk>/return/", views_books.return_book, name="return_book"),
    path("my-books/", views_books.my_books, name="my_books"),
    path("manage/books/", views_books.manage_books, name="manage_books"),
    path("manage/books/<int:pk>/delete/", views_books.book_delete, name="book_delete"),
]
