from pathlib import Path

from django.conf import settings
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404

from .forms import CallLogUploadForm
from .models import CallLogUpload
from .services import analyze_call_log
from .pdf_report import generate_call_log_pdf
from .exceptions import VoiceBaseException


@login_required
def upload_call_log(request):
    """
    Upload call log file, analyze it, and generate executive PDF
    with real-time progress updates.
    """
    form = CallLogUploadForm()
    upload_instance = None

    if request.method == "POST":
        form = CallLogUploadForm(request.POST, request.FILES)

        if form.is_valid():
            with transaction.atomic():
                upload_instance = CallLogUpload.objects.create(
                    uploaded_by=request.user,
                    file=form.cleaned_data["file"],
                    status="VALIDATING",
                    progress=5,
                    status_message="Validating uploaded file",
                )

            try:
                # 🔹 Validation stage
                upload_instance.file.open("rb")
                upload_instance.status = "PROCESSING"
                upload_instance.progress = 15
                upload_instance.status_message = "Reading call log file"
                upload_instance.save(update_fields=[
                    "status", "progress", "status_message"
                ])

                # 🔹 Analysis stage
                summary = analyze_call_log(upload_instance.file)

                upload_instance.progress = 65
                upload_instance.status_message = "Analyzing call patterns"
                upload_instance.save(update_fields=[
                    "progress", "status_message"
                ])

                # 🔹 Store analysis results
                upload_instance.total_calls = summary["total_calls"]
                upload_instance.total_minutes = summary["total_minutes"]
                upload_instance.most_called_number = summary["most_called_number"]
                upload_instance.busiest_day = summary["busiest_day"]
                upload_instance.save(update_fields=[
                    "total_calls",
                    "total_minutes",
                    "most_called_number",
                    "busiest_day",
                ])

                # 🔹 PDF generation stage
                upload_instance.status = "GENERATING"
                upload_instance.progress = 80
                upload_instance.status_message = "Generating executive PDF report"
                upload_instance.save(update_fields=[
                    "status", "progress", "status_message"
                ])

                report_dir = Path(settings.MEDIA_ROOT) / "reports"
                report_dir.mkdir(parents=True, exist_ok=True)

                report_path = report_dir / f"voice_call_report_{upload_instance.id}.pdf"

                generate_call_log_pdf(
                    summary,
                    report_path,
                    analyst=request.user.get_username(),
                )

                # 🔹 Completion
                upload_instance.mark_completed()

                messages.success(
                    request,
                    "Call log analyzed successfully. Executive report generated."
                )

               
            except VoiceBaseException as e:
                upload_instance.mark_failed(str(e))
                messages.error(request, str(e))

            # except Exception as e:
            #     upload_instance.mark_failed("Unexpected system error.")
            #     messages.error(
            #         request,
            #         "Unexpected system error while processing the file."
            #     )

            except Exception as e:
                upload_instance.status = "FAILED"
                upload_instance.error_message = str(e)
                upload_instance.save()

        
                raise  # 👈 LET DJANGO SHOW THE REAL ERROR

                        # 🔥 AJAX response (NO PAGE RELOAD)
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({
                    "upload_id": upload_instance.id
                })



    return render(
        request,
        "layouts/logs/upload.html",
        {
            "form": form,
            "upload": upload_instance,
        }
    )

# logs/views.py
from django.http import FileResponse, Http404
from pathlib import Path
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import CallLogUpload


@login_required
def preview_report(request, upload_id):
    upload = get_object_or_404(
        CallLogUpload,
        id=upload_id,
        uploaded_by=request.user
    )

    pdf_url = settings.MEDIA_URL + f"reports/voice_call_report_{upload.id}.pdf"

    response = render(
        request,
        "layouts/logs/report_preview.html",
        {"pdf_url": pdf_url}
    )

    response["X-Frame-Options"] = "SAMEORIGIN"
    response["Content-Security-Policy"] = "frame-ancestors 'self'"

    return response




@login_required
def view_report(request, upload_id):
    upload = get_object_or_404(
        CallLogUpload,
        id=upload_id,
        uploaded_by=request.user
    )

    report_path = (
        Path(settings.MEDIA_ROOT)
        / "reports"
        / f"voice_call_report_{upload.id}.pdf"
    )

    if not report_path.exists():
        raise Http404("Report not found")

    # 🔥 INLINE DISPLAY (THIS IS THE KEY)
    response = FileResponse(
        open(report_path, "rb"),
        content_type="application/pdf"
    )
    response["Content-Disposition"] = (
        f'inline; filename="voice_call_report_{upload.id}.pdf"'
    )

    return response


@login_required
def upload_progress(request, upload_id):
    """
    Progress polling endpoint for frontend.
    """
    upload = get_object_or_404(
        CallLogUpload,
        id=upload_id,
        uploaded_by=request.user
    )

    return JsonResponse({
        "status": upload.status,
        "progress": upload.progress,
        "message": upload.status_message,
        "error": upload.error_message,

        # 🔥 POI DATA
        "most_called_number": upload.most_called_number,
        "total_calls": upload.total_calls,
        "total_minutes": upload.total_minutes,
    })

@login_required
def reports_list(request):
    reports = CallLogUpload.objects.filter(
        uploaded_by=request.user,
        status="COMPLETED"
    )

    return render(
        request,
        "layouts/logs/reports.html",
        {"reports": reports}
    )

@login_required
def delete_report(request, upload_id):
    upload = get_object_or_404(
        CallLogUpload,
        id=upload_id,
        uploaded_by=request.user
    )

    # delete PDF file
    report_path = Path(settings.MEDIA_ROOT) / "reports" / f"voice_call_report_{upload.id}.pdf"
    if report_path.exists():
        report_path.unlink()

    upload.delete()
    messages.success(request, "Report deleted successfully.")

    return redirect("logs:reports")


@login_required
def download_report(request, upload_id):
    """
    Securely download generated PDF report.
    Only the owner may access the report.
    """
    upload = get_object_or_404(
        CallLogUpload,
        id=upload_id,
        uploaded_by=request.user
    )

    report_path = (
        Path(settings.MEDIA_ROOT)
        / "reports"
        / f"voice_call_report_{upload.id}.pdf"
    )

    if not report_path.exists():
        raise Http404("Report not found.")

    return FileResponse(
        open(report_path, "rb"),
        as_attachment=True,
        filename=report_path.name,
        content_type="application/pdf",
    )
