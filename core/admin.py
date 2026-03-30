from django.contrib import admin
from core.models import TestCatalog, TestCatalogCategory,  Content, SmtpCred, SmsCred, ScrapperLogs, BioMarkCred, BioMarkToken, TestCatalogFaq, Suggestion, TestThreshold

admin.site.register(BioMarkCred)
admin.site.register(BioMarkToken)


@admin.register(TestCatalogCategory)
class TestCatalogCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "created_at", "updated_at")
    search_fields = ("name",)
    ordering = ("-created_at",)


class TestCatalogFaqInline(admin.TabularInline):
    model = TestCatalogFaq
    extra = 0

class TestthresholdInline(admin.TabularInline):
    model = TestThreshold
    extra = 0

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ("suggestion_name", "created_at")
    search_fields = ("id", "suggestion_name")
    ordering = ("-created_at",)


@admin.register(TestCatalog)
class TestCatalogAdmin(admin.ModelAdmin):
    inlines = [TestCatalogFaqInline, TestthresholdInline]
    list_display = ("name", "category", "code",
                    "unit")
    search_fields = ("name", "code", "category__name")
    list_filter = ("category",)
    ordering = ("-created_at",)


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ("email_content", "whatsapp_content",
                    "sms_content", "created_at")
    search_fields = ("email_content", "whatsapp_content", "sms_content")


@admin.register(ScrapperLogs)
class ScrapperLogsAdmin(admin.ModelAdmin):
    list_display = ("number_of_reports", "is_success",
                    "failed_reason", "created_at")
    list_filter = ("is_success",)
    search_fields = ("failed_reason", "logs")


@admin.register(SmtpCred)
class SmtpCredAdmin(admin.ModelAdmin):
    list_display = ("host", "port", "username",
                    "encryption_type", "created_at")
    search_fields = ("host", "username")


@admin.register(SmsCred)
class SmsCredAdmin(admin.ModelAdmin):
    list_display = ("api_key", "created_at")
    search_fields = ("api_key",)
    
@admin.register(TestThreshold)
class TestThresholdAdmin(admin.ModelAdmin):
    list_display = ("test_catalog","scale_category" , "lower" ,"upper" ,"insight")
    
