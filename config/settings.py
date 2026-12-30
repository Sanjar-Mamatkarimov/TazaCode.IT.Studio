import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = (
    os.getenv("DJANGO_SECRET_KEY")
    or os.getenv("SECRET_KEY")
    or "dev-only-secret-key"
)

DEBUG = (
    os.getenv("DJANGO_DEBUG", os.getenv("DEBUG", "0")).strip().lower()
    in ("1", "true", "yes")
)

ALLOWED_HOSTS = list(
    {
        h.strip()
        for raw in (
            os.getenv("DJANGO_ALLOWED_HOSTS", ""),
            os.getenv("ALLOWED_HOSTS", ""),
        )
        for h in raw.split(",")
        if h.strip()
    }
    | {"127.0.0.1", "localhost", ".onrender.com", "tazacode-web.onrender.com"}
)

CSRF_TRUSTED_ORIGINS = list(
    {
        o.strip().rstrip("/")
        for raw in (
            os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", ""),
            os.getenv("CSRF_TRUSTED_ORIGINS", ""),
        )
        for o in raw.split(",")
        if o.strip()
    }
    | {"https://tazacode-web.onrender.com", "https://*.onrender.com"}
)

INSTALLED_APPS = [
    "jazzmin",
    "modeltranslation",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "drf_spectacular",
    "portfolio",
]

JAZZMIN_SETTINGS = {
    "site_title": "TazaCode Admin",
    "site_header": "TazaCode",
    "site_brand": "TazaCode",
    "welcome_sign": "Добро пожаловать в TazaCode",
    "copyright": "TazaCode",
    "search_model": ["portfolio.ProjectCase", "portfolio.Lead"],
    "show_sidebar": True,
    "navigation_expanded": True,
    "order_with_respect_to": [
        "portfolio.SiteSettings",
        "portfolio.SectionHeader",
        "portfolio.Advantage",
        "portfolio.AboutStat",
        "portfolio.Service",
        "portfolio.ProjectCategory",
        "portfolio.ProjectCase",
        "portfolio.WorkflowStep",
        "portfolio.FAQItem",
        "portfolio.Lead",
    ],
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "portfolio.SiteSettings": "fas fa-cog",
        "portfolio.SectionHeader": "fas fa-heading",
        "portfolio.Advantage": "fas fa-star",
        "portfolio.AboutStat": "fas fa-chart-bar",
        "portfolio.Service": "fas fa-briefcase",
        "portfolio.ProjectCategory": "fas fa-tags",
        "portfolio.ProjectCase": "fas fa-laptop-code",
        "portfolio.WorkflowStep": "fas fa-tasks",
        "portfolio.FAQItem": "fas fa-question-circle",
        "portfolio.Lead": "fas fa-envelope-open-text",
    },
    "default_icon_parents": "fas fa-chevron-circle-right",
    "default_icon_children": "fas fa-circle",
    "changeform_format": "horizontal_tabs",
    "language_chooser": False,
}

JAZZMIN_UI_TWEAKS = {
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-dark",
    "accent": "accent-teal",
    "navbar": "navbar-dark",
    "no_navbar_border": False,
    "navbar_fixed": True,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar": "sidebar-dark-teal",
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": False,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme": "darkly",
    "default_theme_mode": "dark",
    "button_classes": {
        "primary": "btn-outline-success",
        "secondary": "btn-outline-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
}

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL:
    import dj_database_url

    DATABASES["default"] = dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=600,
        ssl_require=not DEBUG,
    )

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "ru"
LANGUAGES = [
    ("ru", "Русский"),
    ("ky", "Кыргызча"),
    ("en", "English"),
]

USE_I18N = True
TIME_ZONE = "Asia/Bishkek"
USE_TZ = True

MODELTRANSLATION_DEFAULT_LANGUAGE = "ru"
MODELTRANSLATION_LANGUAGES = ("ru", "ky", "en")
MODELTRANSLATION_FALLBACK_LANGUAGES = ("ru", "en")

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
WHITENOISE_USE_FINDERS = False
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

CORS_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "DJANGO_CORS_ALLOWED_ORIGINS",
        os.getenv("CORS_ALLOWED_ORIGINS", ""),
    ).split(",")
    if o.strip()
]
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^http://(localhost|127\.0\.0\.1)(:\d+)?$",
]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TG_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = (
    os.getenv("TELEGRAM_CHAT_ID")
    or os.getenv("TG_NOTIFY_CHAT_ID")
    or os.getenv("TG_ADMIN_CHAT_IDS", "").split(",")[0].strip()
)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "TazaCode API",
    "DESCRIPTION": "API лендинга и приёма заявок (RU / KY / EN)",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}