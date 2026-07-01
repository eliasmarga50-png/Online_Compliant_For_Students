


import csv
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet


class ReportService:

    @staticmethod
    def export_complaints_csv(queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="complaints_report.csv"'

        writer = csv.writer(response)
        writer.writerow(["ID", "Title", "User", "Status", "Created At"])

        for complaint in queryset:
            writer.writerow([
                complaint.id,
                complaint.title,
                complaint.user.username,
                complaint.status,
                complaint.created_at,
            ])

        return response

    @staticmethod
    def export_complaints_pdf(queryset):
        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="complaints_report.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)
        elements = []

        styles = getSampleStyleSheet()
        elements.append(Paragraph("Complaints Report", styles["Title"]))

        data = [["ID", "Title", "User", "Status", "Created At"]]

        for complaint in queryset:
            data.append([
                str(complaint.id),
                complaint.title,
                complaint.user.username,
                complaint.status,
                str(complaint.created_at),
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ]))

        elements.append(table)
        doc.build(elements)

        return response