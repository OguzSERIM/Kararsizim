from django.contrib import admin

from .models import Option, Poll


class OptionInline(admin.TabularInline):
    model = Option
    extra = 0
    max_num = 5


@admin.action(description="Seçili anketleri gizle")
def hide_polls(modeladmin, request, queryset):
    queryset.update(is_hidden=True)


@admin.action(description="Seçili anketleri yeniden göster")
def show_polls(modeladmin, request, queryset):
    queryset.update(is_hidden=False)


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ("question", "author", "is_hidden", "created_at")
    list_filter = ("is_hidden",)
    search_fields = ("question",)
    inlines = [OptionInline]
    actions = [hide_polls, show_polls]