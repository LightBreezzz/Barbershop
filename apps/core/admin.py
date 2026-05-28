from django.contrib import admin
from django.utils.html import format_html

from .models import AboutPage, BlogPost, Branch, ContactMessage


@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active")
    list_editable = ("is_active",)


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "metro", "phone", "working_hours", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("name", "address", "metro")


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "published_at", "is_published", "thumb")
    list_filter = ("is_published", "published_at")
    list_editable = ("is_published",)
    search_fields = ("title", "excerpt")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    readonly_fields = ("thumb",)

    @admin.display(description="Обложка")
    def thumb(self, obj):
        if obj.cover:
            return format_html('<img src="{}" width="80" style="object-fit:cover;">', obj.cover.url)
        return "—"


@admin.action(description="Отметить как обработанные")
def mark_processed(modeladmin, request, queryset):
    updated = queryset.update(is_processed=True)
    modeladmin.message_user(request, f"Обработано обращений: {updated}")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "created_at", "is_processed")
    list_filter = ("is_processed", "created_at")
    list_editable = ("is_processed",)
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "phone", "message", "created_at")
    actions = [mark_processed]

    def has_add_permission(self, request):
        # Сообщения создаются только с сайта
        return False
