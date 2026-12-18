from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import include, path, reverse

from library.forms import BookForm
from library.models import Book


def stub_view(request):
    return HttpResponse("stub")


urlpatterns = [
    path("", include("library.urls_core")),
    path("stub/catalogue/", stub_view, name="catalogue"),
    path("stub/manage/", stub_view, name="manage_books"),
    path("stub/login/", stub_view, name="login"),
    path("stub/signup/", stub_view, name="signup"),
    path("stub/logout/", stub_view, name="logout"),
    path("stub/my-books/", stub_view, name="my_books"),
]


User = get_user_model()


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class BookModelTests(TestCase):
    def test_valid_book_passes_model_validation(self):
        book = Book(
            title="A valid title",
            author="Jane Doe-Smith",
            category=Book.Category.SCIENCE,
            description="This description is long enough.",
        )

        book.full_clean()

    def test_invalid_title_author_and_description_are_rejected(self):
        invalid_books = [
            Book(
                title="A",
                author="Jane Doe",
                category=Book.Category.SCIENCE,
                description="This description is long enough.",
            ),
            Book(
                title="A valid title",
                author="Jane123",
                category=Book.Category.SCIENCE,
                description="This description is long enough.",
            ),
            Book(
                title="A valid title",
                author="Jane Doe",
                category=Book.Category.SCIENCE,
                description="Too short",
            ),
        ]

        for book in invalid_books:
            with self.subTest(book=book):
                with self.assertRaises(ValidationError):
                    book.full_clean()


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class BookFormTests(TestCase):
    def test_form_contains_only_user_editable_fields(self):
        form = BookForm()

        self.assertEqual(
            list(form.fields),
            ["title", "author", "category", "description"],
        )
        self.assertNotIn("status", form.fields)
        self.assertNotIn("borrowed_by", form.fields)
        self.assertNotIn("borrow_date", form.fields)
        self.assertNotIn("created_by", form.fields)

    def test_valid_form_trims_text_values(self):
        form = BookForm(
            data={
                "title": "  A valid title  ",
                "author": " Jane Doe ",
                "category": "Science",
                "description": "  This description is long enough.  ",
            }
        )

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["title"], "A valid title")
        self.assertEqual(form.cleaned_data["author"], "Jane Doe")

    def test_invalid_form_reports_server_side_errors(self):
        form = BookForm(
            data={
                "title": "A",
                "author": "Jane123",
                "category": "Science",
                "description": "Short",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("title", form.errors)
        self.assertIn("author", form.errors)
        self.assertIn("description", form.errors)


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class HomePageTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="home_admin",
            password="password",
            role=User.Role.ADMIN,
        )
        self.user = User.objects.create_user(
            username="home_user",
            password="password",
            role=User.Role.USER,
        )

    def test_guest_sees_guest_home_actions(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Browse books")
        self.assertContains(response, "Create an account")
        self.assertNotContains(response, "Manage books")

    def test_user_sees_user_home_actions(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Browse books")
        self.assertContains(response, "Catalogue")
        self.assertContains(response, "My borrowed books")
        self.assertNotContains(response, "Add a book")

    def test_admin_sees_admin_home_actions(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manage books")
        self.assertContains(response, "Add a book")
        self.assertContains(response, "Maintain the collection")
        self.assertNotContains(response, "Browse the catalogue")


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class BookEntryViewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="entry_admin",
            password="password",
            role=User.Role.ADMIN,
        )
        self.user = User.objects.create_user(
            username="entry_user",
            password="password",
            role=User.Role.USER,
        )
        self.create_url = reverse("book_create")

    def test_admin_can_open_create_page(self):
        self.client.force_login(self.admin)

        response = self.client.get(self.create_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "library/book_form.html")

    def test_admin_can_create_book_with_managed_defaults(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            self.create_url,
            {
                "title": "Created through Django",
                "author": "Jane Doe",
                "category": "Science",
                "description": "A sufficiently long description.",
            },
        )

        book = Book.objects.get(title="Created through Django")
        self.assertRedirects(response, reverse("manage_books"), fetch_redirect_response=False)
        self.assertEqual(book.status, Book.Status.AVAILABLE)
        self.assertIsNone(book.borrowed_by)
        self.assertIsNone(book.borrow_date)
        self.assertEqual(book.created_by, self.admin)

    def test_edit_preserves_managed_fields(self):
        book = Book.objects.create(
            title="Original title",
            author="Jane Doe",
            category=Book.Category.HISTORY,
            description="An original sufficiently long description.",
            status=Book.Status.BORROWED,
            borrowed_by=self.user,
            created_by=self.admin,
        )
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("book_edit", kwargs={"pk": book.pk}),
            {
                "title": "Updated title",
                "author": "Jane Doe",
                "category": "Science",
                "description": "An updated sufficiently long description.",
            },
        )

        book.refresh_from_db()
        self.assertRedirects(response, reverse("manage_books"), fetch_redirect_response=False)
        self.assertEqual(book.title, "Updated title")
        self.assertEqual(book.status, Book.Status.BORROWED)
        self.assertEqual(book.borrowed_by, self.user)
        self.assertEqual(book.created_by, self.admin)

    def test_non_admin_is_redirected_to_own_home(self):
        self.client.force_login(self.user)

        response = self.client.get(self.create_url)

        self.assertRedirects(response, reverse("catalogue"), fetch_redirect_response=False)

    def test_missing_book_returns_not_found(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("book_edit", kwargs={"pk": 999999}))

        self.assertEqual(response.status_code, 404)
