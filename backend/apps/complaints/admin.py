


from django.contrib import admin
from .models import Complaint, ComplaintResponse


class ComplaintResponseInline(admin.TabularInline):
    model = ComplaintResponse
    extra = 0


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "description", "user__username")
    inlines = [ComplaintResponseInline]


@admin.register(ComplaintResponse)
class ComplaintResponseAdmin(admin.ModelAdmin):
    list_display = ("complaint", "responder", "created_at")
    search_fields = ("complaint__title", "message")