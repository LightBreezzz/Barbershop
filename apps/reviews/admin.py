from django.contrib import admin, messages
from django.utils.html import format_html

from .models import Review


@admin.action(description="Опубликовать")
def publish_reviews(modeladmin, request, queryset):
    updated = queryset.update(is_published=True)
    modeladmin.message_user(request, f"Опубликовано отзывов: {updated}", messages.SUCCESS)


@admin.action(description="Снять с публикации")
def unpublish_reviews(modeladmin, request, queryset):
    updated = queryset.update(is_published=False)
    modeladmin.message_user(request, f"Снято с публикации: {updated}", messages.WARNING)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author_name", "rating", "short_text", "is_published", "created_at", "thumb")
    list_filter = ("is_published", "rating", "created_at")
    list_editable = ("is_published", "rating")
    search_fields = ("author_name", "text")
    actions = [publish_reviews, unpublish_reviews]
    readonly_fields = ("created_at", "thumb")

    @admin.display(description="Текст")
    def short_text(self, obj):
        return obj.text[:80] + "…" if len(obj.text) > 80 else obj.text

    @admin.display(description="Фото")
    def thumb(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit:cover;">',
                obj.photo.url,
            )
        return "—"
