from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .forms import LoginForm, SignUpForm
from .models import User
from .utils import home_url_name


def signup(request):
    if request.user.is_authenticated:
        return redirect(home_url_name(request.user))

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect("login")
    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


class RoleLoginView(LoginView):
    """Login with the generic error message; users go to the catalogue and
    administrators to the book list. A logged-in user who opens the page is
    sent to their own home page."""

    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        # The default is a browser-session cookie. The checkbox opts into the
        # normal Django session-cookie lifetime (14 days in this project).
        if form.cleaned_data.get("remember_me"):
            self.request.session.set_expiry(settings.SESSION_COOKIE_AGE)
        else:
            self.request.session.set_expiry(0)
        return response

    def get_default_redirect_url(self):
        return reverse(home_url_name(self.request.user))


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


def _uniqueness_response(request, field):
    """Answer only yes or no: is this value already used (ignoring case)?"""
    if request.user.is_authenticated:
        return JsonResponse({"error": "Not available."}, status=403)
    value = request.GET.get("value", "").strip()[:254]
    if not value:
        return JsonResponse({"taken": False})
    taken = User.objects.filter(**{f"{field}__iexact": value}).exists()
    return JsonResponse({"taken": taken})


@require_GET
def check_username(request):
    return _uniqueness_response(request, "username")


@require_GET
def check_email(request):
    return _uniqueness_response(request, "email")
