import re

from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from .models import VendorProfile


def login_view(request):
    if request.user.is_authenticated:
        return render(request, "accounts/login.html", {"already_authenticated": True})

    error = None
    phone_number = ""

    if request.method == "POST":
        phone_number = request.POST.get("phone_number", "").strip()
        password = request.POST.get("password", "")
        users = get_user_model().objects.filter(phone_number=phone_number)

        if phone_number and users.count() == 1:
            user = users.first()
            authenticated_user = authenticate(
                request,
                username=user.username,
                password=password,
            )
            if authenticated_user is not None:
                login(request, authenticated_user)
                redirect_to = request.POST.get("next", "")
                if url_has_allowed_host_and_scheme(
                    redirect_to,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(redirect_to)
                return redirect(reverse("login"))

        error = "That phone number and password combination wasn't recognized."

    return render(
        request,
        "accounts/login.html",
        {
            "error": error,
            "next": request.POST.get("next", request.GET.get("next", "")),
            "phone_number": phone_number,
        },
    )


def vendor_registration_view(request):
    if request.user.is_authenticated:
        return redirect("login")

    error = None
    business_name = ""
    phone_number = ""

    if request.method == "POST":
        business_name = request.POST.get("business_name", "").strip()
        phone_number = request.POST.get("phone_number", "").strip()
        password = request.POST.get("password", "")
        password_confirmation = request.POST.get("password_confirmation", "")

        if not business_name:
            error = "Enter your business name."
        elif len(business_name) > 150:
            error = "Business name must be 150 characters or fewer."
        elif not re.fullmatch(r"(?:\+[0-9]{7,14}|[0-9]{7,15})", phone_number):
            error = "Enter a valid phone number, including the country code if needed."
        elif get_user_model().objects.filter(phone_number=phone_number).exists():
            error = "An account with this phone number already exists."
        elif password != password_confirmation:
            error = "The passwords do not match."
        else:
            user_model = get_user_model()
            candidate = f"vendor-{phone_number.lstrip('+')}"
            username = candidate
            suffix = 1
            while user_model.objects.filter(username=username).exists():
                username = f"{candidate}-{suffix}"
                suffix += 1

            try:
                validate_password(password)
            except ValidationError as exc:
                error = " ".join(exc.messages)
            else:
                with transaction.atomic():
                    user = user_model.objects.create_user(
                        username=username,
                        phone_number=phone_number,
                        password=password,
                        role=user_model.Role.VENDOR,
                    )
                    VendorProfile.objects.create(
                        user=user,
                        business_name=business_name,
                    )
                login(request, user)
                return redirect(reverse("login"))

    return render(
        request,
        "accounts/vendor_registration.html",
        {
            "error": error,
            "business_name": business_name,
            "phone_number": phone_number,
        },
    )
