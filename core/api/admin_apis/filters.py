from django_filters import rest_framework as filters
from core.models import TestCatalog, Suggestion
from django_filters.filters import UUIDFilter
from django_filters import BaseInFilter


class TestCatalogFilter(filters.FilterSet):
    category = UUIDFilter(field_name='category__id')

    class Meta:
        model = TestCatalog
        fields = ['category']


class UUIDInFilter(BaseInFilter, UUIDFilter):
    pass


class SuggestionFilter(filters.FilterSet):
    category = UUIDFilter(
        field_name="test_catalog_category__id", lookup_expr='exact')
    catalogs = UUIDInFilter(field_name="test_catalog__id", lookup_expr='in')

    class Meta:
        model = Suggestion
        fields = ['category', 'catalogs']
