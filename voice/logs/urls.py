from django.urls import path
from . import views

app_name = "logs"

urlpatterns = [
    path("", views.upload_call_log, name="upload"),
    path("progress/<int:upload_id>/", views.upload_progress, name="progress"),
    path(
        "report/<int:upload_id>/download/",
        views.download_report,
        name="download_report",
    ),
     # NEW
    path(
        "report/<int:upload_id>/view/",
        views.view_report,
        name="view_report"
    ),
    path(
        "report/<int:upload_id>/preview/",
        views.preview_report,
        name="preview_report"
    ),
    path("reports/", views.reports_list, name="reports"),
    path("reports/<int:upload_id>/delete/", views.delete_report, name="delete_report"),
]
