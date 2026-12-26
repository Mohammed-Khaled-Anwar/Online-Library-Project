from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import include, path, reverse

from library.models import Book


def stub(request):
    return HttpResponse()


# Stand-ins for Member B's pages, so these tests run without them.
urlpatterns = [
    path("accounts/login/", stub, name="login"),
    path("accounts/logout/", stub, name="logout"),
    path("accounts/signup/", stub, name="signup"),
    path("", include("config.urls")),
]


@override_settings(ROOT_URLCONF=__name__)
class BookPagesTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.reader = User.objects.create_user("reader", role="user")
        self.other = User.objects.create_user("other", role="user")
        self.admin = User.objects.create_user("boss", role="admin")
        self.book = Book.objects.create(
            title="Clean Code",
            author="Robert Martin",
            category="Technology",
            description="A handbook of agile software craftsmanship.",
        )

    def post(self, user, name, data=None):
        self.client.force_login(user)
        return self.client.post(reverse(name, args=[self.book.pk]), data or {})

    def test_search_combines_filters(self):
        self.client.force_login(self.reader)
        url = reverse("catalogue")
        hit = self.client.get(url, {"title": "clean", "category": "Technology"})
        miss = self.client.get(url, {"title": "clean", "category": "History"})
        self.assertEqual(hit.context["count"], 1)
        self.assertEqual(miss.context["count"], 0)

    def test_second_borrow_is_refused(self):
        self.post(self.reader, "borrow")
        self.post(self.other, "borrow")
        self.book.refresh_from_db()
        self.assertEqual(self.book.borrowed_by, self.reader)
        self.assertIsNotNone(self.book.borrow_date)

    def test_only_borrower_can_return(self):
        self.post(self.reader, "borrow")
        self.post(self.other, "return_book")
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, "Borrowed")
        self.post(self.reader, "return_book")
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, "Available")
        self.assertIsNone(self.book.borrowed_by)
        self.assertIsNone(self.book.borrow_date)

    def test_borrowed_book_cannot_be_deleted(self):
        self.post(self.reader, "borrow")
        self.post(self.admin, "book_delete")
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_available_book_can_be_deleted(self):
        self.post(self.admin, "book_delete")
        self.assertFalse(Book.objects.filter(pk=self.book.pk).exists())

    def test_actions_reject_get(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("borrow", args=[self.book.pk]))
        self.assertEqual(response.status_code, 405)

    def test_wrong_role_cannot_delete(self):
        self.post(self.reader, "book_delete")
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_unsafe_next_is_ignored(self):
        response = self.post(self.reader, "borrow", {"next": "https://example.com/"})
        self.assertRedirects(response, reverse("catalogue"))

    def test_pages_render(self):
        self.client.force_login(self.reader)
        self.post(self.reader, "borrow")
        for url in (reverse("catalogue"), reverse("my_books"),
                    reverse("book_detail", args=[self.book.pk])):
            self.assertContains(self.client.get(url), "Clean Code")
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse("manage_books")), "reader")

    def test_unknown_book_is_404(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("book_detail", args=[999]))
        self.assertEqual(response.status_code, 404)


@override_settings(ROOT_URLCONF=__name__)
class CatalogueAndListTests(TestCase):
    """Search validation, empty states, ownership in queries, admin list."""

    def setUp(self):
        User = get_user_model()
        self.reader = User.objects.create_user("reader", role="user")
        self.other = User.objects.create_user("other", role="user")
        self.admin = User.objects.create_user("boss", role="admin")
        self.gatsby = Book.objects.create(
            title="The Great Gatsby", author="F. Scott Fitzgerald",
            category="Classic literature",
            description="A classic novel about wealth and the American dream.",
        )
        self.cosmos = Book.objects.create(
            title="Cosmos", author="Carl Sagan", category="Science",
            description="A journey through the universe and our place in it.",
        )

    def test_search_ignores_case_and_matches_part_of_a_word(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"), {"author": "SAGAN"})
        self.assertEqual(response.context["count"], 1)
        response = self.client.get(reverse("catalogue"), {"title": "gats"})
        self.assertEqual(response.context["count"], 1)

    def test_availability_filter_combines_with_the_others(self):
        Book.objects.filter(pk=self.cosmos.pk).update(
            status="Borrowed", borrowed_by=self.other
        )
        self.client.force_login(self.reader)
        response = self.client.get(
            reverse("catalogue"), {"category": "Science", "availability": "Borrowed"}
        )
        self.assertEqual(response.context["count"], 1)
        response = self.client.get(
            reverse("catalogue"), {"category": "Science", "availability": "Available"}
        )
        self.assertEqual(response.context["count"], 0)

    def test_invalid_category_shows_an_error_and_does_not_crash(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"), {"category": "Hacking"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("category", response.context["form"].errors)
        self.assertContains(response, "field-error")

    def test_no_results_message_clear_link_and_kept_values(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"), {"title": "zzzz"})
        self.assertEqual(response.context["count"], 0)
        self.assertContains(response, "No books match your search")
        self.assertContains(response, "Clear all filters")
        self.assertContains(response, 'value="zzzz"')

    def test_catalogue_paginates_and_keeps_search_filters(self):
        for number in range(11):
            Book.objects.create(
                title=f"Page Book {number:02d}",
                author="Test Author",
                category="Technology",
                description="A sufficiently long description for this test book.",
            )

        self.client.force_login(self.reader)
        response = self.client.get(
            reverse("catalogue"),
            {"title": "Page", "category": "Technology", "page": "2"},
        )

        self.assertEqual(response.context["count"], 11)
        self.assertEqual(response.context["page_obj"].number, 1)
        self.assertEqual(len(response.context["page_obj"]), 11)
        self.assertNotContains(response, "Next")

        for number in range(12):
            Book.objects.create(
                title=f"Page Book Extra {number:02d}",
                author="Test Author",
                category="Technology",
                description="A sufficiently long description for this test book.",
            )
        response = self.client.get(
            reverse("catalogue"),
            {"title": "Page", "category": "Technology", "page": "2"},
        )
        self.assertEqual(response.context["count"], 23)
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertContains(response, "page=1")
        self.assertContains(response, "title=Page")
        self.assertContains(response, "category=Technology")

    def test_catalogue_invalid_page_uses_last_page(self):
        for number in range(12):
            Book.objects.create(
                title=f"Paged Book {number:02d}",
                author="Test Author",
                category="Technology",
                description="A sufficiently long description for this test book.",
            )

        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"), {"page": "999"})
        self.assertEqual(response.context["page_obj"].number, 2)

    def test_empty_catalogue_message(self):
        Book.objects.all().delete()
        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"))
        self.assertContains(response, "No books in the catalogue yet")

    def test_user_input_is_escaped(self):
        Book.objects.create(
            title="<script>alert(1)</script>", author="Ab", category="Fiction",
            description="A description that is long enough to be valid.",
        )
        self.client.force_login(self.reader)
        response = self.client.get(reverse("catalogue"))
        self.assertNotContains(response, "<script>alert(1)")
        self.assertContains(response, "&lt;script&gt;")

    def test_guest_and_wrong_role_are_redirected(self):
        self.assertEqual(self.client.get(reverse("catalogue")).status_code, 302)
        self.assertEqual(self.client.get(reverse("manage_books")).status_code, 302)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(reverse("manage_books")).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("catalogue")).status_code, 302)
        self.assertEqual(self.client.get(reverse("my_books")).status_code, 302)

    def test_my_books_lists_only_the_users_own_books(self):
        Book.objects.filter(pk=self.gatsby.pk).update(
            status="Borrowed", borrowed_by=self.reader
        )
        Book.objects.filter(pk=self.cosmos.pk).update(
            status="Borrowed", borrowed_by=self.other
        )
        self.client.force_login(self.reader)
        response = self.client.get(reverse("my_books"))
        self.assertEqual([b.pk for b in response.context["books"]], [self.gatsby.pk])

    def test_my_books_empty_state(self):
        self.client.force_login(self.reader)
        self.assertContains(self.client.get(reverse("my_books")), "No borrowed books yet")

    def test_detail_buttons_follow_the_book_state(self):
        url = reverse("book_detail", args=[self.gatsby.pk])
        self.client.force_login(self.reader)
        self.assertContains(self.client.get(url), "Borrow book")
        self.client.post(reverse("borrow", args=[self.gatsby.pk]))
        self.assertContains(self.client.get(url), "Return book")
        self.client.force_login(self.other)
        response = self.client.get(url)
        self.assertContains(response, "Currently borrowed")
        self.assertNotContains(response, "Return book")

    def test_borrowing_a_book_you_already_hold_changes_nothing(self):
        self.client.force_login(self.reader)
        self.client.post(reverse("borrow", args=[self.gatsby.pk]))
        first_date = Book.objects.get(pk=self.gatsby.pk).borrow_date
        self.client.post(reverse("borrow", args=[self.gatsby.pk]))
        self.assertEqual(Book.objects.get(pk=self.gatsby.pk).borrow_date, first_date)

    def test_returning_an_available_book_is_refused(self):
        self.client.force_login(self.reader)
        response = self.client.post(
            reverse("return_book", args=[self.gatsby.pk]), follow=True
        )
        self.assertContains(response, "only return a book you borrowed")
        self.assertEqual(Book.objects.get(pk=self.gatsby.pk).status, "Available")

    def test_unknown_book_is_404_for_every_action(self):
        self.client.force_login(self.reader)
        for name in ("borrow", "return_book"):
            self.assertEqual(self.client.post(reverse(name, args=[999])).status_code, 404)
        self.client.force_login(self.admin)
        self.assertEqual(
            self.client.post(reverse("book_delete", args=[999])).status_code, 404
        )

    def test_admin_list_shows_borrower_stats_and_dialog_data(self):
        Book.objects.filter(pk=self.cosmos.pk).update(
            status="Borrowed", borrowed_by=self.other
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse("manage_books"))
        self.assertEqual(response.context["total"], 2)
        self.assertEqual(response.context["available"], 1)
        self.assertEqual(response.context["borrowed"], 1)
        self.assertContains(response, "other")
        # Available book: dialog button carrying the title and the POST url.
        self.assertContains(
            response, f'data-url="{reverse("book_delete", args=[self.gatsby.pk])}"'
        )
        self.assertContains(response, 'id="delete-dialog"')

    def test_delete_message_explains_the_refusal(self):
        Book.objects.filter(pk=self.cosmos.pk).update(
            status="Borrowed", borrowed_by=self.other
        )
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("book_delete", args=[self.cosmos.pk]), follow=True
        )
        self.assertContains(response, "cannot be deleted")
        self.assertTrue(Book.objects.filter(pk=self.cosmos.pk).exists())
