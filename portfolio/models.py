from django.db import models


class SiteSettings(models.Model):
    telegram_url = models.URLField(blank=True)
    whatsapp_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    class Meta:
        verbose_name = "Настройка сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return "Site Settings"


class SectionHeader(models.Model):
    """Заголовки секций лендинга (переводятся через modeltranslation)."""
    key = models.SlugField(unique=True)
    title = models.CharField(max_length=255, verbose_name="Заголовок")

    class Meta:
        ordering = ["key"]
        verbose_name = "Заголовок секции"
        verbose_name_plural = "Заголовки секций"

    def __str__(self):
        return f"{self.key}: {self.title}"


class Advantage(models.Model):
    """Блок «Почему выбирают TazaCode?»."""
    icon = models.CharField(max_length=50, blank=True, verbose_name="Иконка")
    title = models.CharField(max_length=120, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Преимущество"
        verbose_name_plural = "Преимущества"

    def __str__(self):
        return self.title


class AboutStat(models.Model):
    """Карточки блока «Коротко о нас»."""
    value = models.CharField(max_length=20, verbose_name="Значение")
    label = models.CharField(max_length=255, verbose_name="Подпись")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Показатель «О нас»"
        verbose_name_plural = "Показатели «О нас»"

    def __str__(self):
        return f"{self.value} — {self.label}"


class Service(models.Model):
    """Услуги студии."""
    title = models.CharField(max_length=140, verbose_name="Название")
    description = models.TextField(verbose_name="Описание")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"

    def __str__(self):
        return self.title


class ProjectCategory(models.Model):
    key = models.SlugField(unique=True)
    label = models.CharField(max_length=60, verbose_name="Название")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Категория проектов"
        verbose_name_plural = "Категории проектов"

    def __str__(self):
        return self.label


class ProjectCase(models.Model):
    title = models.CharField(max_length=180, verbose_name="Название")
    short_description = models.TextField(verbose_name="Краткое описание")
    full_description = models.TextField(blank=True, verbose_name="Подробное описание")
    cover_image = models.ImageField(upload_to="cases/", blank=True, null=True, verbose_name="Обложка")
    tags = models.JSONField(default=list, blank=True, verbose_name="Теги")
    demo_url = models.URLField(blank=True, verbose_name="Ссылка")
    categories = models.ManyToManyField(ProjectCategory, related_name="cases", blank=True, verbose_name="Категории")
    is_featured = models.BooleanField(default=True, verbose_name="Показывать на главной")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Кейс"
        verbose_name_plural = "Кейсы"

    def __str__(self):
        return self.title


class WorkflowStep(models.Model):
    """Этапы блока «Как мы работаем»."""
    step_number = models.PositiveIntegerField(default=1, verbose_name="Номер этапа")
    title = models.CharField(max_length=140, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")

    class Meta:
        ordering = ["step_number", "id"]
        verbose_name = "Этап работы"
        verbose_name_plural = "Этапы работы"

    def __str__(self):
        return f"{self.step_number}. {self.title}"


class FAQItem(models.Model):
    """Вопросы и ответы FAQ."""
    question = models.CharField(max_length=255, verbose_name="Вопрос")
    answer = models.TextField(verbose_name="Ответ")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Вопрос FAQ"
        verbose_name_plural = "FAQ"

    def __str__(self):
        return self.question


class Lead(models.Model):
    PROJECT_TYPES = [
        ("site", "Сайт"),
        ("crm", "CRM"),
        ("bot", "Telegram-бот"),
        ("api", "API / Backend"),
        ("other", "Другое"),
    ]
    name = models.CharField(max_length=120, verbose_name="Имя")
    contact = models.CharField(max_length=160, verbose_name="Контакт")
    project_type = models.CharField(max_length=32, choices=PROJECT_TYPES, default="site", verbose_name="Тип проекта")
    message = models.TextField(blank=True, verbose_name="Описание задачи")
    lang = models.CharField(max_length=8, default="ru", verbose_name="Язык")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self):
        return f"{self.name} ({self.contact})"