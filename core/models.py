from django.db import models
from common.model import BaseModel


risk_type={
    ('optimal', 'Optimal'),
    ('moderate risk', 'Moderate Risk'),
    ('need attention', 'Need Attention'),
}


class TestCatalogCategory(BaseModel):
    name = models.CharField(max_length=255, verbose_name='Name')
    code = models.CharField(max_length=255, unique=True,
                            null=True, blank=True, verbose_name='Code')

    class Meta:
        verbose_name = 'Test Catalog Category'
        verbose_name_plural = 'Test Catalog Categories'

    def __str__(self):
        return self.name
    


class ScaleType(models.TextChoices):
    OPTIMAL_AVERAGE_HIGH = 'optimal_average_high', 'Optimal / Average / High'
    LOW_TYPICAL_HIGH = 'low_typical_high', 'Low / Typical / High'
    DEFICIENT_INSUFFICIENT_OPTIMAL_HIGH = 'def_ins_opt_high', 'Deficient / Insufficient / Optimal / High'
    LOW_AVG_HIGH_RISK = 'low_avg_high_risk', 'Low Risk / Average Risk / High Risk'
    NEGATIVE_POSITIVE = 'negative_positive', 'Negative / Positive'
    BLOOD_TYPE = 'blood_type', 'A / B / AB / O'

class TestCatalog(BaseModel):
    category = models.ForeignKey(
        TestCatalogCategory, on_delete=models.CASCADE, verbose_name='Category')
    name = models.CharField(max_length=255, verbose_name='Name',null=True, blank=True)
    code = models.CharField(max_length=255, unique=True, null=True, blank=True, verbose_name='Code')
    sample_size = models.CharField(max_length=255, null=True, blank=True, verbose_name='Sample Size')
    unit = models.CharField(max_length=255, null=True, blank=True, verbose_name='Unit')
    comments = models.TextField(null=True, blank=True)
    scale_type = models.CharField(max_length=50, choices=ScaleType.choices, verbose_name='Scale Type' ,null=True, blank=True)


class TestThreshold(models.Model):
    test_catalog = models.ForeignKey(
        TestCatalog, on_delete=models.CASCADE, related_name='thresholds',null=True, blank=True, verbose_name='Test Catalog')
    scale_category = models.CharField(max_length=50, verbose_name='Scale Category', null=True, blank=True) 
    lower = models.FloatField(verbose_name='Lower Value',null=True, blank=True)   
    upper = models.FloatField(verbose_name='Upper Value',null=True, blank=True)   
    risk = models.CharField(max_length=255 , choices=risk_type, verbose_name='Risk Level',null=True, blank=True)
    insight = models.TextField(blank=True,null=True, verbose_name='Patient Insight')

# class TestCatalog(BaseModel):
#     category = models.ForeignKey(
#         TestCatalogCategory, on_delete=models.CASCADE, verbose_name='Category')
#     name = models.CharField(max_length=255, verbose_name='Name')
#     code = models.CharField(
#         max_length=255, verbose_name='Code', unique=True, null=True, blank=True)
#     sample_size = models.CharField(
#         max_length=255, verbose_name='Sample Size', null=True, blank=True)
#     lower_value = models.CharField(
#         max_length=255, verbose_name='Lower Value', null=True, blank=True)
#     higher_value = models.CharField(
#         max_length=255, verbose_name='Higher Value', null=True, blank=True)
#     unit = models.CharField(
#         max_length=255, verbose_name='Unit', null=True, blank=True)
#     comments = models.TextField(
#         verbose_name='Description', null=True, blank=True)

#     class Meta:
#         verbose_name = 'Test Catalog'
#         verbose_name_plural = 'Test Catalogs'

#     def __str__(self):
#         return self.name


class TestCatalogFaq(BaseModel):
    test_catalog = models.ForeignKey(
        TestCatalog, related_name="faqs", on_delete=models.CASCADE, null=True, blank=True, verbose_name='Test Catalog')
    question = models.TextField(verbose_name='Question')
    answer = models.TextField(verbose_name='Answer')

    class Meta:
        verbose_name = 'Test Catalog FAQ'
        verbose_name_plural = 'Test Catalog FAQs'

    def __str__(self):
        return str(self.test_catalog) + " - " + str(self.question)


class Suggestion(BaseModel):
    SUGGESTION_TYPE = (
        ('optimal', 'Optimal'),
        ('needs_attention', 'Needs Attention'),
        ('moderate_risk', 'Moderate Risk'),
    )
    suggestion_name = models.CharField(
        max_length=255, verbose_name='Suggestion Name')
    suggestion_description = models.TextField(
        verbose_name='Suggestion Description')
    suggestion_type = models.CharField(
        max_length=255, choices=SUGGESTION_TYPE, verbose_name='Suggestion Type')
    suggestion_image = models.ImageField(
        upload_to='suggestion_images/', null=True, blank=True, verbose_name='Suggestion Image')
    test_catalog_category = models.ForeignKey(
        TestCatalogCategory, on_delete=models.CASCADE, verbose_name='Test Catalog Category')
    test_catalog = models.ManyToManyField(TestCatalog, verbose_name='Test Catalogs')


class Content(BaseModel):
    email_content = models.TextField(
        verbose_name='Email Content', null=True, blank=True)
    whatsapp_content = models.TextField(
        verbose_name='Whatsapp Content', null=True, blank=True)
    sms_content = models.TextField(
        verbose_name='SMS Content', null=True, blank=True)

    class Meta:
        verbose_name = 'Content'
        verbose_name_plural = 'Contents'

    def __str__(self):
        return self.email_content


class ScrapperLogs(BaseModel):
    number_of_reports = models.IntegerField(
        verbose_name='Number of Reports', default=0)
    is_success = models.BooleanField(verbose_name='Is Success', default=False)
    failed_reason = models.TextField(
        verbose_name='Failed Reason', null=True, blank=True)
    logs = models.TextField(verbose_name='Log', null=True, blank=True)

    class Meta:
        verbose_name = 'Scrapper Log'
        verbose_name_plural = 'Scrapper Logs'

    def __str__(self):
        return str(f'{self.number_of_reports} - {self.is_success} - {self.created_at}')


class SmtpCred(BaseModel):
    TLS = "TLS"
    SSL = "SSL"

    ENCRYPTION_CHOICES = [
        (TLS, "TLS"),
        (SSL, "SSL"),
    ]
    host = models.CharField(max_length=255, verbose_name='Host')
    port = models.IntegerField(verbose_name='Port')
    username = models.EmailField(verbose_name='username')
    password = models.CharField(max_length=255, verbose_name='Password')
    from_email = models.EmailField(verbose_name='From Email')
    encryption_type = models.CharField(
        max_length=255, choices=ENCRYPTION_CHOICES, verbose_name='Encryption')

    class Meta:
        verbose_name = 'SMTP Credential'
        verbose_name_plural = 'SMTP Credential'

    def __str__(self):
        return self.username


class SmsCred(BaseModel):
    api_key = models.CharField(max_length=255, verbose_name='API Key')
    twilio_account_sid = models.CharField(
        max_length=550, verbose_name='Twilio Account SID')
    twilio_auth_token = models.CharField(
        max_length=550, verbose_name='Twilio Auth Token')
    twilio_phone_number = models.CharField(
        max_length=255, verbose_name='Twilio Phone Number')

    class Meta:
        verbose_name = 'SMS Credential'
        verbose_name_plural = 'SMS Credentials'

    def __str__(self):
        return self.api_key


class BioMarkToken(BaseModel):
    access_token = models.TextField()
    refresh_token = models.TextField()
    expires_at = models.DateTimeField()

    def __str__(self):
        return f"Access Token (Expires at: {self.expires_at})"

    @staticmethod
    def get_latest_token():
        return BioMarkToken.objects.order_by('-created_at').first()


class BioMarkCred(BaseModel):
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    use_whatsapp = models.BooleanField(default=True)
    trusted_browser_token = models.CharField(max_length=255)

    def __str__(self):
        return f"BioMark Credentials (Username: {self.username})"
    
        



'''=========================================================================================================

from django.db import models

class TestCatalogCategory(models.Model):
    name = models.CharField(max_length=100)

    def _str_(self):
        return self.name

class ScaleType(models.TextChoices):
    OPTIMAL_AVERAGE_HIGH = 'optimal_average_high', 'Optimal / Average / High'
    LOW_TYPICAL_HIGH = 'low_typical_high', 'Low / Typical / High'
    DEFICIENT_INSUFFICIENT_OPTIMAL_HIGH = 'def_ins_opt_high', 'Deficient / Insufficient / Optimal / High'
    LOW_AVG_HIGH_RISK = 'low_avg_high_risk', 'Low Risk / Average Risk / High Risk'
    NEGATIVE_POSITIVE = 'negative_positive', 'Negative / Positive'
    BLOOD_TYPE = 'blood_type', 'A / B / AB / O'

class TestCatalog(models.Model):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=255, unique=True, null=True, blank=True)
    sample_size = models.CharField(max_length=255, null=True, blank=True)
    unit = models.CharField(max_length=255, null=True, blank=True)
    comments = models.TextField(null=True, blank=True)
    category = models.ForeignKey(TestCatalogCategory, on_delete=models.CASCADE)
    scale_type = models.CharField(max_length=50, choices=ScaleType.choices)

class TestThreshold(models.Model):
    test = models.ForeignKey(TestCatalog, on_delete=models.CASCADE, related_name='thresholds')
    category = models.CharField(max_length=100)
    lower = models.FloatField()
    upper = models.FloatField()
    unit = models.CharField(max_length=50)
    risk = models.CharField(max_length=255)
    insight = models.TextField(blank=True)


================================================================================================

from rest_framework import serializers
from .models import TestCatalog, TestThreshold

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
        exclude = ['test']

class TestCatalogSerializer(serializers.ModelSerializer):
    thresholds = TestThresholdSerializer(many=True)

    class Meta:
        model = TestCatalog
        fields = '_all_'

    def validate(self, data):
        thresholds = data.get('thresholds', [])
        scale_type = data.get('scale_type')

        categories = [t['category'] for t in thresholds]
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
        thresholds_data = validated_data.pop('thresholds')
        test = TestCatalog.objects.create(**validated_data)
        for threshold in thresholds_data:
            TestThreshold.objects.create(test=test, **threshold)
        return test


========================================================================================================

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TestCatalogSerializer

class TestCatalogCreateView(APIView):
    def post(self, request):
        serializer = TestCatalogSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

============================================================================================

{
  "name": "Total Cholesterol",
  "code": "CHOL-001",
  "sample_size": "5ml",
  "unit": "mmol/L",
  "comments": "Used to assess lipid profile",
  "category": 1,
  "scale_type": "low_typical_high",
  "thresholds": [
    {
      "category": "Low",
      "lower": 0,
      "upper": 4.9,
      "unit": "mmol/L",
      "risk": "Needs Attention",
      "insight": "Low cholesterol may affect hormone production."
    },
    {
      "category": "Typical",
      "lower": 5.0,
      "upper": 6.1,
      "unit": "mmol/L",
      "risk": "Optimal",
      "insight": ""
    },
    {
      "category": "High",
      "lower": 6.2,
      "upper": 8.0,
      "unit": "mmol/L",
      "risk": "Needs Attention",
      "insight": "Elevated cholesterol may increase cardiovascular risk."
}
]
}

'''
