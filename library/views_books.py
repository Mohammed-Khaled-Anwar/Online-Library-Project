from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.decorators import role_required

from .models import Book
from .search import BookSearchForm


def redirect_back(request, default):
    """Return to the page the button was on, but only if it is on this site."""
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect(default)


@role_required("user")
def catalogue(request):
    books = Book.objects.order_by("title", "pk")
    total = books.count()
    form = BookSearchForm(request.GET)
    if form.is_valid():
        books = form.filter(books)

    count = books.count()
    page_obj = Paginator(books, 12).get_page(request.GET.get("page"))
    search_params = request.GET.copy()
    search_params.pop("page", None)

    return render(
        request,
        "library/catalogue.html",
        {
            "books": page_obj,
            "page_obj": page_obj,
            "form": form,
            "count": count,
            "total": total,
            "search_query": search_params.urlencode(),
        },
    )


@role_required("user")
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "library/book_detail.html", {"book": book})


@require_POST
@role_required("user")
def borrow(request, pk):
    book = get_object_or_404(Book, pk=pk)
    # One conditional UPDATE: if two users click together, only one changes a row.
    changed = Book.objects.filter(pk=pk, status=Book.Status.AVAILABLE).update(
        status=Book.Status.BORROWED,
        borrowed_by=request.user,
        borrow_date=timezone.now(),
    )
    if changed:
        messages.success(request, f'You borrowed "{book.title}".')
    else:
        messages.error(request, f'"{book.title}" is already borrowed.')
    return redirect_back(request, "catalogue")


@require_POST
@role_required("user")
def return_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    # Filtering by borrowed_by means only the borrower can return the book.
    changed = Book.objects.filter(pk=pk, borrowed_by=request.user).update(
        status=Book.Status.AVAILABLE,
        borrowed_by=None,
        borrow_date=None,
    )
    if changed:
        messages.success(request, f'You returned "{book.title}".')
    else:
        messages.error(request, "You can only return a book you borrowed.")
    return redirect_back(request, "my_books")


@role_required("user")
def my_books(request):
    books = Book.objects.filter(borrowed_by=request.user).order_by("-borrow_date")
    return render(request, "library/my_books.html", {"books": books})


@role_required("admin")
def manage_books(request):
    books = Book.objects.select_related("borrowed_by").order_by("pk")
    return render(
        request,
        "library/manage_books.html",
        {
            "books": books,
            "total": books.count(),
            "available": books.filter(status=Book.Status.AVAILABLE).count(),
            "borrowed": books.filter(status=Book.Status.BORROWED).count(),
        },
    )


@require_POST
@role_required("admin")
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    # Delete only while still Available, even if someone borrows it right now.
    deleted, _ = Book.objects.filter(pk=pk, status=Book.Status.AVAILABLE).delete()
    if deleted:
        messages.success(request, f'"{book.title}" was deleted.')
    else:
        messages.error(
            request,
            f'"{book.title}" is borrowed, so it cannot be deleted until it is returned.',
        )
    return redirect("manage_books")
