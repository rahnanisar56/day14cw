from io import BytesIO
from django.shortcuts import render
from django.http import HttpResponse
from django.template.loader import get_template, render_to_string
from django.utils.html import strip_tags
from django.core.mail import send_mail
from xhtml2pdf import pisa
from .forms import CertificateForm

def generate_certificate_pdf(data):

    template = get_template("certificate.html")

    html = template.render({
        "student_name": data["student_name"],
        "course_name": data["course_name"],
        "completion_date": data["completion_date"],
    })

    buffer = BytesIO()

    pisa_status = pisa.CreatePDF(html, dest=buffer)

    if pisa_status.err:
        return None

    return buffer

def send_certificate_email(data):

    subject = "Course Completion Certificate"

    from_email = "your_email@gmail.com"

    recipient_list = [data["student_email"]]

    html_message = render_to_string(
        "certificate_email.html",
        {
            "student_name": data["student_name"],
            "course_name": data["course_name"],
            "completion_date": data["completion_date"],
        },
    )

    plain_message = strip_tags(html_message)

    send_mail(
        subject,
        plain_message,
        from_email,
        recipient_list,
        html_message=html_message,
    )
    
    
def home(request):

    if request.method == "POST":

        form = CertificateForm(request.POST)

        if form.is_valid():

            data = form.cleaned_data

            # Generate PDF
            pdf = generate_certificate_pdf(data)

            if pdf is None:
                return HttpResponse("PDF generation failed.")

            # Send Email
            send_certificate_email(data)

            # Download PDF
            response = HttpResponse(
                pdf.getvalue(),
                content_type="application/pdf"
            )

            response["Content-Disposition"] = (
                'attachment; filename="certificate.pdf"'
            )

            return response

    else:
        form = CertificateForm()

    return render(request, "form.html", {"form": form})