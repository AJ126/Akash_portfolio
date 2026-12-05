from django.contrib import admin

from .models import ContactMessage, Project


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "featured", "project_link")
    list_filter = ("start_date", "end_date")
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
