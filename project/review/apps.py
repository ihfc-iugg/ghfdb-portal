"""App configuration for the review app."""

from django.apps import AppConfig


class GHFDBReviewConfig(AppConfig):
    """Config for the review app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "review"

    def ready(self):
        """Import the app's navigation entries."""
        # django-flex-menus discovers every installed app's "menus" module
        # itself, so this import is not what registers the entries.
        from . import menus  # noqa: F401
