from django.urls import path
from .views import TestCatalogDetailsWebView

urlpatterns = [
    path('test-catalogs/<str:code>/',
         TestCatalogDetailsWebView.as_view(), name='test-catalog-details-web'),
]
