import logging

from django.utils import translation
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from bot.notify import send_lead_notification

from .models import (
    AboutStat,
    Advantage,
    FAQItem,
    ProjectCase,
    ProjectCategory,
    SectionHeader,
    Service,
    SiteSettings,
    WorkflowStep,
)
from .serializers import (
    AboutStatSerializer,
    AdvantageSerializer,
    FAQItemSerializer,
    LandingResponseSerializer,
    LeadSerializer,
    ProjectCaseSerializer,
    ProjectCategorySerializer,
    ServiceSerializer,
    SiteSettingsSerializer,
    WorkflowStepSerializer,
)

SUPPORTED_LANGS = ("ru", "ky", "en")
logger = logging.getLogger(__name__)


class LandingDataView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                enum=list(SUPPORTED_LANGS),
                default="ru",
                description="Язык контента (ru, ky, en)",
            )
        ],
        responses={200: LandingResponseSerializer},
        tags=["Landing"],
    )
    def get(self, request):
        lang = request.query_params.get("lang", "ru").lower()
        if lang not in SUPPORTED_LANGS:
            lang = "ru"
        with translation.override(lang):
            site_settings = SiteSettings.objects.first()
            headers = {
                h.key: h.title for h in SectionHeader.objects.all()
            }
            cases_qs = ProjectCase.objects.prefetch_related("categories").filter(is_featured=True)

            payload = {
                "lang": lang,
                "settings": SiteSettingsSerializer(site_settings).data if site_settings else None,
                "headers": headers,
                "advantages": AdvantageSerializer(Advantage.objects.all(), many=True).data,
                "about_stats": AboutStatSerializer(AboutStat.objects.all(), many=True).data,
                "services": ServiceSerializer(Service.objects.all(), many=True).data,
                "categories": ProjectCategorySerializer(ProjectCategory.objects.all(), many=True).data,
                "cases": ProjectCaseSerializer(cases_qs, many=True, context={"request": request}).data,
                "workflow": WorkflowStepSerializer(WorkflowStep.objects.all(), many=True).data,
                "faq": FAQItemSerializer(FAQItem.objects.all(), many=True).data,
            }
        return Response(payload, status=status.HTTP_200_OK)


class LeadCreateView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        request=LeadSerializer,
        responses={201: OpenApiTypes.OBJECT},
        tags=["Leads"],
    )
    def post(self, request):
        serializer = LeadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lead = serializer.save()
        try:
            send_lead_notification(
                name=lead.name,
                contact=lead.contact,
                service=lead.get_project_type_display(),
                message=lead.message,
            )
        except Exception:
            logger.exception("Lead #%s was saved, but Telegram notification failed", lead.id)
            return Response(
                {"ok": True, "id": lead.id, "telegram": False},
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"ok": True, "id": lead.id, "telegram": True},
            status=status.HTTP_201_CREATED,
        )