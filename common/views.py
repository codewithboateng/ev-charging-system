from django.shortcuts import redirect, render
from django.urls import reverse
from django.http import FileResponse, Http404
from django.views.decorators.http import require_GET
from django.views.decorators.http import require_GET


def landing_page(request):
    """
    Redirect root traffic to admin; unauthenticated users hit the admin login.
    """
    if request.user.is_authenticated:
        return redirect("admin:index")
    login_url = reverse("admin:login")
    return redirect(f"{login_url}?next=/")


@require_GET
def service_worker(request):
    """
    Serve the service worker from the root scope, rendering it as a template
    to resolve static asset URLs dynamically.
    """
    response = render(request, "service_worker.js", content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    return response
