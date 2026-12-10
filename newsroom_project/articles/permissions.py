from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
def writer_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        role = getattr(
            getattr(request.user, "account_profile", None),
            "role",
            "reader",
        )
        if role not in ("writer", "admin") and not request.user.is_staff:
            messages.error(request, "Tu cuenta no tiene permisos de redacción.")
            return redirect("home")
        return view(request, *args, **kwargs)
    return wrapped
