from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Notice, Response, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Profile", {"fields": ("nickname", "profile_image")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Profile", {"fields": ("nickname", "profile_image")}),
    )
    list_display = ("username", "nickname", "email", "is_staff")


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("id", "type", "status", "owner", "date", "created_at")
    list_filter = ("type", "status")
    search_fields = ("venue", "contact", "description", "owner__username")


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("id", "notice", "responder", "created_at")
    search_fields = ("message", "notice__description", "responder__username")
