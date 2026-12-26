from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserCreationForm,
    UsernameField,
)
from django.core.validators import MinLengthValidator, RegexValidator

from .models import User
from .validators import StrongPasswordValidator

USERNAME_PATTERN = r"[A-Za-z0-9_]+"
PASSWORD_PATTERN = r"(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}"


class SignUpForm(UserCreationForm):
    """Sign-up form. Every rule is checked again on the server, so a request
    that skips the browser checks is still rejected."""

    username = UsernameField(
        max_length=20,
        validators=[
            MinLengthValidator(3),
            RegexValidator(
                regex=r"^" + USERNAME_PATTERN + r"$",
                message="Username may contain only letters, digits and underscores.",
            ),
        ],
        widget=forms.TextInput(
            attrs={
                "placeholder": "Choose a username",
                "minlength": 3,
                "pattern": USERNAME_PATTERN,
                "title": "Use 3-20 letters, numbers, or underscores.",
                "autocomplete": "username",
            }
        ),
    )
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={"placeholder": "Enter your email", "autocomplete": "email"}
        ),
    )
    # Only the project's two roles are offered; any other value is rejected.
    role = forms.ChoiceField(
        choices=User.Role.choices,
        initial=User.Role.USER,
        widget=forms.RadioSelect,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "role")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(
            {
                "placeholder": "Create a password",
                "minlength": 8,
                "pattern": PASSWORD_PATTERN,
                "title": (
                    "Use at least 8 characters with an uppercase letter, "
                    "a lowercase letter, and a number."
                ),
            }
        )
        self.fields["password1"].help_text = StrongPasswordValidator().get_help_text()
        self.fields["password2"].widget.attrs.update(
            {
                "placeholder": "Confirm your password",
                "aria-describedby": "password-match-error",
            }
        )
        self.fields["password2"].help_text = ""

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("That username is already registered.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("That email address is already registered.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        # The role comes from the validated choice field. Staff and superuser
        # flags are never taken from the request.
        user.role = self.cleaned_data["role"]
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """AuthenticationForm with generic errors and an optional persistent session."""

    remember_me = forms.BooleanField(
        required=False,
        label="Remember me for 14 days",
        widget=forms.CheckboxInput,
    )

    error_messages = {
        "invalid_login": "Invalid username or password.",
        "inactive": "Invalid username or password.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"placeholder": "Enter your username", "autocomplete": "username"}
        )
        self.fields["password"].widget.attrs.update(
            {"placeholder": "Enter your password"}
        )

    def clean_username(self):
        """Usernames are unique ignoring case at sign-up, so log in ignoring
        case too (as in Phase 2): use the spelling stored in the database."""
        username = self.cleaned_data["username"]
        stored = (
            User.objects.filter(username__iexact=username)
            .order_by("id")
            .values_list("username", flat=True)
            .first()
        )
        return stored or username
