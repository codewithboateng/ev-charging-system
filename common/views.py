from django.shortcuts import redirect
from django.urls import reverse


def landing_page(request):
    """
    Redirect root traffic to admin; unauthenticated users hit the admin login.
    """
    if request.user.is_authenticated:
        return redirect("admin:index")
    login_url = reverse("admin:login")
    return redirect(f"{login_url}?next=/")

