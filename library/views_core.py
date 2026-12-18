from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required

from .forms import BookForm
from .models import Book


def home(request):
    return render(request, "library/home.html")


@role_required("admin")
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.status = Book.Status.AVAILABLE
            book.borrowed_by = None
            book.borrow_date = None
            book.created_by = request.user
            book.save()
            messages.success(request, "Book added successfully.")
            return redirect("manage_books")
    else:
        form = BookForm()

    return render(
        request,
        "library/book_form.html",
        {"form": form, "form_mode": "create"},
    )


@role_required("admin")
def book_edit(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated successfully.")
            return redirect("manage_books")
    else:
        form = BookForm(instance=book)

    return render(
        request,
        "library/book_form.html",
        {"form": form, "book": book, "form_mode": "edit"},
    )
