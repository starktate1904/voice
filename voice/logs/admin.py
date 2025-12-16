from django.contrib import admin
from .models import CallLogUpload


@admin.register(CallLogUpload)
class CallLogUploadAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "status",
        "uploaded_by",
        "uploaded_at",
        "total_calls",
        "total_minutes",
    )
    list_filter = ("status", "uploaded_at")
    search_fields = ("most_called_number",)


# Register your models here.
