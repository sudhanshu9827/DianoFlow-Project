from django.urls import path
from .views import (TestCatalogListCreateView, TestCatalogRetrieveUpdateDeleteView,
                    TestCatalogCategoryListCreateView, ContentView, ScrapperLogsListView,
                    SmtpCredView, SmsCredView, AdminDashboardView, TestCatalogCategoryRetrieveUpdateDeleteView,
                    SuggestionListCreateView, SuggestionRetrieveUpdateDestroyView)


urlpatterns = [

    path('test-catalog/', TestCatalogListCreateView.as_view(),
         name='test-catalog-list-create'),
    path('test-catalog/<uuid:id>/', TestCatalogRetrieveUpdateDeleteView.as_view(),
         name='test-catalog-retrieve-update-delete'),
    path('test-catalog-category/', TestCatalogCategoryListCreateView.as_view(),
         name='test-catalog-category-list-create'),
    path('test-catalog-category/<uuid:id>/', TestCatalogCategoryRetrieveUpdateDeleteView.as_view(),
         name='test-catalog-category-list-create'),
    path('suggestion/', SuggestionListCreateView.as_view(),
         name='suggestion-list-create'),
    path('suggestion/<uuid:id>/', SuggestionRetrieveUpdateDestroyView.as_view(),
         name='suggestion-retrieve-update-destroy'),
    path('content/', ContentView.as_view(), name='content'),
    path("scrapper-logs/", ScrapperLogsListView.as_view(),
         name="scrapper-logs-list"),
    path("smtp-details/", SmtpCredView.as_view(), name="smtp-details"),
    path("sms-details/", SmsCredView.as_view(), name="sms-details"),
    path("dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
]
