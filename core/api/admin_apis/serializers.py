from rest_framework import serializers
from core.models import TestThreshold,TestCatalog, TestCatalogCategory,  Content, ScrapperLogs, SmtpCred, SmsCred, TestCatalogFaq
from common.serializers import Base64ImageField
from reports_app.models import Suggestion


SCALE_CATEGORY_MAP = {
    'optimal_average_high': ['Optimal', 'Average', 'High'],
    'low_typical_high': ['Low', 'Typical', 'High'],
    'def_ins_opt_high': ['Deficient', 'Insufficient', 'Optimal', 'High'],
    'low_avg_high_risk': ['Low Risk', 'Average Risk', 'High Risk'],
    'negative_positive': ['Negative', 'Positive'],
    'blood_type': ['A', 'B', 'AB', 'O'],
}

class TestThresholdSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestThreshold
        exclude = ['test_catalog']

class AdminTestCatalogFaqSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalogFaq
        fields = ['id', 'question', 'answer']


class TestCatalogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalogCategory
        fields = ["id", "name"]


class TestCatalogSerializer(serializers.ModelSerializer):
    faqs = AdminTestCatalogFaqSerializer(many=True, required=False)
    category = serializers.PrimaryKeyRelatedField(
        queryset=TestCatalogCategory.objects.all())
    category_name = serializers.CharField(
        source="category.name", read_only=True)
    thresholds = TestThresholdSerializer(many=True, required=False)

    class Meta:
        model = TestCatalog
        fields = [
            'id', 'category', 'category_name', 'name', 'code', 'sample_size', 'unit',
            'comments', 'created_at', 'faqs', 'scale_type', 'thresholds'
        ]
        ref_name = "AdminTestCatalogSerializer"

    def validate(self, data):
        thresholds = data.get('thresholds', [])
        scale_type = data.get('scale_type') or getattr(self.instance, 'scale_type', None)

        if thresholds:
            categories = [t['scale_category'] for t in thresholds]
            duplicates = [c for c in set(categories) if categories.count(c) > 1]
            if duplicates:
                raise serializers.ValidationError({
                    'thresholds': f"Duplicate categories not allowed: {', '.join(duplicates)}"
                })

            expected_categories = SCALE_CATEGORY_MAP.get(scale_type)
            if expected_categories:
                invalid = [c for c in categories if c not in expected_categories]
                if invalid:
                    raise serializers.ValidationError({
                        'thresholds': (
                            f"Invalid category for scale_type '{scale_type}': {', '.join(invalid)}. "
                            f"Expected: {', '.join(expected_categories)}"
                        )
                    })
        return data

    def create(self, validated_data):
        faqs_data = validated_data.pop('faqs', [])
        thresholds_data = validated_data.pop('thresholds', [])
        test_catalog = TestCatalog.objects.create(**validated_data)

        for faq_data in faqs_data:
            TestCatalogFaq.objects.create(
                test_catalog=test_catalog, **faq_data)
        for threshold_data in thresholds_data:
            TestThreshold.objects.create(test_catalog=test_catalog, **threshold_data)

        return test_catalog

    def update(self, instance, validated_data):
        request = self.context.get('request')
        request_data = request.data if request else {}

        # Handle category update (only if passed)
        category_id = request_data.get("category")
        if category_id:
            try:
                category = TestCatalogCategory.objects.get(id=category_id)
                instance.category = category
            except TestCatalogCategory.DoesNotExist:
                raise serializers.ValidationError(
                    {"category": "Invalid category ID"})

        # Update regular fields
        for field in ['name', 'code', 'sample_size', 'unit', 'comments']:
            if field in validated_data:
                setattr(instance, field, validated_data[field])

        instance.save()

        # Handle FAQs if present
        faqs_data = request_data.get("faqs")
        if faqs_data is not None:
            instance.faqs.all().delete()
            for faq_data in faqs_data:
                faq_data.pop('test_catalog', None)
                TestCatalogFaq.objects.create(
                    test_catalog=instance, **faq_data)
                
        thresholds_data = self.context['request'].data.get('thresholds')
        if thresholds_data is not None:
            instance.thresholds.all().delete()
            for threshold_data in thresholds_data:
                TestThreshold.objects.create(test_catalog=instance, **threshold_data)
        return instance


class TestCatalogDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalog
        fields = ['id', 'name']


class TestCatalogCategoryDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCatalogCategory
        fields = ['id', 'name']


class SuggestionSerializer(serializers.ModelSerializer):
    suggestion_image = Base64ImageField(
        max_length=None,
        use_url=True,
        required=False,
        allow_null=True,
        allow_empty_file=True,
    )

    # Write-only fields (IDs for POST/PUT)
    test_catalog = serializers.PrimaryKeyRelatedField(
        many=True, queryset=TestCatalog.objects.all(), write_only=True
    )
    test_catalog_category = serializers.PrimaryKeyRelatedField(
        queryset=TestCatalogCategory.objects.all(), write_only=True
    )

    # Read-only nested representation
    test_catalog_details = TestCatalogDetailsSerializer(
        source='test_catalog', many=True, read_only=True)
    test_catalog_category_details = TestCatalogCategoryDetailsSerializer(
        source='test_catalog_category', read_only=True)

    class Meta:
        model = Suggestion
        fields = [
            'id', 'suggestion_name', 'suggestion_description',
            'suggestion_type', 'suggestion_image',
            'test_catalog_category', 'test_catalog',
            'test_catalog_category_details', 'test_catalog_details',
        ]
        read_only_fields = [
            'id', 'test_catalog_category_details', 'test_catalog_details']

    def create(self, validated_data):
        test_catalog_data = validated_data.pop('test_catalog', [])
        suggestion = Suggestion.objects.create(**validated_data)
        suggestion.test_catalog.set(test_catalog_data)
        return suggestion

    def update(self, instance, validated_data):
        test_catalog_data = validated_data.pop('test_catalog', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if test_catalog_data is not None:
            instance.test_catalog.set(test_catalog_data)
        return instance


# class SuggestionSerializer(serializers.ModelSerializer):
#     suggestion_image = Base64ImageField(
#         max_length=None,
#         use_url=True,
#         required=False,
#         allow_null=True,
#         allow_empty_file=True,
#     )

#     # Explicitly show test_catalog IDs in response too
#     test_catalog = serializers.SlugRelatedField(
#         many=True,
#         read_only=False,
#         slug_field='id',
#         queryset=TestCatalog.objects.all()
#     )

#     class Meta:
#         model = Suggestion
#         fields = [
#             'id', 'suggestion_name', 'suggestion_description',
#             'suggestion_type', 'suggestion_image',
#             'test_catalog_category', 'test_catalog'
#         ]
#         read_only_fields = ['id']


class ContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Content
        fields = '__all__'


class ScrapperLogsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScrapperLogs
        fields = "__all__"


class SmtpCredSerializer(serializers.ModelSerializer):
    class Meta:
        model = SmtpCred
        fields = ['username', 'password', 'host',
                  'port', 'encryption_type', 'from_email']


class SmsCredSerializer(serializers.ModelSerializer):
    class Meta:
        model = SmsCred
        fields = ['api_key', 'twilio_account_sid',
                  'twilio_auth_token', 'twilio_phone_number']


class AdminDashboardSerializer(serializers.Serializer):
    pending_report = serializers.IntegerField()
    reviewed = serializers.IntegerField()
    sent_to_patient = serializers.IntegerField()
    total_users = serializers.IntegerField()
    last_data_scrap = serializers.DateTimeField(allow_null=True)
