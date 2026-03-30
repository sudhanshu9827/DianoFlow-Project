from rest_framework import serializers
from core.models import TestCatalogFaq, TestCatalog
from reports_app.models import Report

class TestCatalogFaqWebSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalogFaq
        fields = ['id', 'question', 'answer']


class TestCatalogWebSerializer(serializers.ModelSerializer):
    # category = TestCatalogCategorySerializer(read_only=True)
    faqs = TestCatalogFaqWebSerializer(many=True)

    class Meta:
        model = TestCatalog
        fields = ['id', 'category', 'name',
                  'code', 'sample_size', 'unit', 'comments', 'created_at', 'faqs']
        ref_name = "WebTestCatalogSerializer"



