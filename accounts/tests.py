"""Tests for the accounts app (Member B).

The catalogue / my-books / manage-books pages belong to Member C, so these
tests use stub views for those three names and run against their own URLconf.
"""
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import HttpResponse
from django.test import TestCase, override_settings
from django.urls import include, path, reverse

from .forms import LoginForm, SignUpForm
from .validators import StrongPasswordValidator

User = get_user_model()


def stub_view(request):
    return HttpResponse("stub")


urlpatterns = [
    path("accounts/", include("accounts.urls")),
    path("", include("library.urls_core")),
    path("stub/catalogue/", stub_view, name="catalogue"),
    path("stub/manage/", stub_view, name="manage_books"),
    path("stub/my-books/", stub_view, name="my_books"),
]

GOOD_PASSWORD = "Reader1234"


def signup_data(**overrides):
    data = {
        "username": "new_reader",
        "email": "new@example.com",
        "role": "user",
        "password1": GOOD_PASSWORD,
        "password2": GOOD_PASSWORD,
    }
    data.update(overrides)
    return data


class StrongPasswordValidatorTests(TestCase):
    def test_accepts_strong_password(self):
        StrongPasswordValidator().validate("Abcdefg1")

    def test_rejects_each_missing_rule(self):
        for password in ("Abc1", "abcdefg1", "ABCDEFG1", "Abcdefgh", ""):
            with self.subTest(password=password):
                with self.assertRaises(ValidationError):
                    StrongPasswordValidator().validate(password)

    def test_is_the_configured_validator(self):
        from django.contrib.auth.password_validation import validate_password

        with self.assertRaises(ValidationError):
            validate_password("weak")
        validate_password(GOOD_PASSWORD)


class SignUpFormTests(TestCase):
    def setUp(self):
        User.objects.create_user("Existing", "taken@example.com", GOOD_PASSWORD)

    def test_valid_form(self):
        self.assertTrue(SignUpForm(data=signup_data()).is_valid())

    def test_username_rules(self):
        for username in ("ab", "a" * 21, "bad name", "bad-name", "bad@name", ""):
            with self.subTest(username=username):
                form = SignUpForm(data=signup_data(username=username))
                self.assertFalse(form.is_valid())
                self.assertIn("username", form.errors)

    def test_username_unique_ignoring_case(self):
        form = SignUpForm(data=signup_data(username="eXiSTing"))
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_email_required_valid_and_unique_ignoring_case(self):
        for email in ("", "not-an-email", "TAKEN@example.com"):
            with self.subTest(email=email):
                form = SignUpForm(data=signup_data(email=email))
                self.assertFalse(form.is_valid())
                self.assertIn("email", form.errors)

    def test_role_is_limited_to_the_two_roles(self):
        for role in ("user", "admin"):
            self.assertTrue(SignUpForm(data=signup_data(role=role)).is_valid())
        for role in ("superuser", "staff", "teacher", ""):
            with self.subTest(role=role):
                form = SignUpForm(data=signup_data(role=role))
                self.assertFalse(form.is_valid())
                self.assertIn("role", form.errors)

    def test_passwords_must_match_on_the_server(self):
        form = SignUpForm(data=signup_data(password2="Different1234"))
        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)


    def test_weak_password_is_rejected_on_the_server(self):
        for password in ("short1A", "alllowercase1", "ALLUPPERCASE1", "NoDigitsHere"):
            with self.subTest(password=password):
                form = SignUpForm(
                    data=signup_data(password1=password, password2=password)
                )
                self.assertFalse(form.is_valid())
                self.assertIn("password2", form.errors)

    def test_widgets_carry_the_html5_attributes(self):
        form = SignUpForm()
        username = form["username"].as_widget()
        self.assertIn('maxlength="20"', username)
        self.assertIn('minlength="3"', username)
        self.assertIn('pattern="[A-Za-z0-9_]+"', username)
        self.assertIn("required", username)
        self.assertIn('type="email"', form["email"].as_widget())
        password = form["password1"].as_widget()
        self.assertIn('minlength="8"', password)
        self.assertIn("pattern=", password)


class DatabaseUniquenessTests(TestCase):
    def test_username_is_case_insensitive_unique_in_database(self):
        User.objects.create_user("Reader", "one@example.com", GOOD_PASSWORD)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user("reader", "two@example.com", GOOD_PASSWORD)

    def test_email_is_case_insensitive_unique_in_database(self):
        User.objects.create_user("reader_one", "One@Example.com", GOOD_PASSWORD)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                User.objects.create_user(
                    "reader_two", "one@example.COM", GOOD_PASSWORD
                )


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class SignUpViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/signup.html")

    def test_valid_signup_saves_hashed_user_and_redirects_to_login(self):
        response = self.client.post(
            reverse("signup"), signup_data(role="admin"), follow=True
        )
        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="new_reader")
        self.assertEqual(user.role, "admin")
        self.assertNotEqual(user.password, GOOD_PASSWORD)
        self.assertTrue(user.check_password(GOOD_PASSWORD))
        self.assertContains(response, "Account created successfully")

    def test_tampered_post_cannot_grant_staff_or_superuser(self):
        self.client.post(
            reverse("signup"),
            signup_data(is_staff="on", is_superuser="on"),
        )
        user = User.objects.get(username="new_reader")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_invalid_post_saves_nothing_shows_errors_and_keeps_input(self):
        response = self.client.post(
            reverse("signup"), signup_data(username="ab", password2="Nope1234")
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email="new@example.com").exists())
        self.assertContains(response, "field-error")
        self.assertContains(response, 'value="ab"')

    def test_logged_in_user_is_redirected_away(self):
        user = User.objects.create_user("u1", "u1@example.com", GOOD_PASSWORD)
        self.client.force_login(user)
        self.assertRedirects(
            self.client.get(reverse("signup")),
            reverse("catalogue"),
            fetch_redirect_response=False,
        )


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "reader", "reader@example.com", GOOD_PASSWORD, role="user"
        )
        self.admin = User.objects.create_user(
            "boss", "boss@example.com", GOOD_PASSWORD, role="admin"
        )

    def test_user_goes_to_catalogue(self):
        response = self.client.post(
            reverse("login"), {"username": "reader", "password": GOOD_PASSWORD}
        )
        self.assertRedirects(
            response, reverse("catalogue"), fetch_redirect_response=False
        )

    def test_login_ignores_username_case(self):
        response = self.client.post(
            reverse("login"), {"username": "READER", "password": GOOD_PASSWORD}
        )
        self.assertRedirects(
            response, reverse("catalogue"), fetch_redirect_response=False
        )
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_admin_goes_to_manage_books(self):
        response = self.client.post(
            reverse("login"), {"username": "boss", "password": GOOD_PASSWORD}
        )
        self.assertRedirects(
            response, reverse("manage_books"), fetch_redirect_response=False
        )

    def test_wrong_username_and_wrong_password_give_the_same_message(self):
        bad_user = self.client.post(
            reverse("login"), {"username": "nobody", "password": GOOD_PASSWORD}
        )
        bad_pass = self.client.post(
            reverse("login"), {"username": "reader", "password": "WrongPass1"}
        )
        message = LoginForm.error_messages["invalid_login"]
        self.assertContains(bad_user, message)
        self.assertContains(bad_pass, message)
        self.assertEqual(
            bad_user.context["form"].non_field_errors(),
            bad_pass.context["form"].non_field_errors(),
        )
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_fields_are_required(self):
        response = self.client.post(reverse("login"), {"username": "", "password": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)

    def test_logged_in_user_is_redirected_away_from_login(self):
        self.client.force_login(self.admin)
        self.assertRedirects(
            self.client.get(reverse("login")),
            reverse("manage_books"),
            fetch_redirect_response=False,
        )

    def test_logout_requires_post_and_redirects_to_login(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_session_expires_at_browser_close(self):
        from django.conf import settings

        self.assertTrue(settings.SESSION_EXPIRE_AT_BROWSER_CLOSE)

    def test_login_without_remember_me_uses_browser_session(self):
        self.client.post(
            reverse("login"), {"username": "reader", "password": GOOD_PASSWORD}
        )
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_login_with_remember_me_uses_persistent_session(self):
        self.client.post(
            reverse("login"),
            {
                "username": "reader",
                "password": GOOD_PASSWORD,
                "remember_me": "on",
            },
        )
        session = self.client.session
        self.assertFalse(session.get_expire_at_browser_close())
        self.assertEqual(session.get_expiry_age(), 60 * 60 * 24 * 14)


@override_settings(ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"])
class UniquenessEndpointTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "Existing", "Taken@Example.com", GOOD_PASSWORD
        )

    def test_username_taken_ignoring_case(self):
        response = self.client.get(reverse("check_username"), {"value": "existing"})
        self.assertEqual(response.json(), {"taken": True})

    def test_username_free(self):
        response = self.client.get(reverse("check_username"), {"value": "someone"})
        self.assertEqual(response.json(), {"taken": False})

    def test_email_taken_ignoring_case_and_free(self):
        taken = self.client.get(reverse("check_email"), {"value": "taken@example.com"})
        free = self.client.get(reverse("check_email"), {"value": "free@example.com"})
        self.assertEqual(taken.json(), {"taken": True})
        self.assertEqual(free.json(), {"taken": False})

    def test_empty_value_is_not_taken(self):
        response = self.client.get(reverse("check_username"))
        self.assertEqual(response.json(), {"taken": False})

    def test_answer_contains_only_yes_or_no(self):
        response = self.client.get(reverse("check_username"), {"value": "Existing"})
        self.assertEqual(list(response.json()), ["taken"])

    def test_post_is_not_allowed(self):
        self.assertEqual(self.client.post(reverse("check_username")).status_code, 405)

    def test_logged_in_user_is_refused(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("check_email"), {"value": "x@example.com"})
        self.assertEqual(response.status_code, 403)
