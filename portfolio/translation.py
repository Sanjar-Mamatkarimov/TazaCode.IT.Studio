from modeltranslation.translator import TranslationOptions, register

from .models import (
    AboutStat,
    Advantage,
    FAQItem,
    ProjectCase,
    ProjectCategory,
    SectionHeader,
    Service,
    WorkflowStep,
)


@register(SectionHeader)
class SectionHeaderTranslationOptions(TranslationOptions):
    fields = ("title",)


@register(Advantage)
class AdvantageTranslationOptions(TranslationOptions):
    fields = ("title", "description")


@register(AboutStat)
class AboutStatTranslationOptions(TranslationOptions):
    fields = ("label",)


@register(Service)
class ServiceTranslationOptions(TranslationOptions):
    fields = ("title", "description")


@register(ProjectCategory)
class ProjectCategoryTranslationOptions(TranslationOptions):
    fields = ("label",)


@register(ProjectCase)
class ProjectCaseTranslationOptions(TranslationOptions):
    fields = ("title", "short_description", "full_description")


@register(WorkflowStep)
class WorkflowStepTranslationOptions(TranslationOptions):
    fields = ("title", "description")


@register(FAQItem)
class FAQItemTranslationOptions(TranslationOptions):
    fields = ("question", "answer")