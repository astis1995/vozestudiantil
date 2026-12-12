from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def get_user_role(user):
    profile = getattr(user, "account_profile", None)
    return getattr(profile, "role", "reader")


def writer_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        role = get_user_role(request.user)
        if role not in ("writer", "editor", "admin") and not request.user.is_staff:
            messages.error(request, "Tu cuenta no tiene permisos de redacción.")
            return redirect("home")
        return view(request, *args, **kwargs)
    return wrapped
