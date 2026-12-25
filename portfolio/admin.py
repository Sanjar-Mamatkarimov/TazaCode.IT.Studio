from django.contrib import admin
from modeltranslation.admin import TabbedTranslationAdmin

from .models import (
    AboutStat,
    Advantage,
    FAQItem,
    Lead,
    ProjectCase,
    ProjectCategory,
    SectionHeader,
    Service,
    SiteSettings,
    WorkflowStep,
)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("id", "telegram_url", "whatsapp_url", "instagram_url")


@admin.register(SectionHeader)
class SectionHeaderAdmin(TabbedTranslationAdmin):
    list_display = ("key", "title")
    search_fields = ("key", "title")


@admin.register(Advantage)
class AdvantageAdmin(TabbedTranslationAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    search_fields = ("title", "description")


@admin.register(AboutStat)
class AboutStatAdmin(TabbedTranslationAdmin):
    list_display = ("value", "label", "order")
    list_editable = ("order",)
    search_fields = ("value", "label")


@admin.register(Service)
class ServiceAdmin(TabbedTranslationAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)
    search_fields = ("title", "description")


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(TabbedTranslationAdmin):
    list_display = ("label", "key", "order")
    list_editable = ("order",)
    prepopulated_fields = {"key": ("label",)}


@admin.register(ProjectCase)
class ProjectCaseAdmin(TabbedTranslationAdmin):
    list_display = ("title", "is_featured", "order", "demo_url")
    list_editable = ("is_featured", "order")
    list_filter = ("is_featured", "categories")
    search_fields = ("title", "short_description")
    filter_horizontal = ("categories",)


@admin.register(WorkflowStep)
class WorkflowStepAdmin(TabbedTranslationAdmin):
    list_display = ("step_number", "title")
    ordering = ("step_number",)


@admin.register(FAQItem)
class FAQItemAdmin(TabbedTranslationAdmin):
    list_display = ("question", "order")
    list_editable = ("order",)
    search_fields = ("question", "answer")


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("name", "contact", "project_type", "lang", "created_at")
    list_filter = ("project_type", "lang", "created_at")
    search_fields = ("name", "contact", "message")
    readonly_fields = ("created_at",)