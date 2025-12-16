from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path("logs/", include("logs.urls")),
    path("", include("accounts.urls")),
    path("accounts/", include("allauth.urls")),

    # path("core/", include("core.urls")),
]

# --------------------------------------------------
# STATIC & MEDIA FILES (DEV ONLY)
# --------------------------------------------------
if settings.DEBUG:
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT
    )
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
# --------------------------------------------------