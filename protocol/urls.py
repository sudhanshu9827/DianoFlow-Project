
from django.contrib import admin
from django.urls import path, include, re_path
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions
from django.conf import settings
from django.conf.urls.static import static

schema_view = get_schema_view(
    openapi.Info(
        title="PROTOCOL API",
        default_version="v1",
        description="API documentation for PROTOCOL",
        terms_of_service="",
        contact=openapi.Contact(email="yogesh.sahu@digimonk.in"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('superadmin/', admin.site.urls),
    path('api/v1/admin/users/', include('users.api.admin_apis.urls')),
    path('api/v1/web/users/', include('users.api.web_apis.urls')),
    path('api/v1/admin/reports/', include('reports_app.api.admin_apis.urls')),
    path('api/v1/web/reports/', include('reports_app.api.web_apis.urls')),
    path('api/v1/admin/settings/', include('core.api.admin_apis.urls')),
    path('api/v1/web/settings/',include('core.api.web_apis.urls')),



    # swagger apis documentation urls
    path("swagger/", schema_view.with_ui("swagger",
         cache_timeout=0), name="swagger-docs"),
    path("redoc/", schema_view.with_ui("redoc",
         cache_timeout=0), name="redoc-docs"),
    re_path(r"^swagger(?P<format>\.json|\.yaml)$",
            schema_view.without_ui(cache_timeout=0), name="schema-json"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)
