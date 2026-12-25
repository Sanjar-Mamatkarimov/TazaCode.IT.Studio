from rest_framework import serializers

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


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = ("telegram_url", "whatsapp_url", "instagram_url")


class SectionHeaderSerializer(serializers.ModelSerializer):
    class Meta:
        model = SectionHeader
        fields = ("key", "title")


class AdvantageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Advantage
        fields = ("id", "icon", "title", "description", "order")


class AboutStatSerializer(serializers.ModelSerializer):
    class Meta:
        model = AboutStat
        fields = ("id", "value", "label", "order")


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ("id", "title", "description", "order")


class ProjectCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectCategory
        fields = ("id", "key", "label", "order")


class ProjectCaseSerializer(serializers.ModelSerializer):
    cover_image = serializers.SerializerMethodField()
    categories = serializers.SlugRelatedField(many=True, read_only=True, slug_field="key")

    class Meta:
        model = ProjectCase
        fields = (
            "id",
            "title",
            "short_description",
            "full_description",
            "cover_image",
            "tags",
            "demo_url",
            "categories",
            "is_featured",
            "order",
        )

    def get_cover_image(self, obj):
        request = self.context.get("request")
        if obj.cover_image and request:
            return request.build_absolute_uri(obj.cover_image.url)
        return obj.cover_image.url if obj.cover_image else None


class WorkflowStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkflowStep
        fields = ("id", "step_number", "title", "description")


class FAQItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQItem
        fields = ("id", "question", "answer", "order")


class LandingResponseSerializer(serializers.Serializer):
    lang = serializers.CharField()
    settings = SiteSettingsSerializer(allow_null=True)
    headers = serializers.DictField(child=serializers.CharField())
    advantages = AdvantageSerializer(many=True)
    about_stats = AboutStatSerializer(many=True)
    services = ServiceSerializer(many=True)
    categories = ProjectCategorySerializer(many=True)
    cases = ProjectCaseSerializer(many=True)
    workflow = WorkflowStepSerializer(many=True)
    faq = FAQItemSerializer(many=True)


class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = ("id", "name", "contact", "project_type", "message", "lang", "created_at")
        read_only_fields = ("id", "created_at")