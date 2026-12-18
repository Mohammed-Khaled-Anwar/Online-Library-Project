from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .utils import home_url_name


def role_required(required_role):
    """Restrict a view to authenticated users with the requested role."""
    if required_role not in {"user", "admin"}:
        raise ValueError("required_role must be 'user' or 'admin'")

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if request.user.role != required_role:
                messages.error(request, "You are not allowed to access that page.")
                return redirect(home_url_name(request.user))
            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator
