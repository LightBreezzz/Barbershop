from django.contrib import admin
from django.utils.html import format_html

from .models import Product, Service, ServiceCategory


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 1
    fields = ("name", "price", "duration_minutes", "is_active")
    show_change_link = True


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "order", "services_count")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    inlines = [ServiceInline]

    @admin.display(description="Услуг")
    def services_count(self, obj):
        return obj.services.count()


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "duration_minutes", "is_active", "thumb")
    list_filter = ("category", "is_active")
    list_editable = ("price", "is_active")
    search_fields = ("name", "description")
    autocomplete_fields = ("category",)
    readonly_fields = ("thumb",)

    @admin.display(description="Фото")
    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="60" height="60" style="object-fit:cover;">',
                obj.image.url,
            )
        return "—"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock", "is_hit", "is_new", "is_active")
    list_filter = ("is_hit", "is_new", "is_active")
    list_editable = ("price", "stock", "is_hit", "is_new", "is_active")
    search_fields = ("name",)
