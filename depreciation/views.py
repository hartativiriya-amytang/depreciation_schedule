from io import BytesIO

from django.http import FileResponse
from django.shortcuts import render
from django.views import View
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import DepreciationGenerateSerializer
from .services import build_report_bytes, safe_report_filename


def generate_report_response(uploaded, client_name: str = "", year: int | None = None) -> FileResponse:
    """Proses upload sepenuhnya di memory dan kembalikan file hasil.

    Tidak ada apapun yang ditulis ke database atau ke disk/storage.
    File upload dan hasil generate hanya hidup selama request ini berlangsung.
    """
    input_bytes = uploaded.read()
    output_io, metadata = build_report_bytes(BytesIO(input_bytes), client_name=client_name or None, year=year)
    filename = safe_report_filename(metadata.client_name, metadata.year)

    response = FileResponse(
        output_io,
        as_attachment=True,
        filename=filename,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["X-Row-Count"] = str(metadata.row_count)
    return response


class DepreciationUploadPageView(View):
    """Simple browser frontend for non-technical users."""
    template_name = "depreciation/upload.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        uploaded = request.FILES.get("excel_file")
        client_name = (request.POST.get("client_name") or "").strip()
        year_text = (request.POST.get("year") or "").strip()

        if not uploaded:
            return render(request, self.template_name, {"error": "Please upload an .xlsx file."})

        if not uploaded.name.lower().endswith(".xlsx"):
            return render(request, self.template_name, {"error": "Only .xlsx files are supported."})

        year = None
        if year_text:
            try:
                year = int(year_text)
            except ValueError:
                return render(request, self.template_name, {"error": "Year must be numeric, for example 2025."})
            if year < 1900 or year > 2100:
                return render(request, self.template_name, {"error": "Year must be between 1900 and 2100."})

        try:
            return generate_report_response(uploaded=uploaded, client_name=client_name, year=year)
        except Exception as exc:
            return render(request, self.template_name, {"error": str(exc)})


class DepreciationGenerateView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        request=DepreciationGenerateSerializer,
        responses={
            200: OpenApiResponse(response=OpenApiTypes.BINARY, description="Generated Excel report"),
            400: OpenApiResponse(description="Validation or generation error"),
        },
        description=(
            "Upload an .xlsx asset register and immediately download the generated depreciation schedule. "
            "Nothing is persisted server-side; the file is processed in-memory for this request only."
        ),
    )
    def post(self, request, *args, **kwargs):
        serializer = DepreciationGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded = serializer.validated_data["excel_file"]
        client_name = serializer.validated_data.get("client_name", "").strip()
        year = serializer.validated_data.get("year")

        try:
            return generate_report_response(uploaded=uploaded, client_name=client_name, year=year)
        except Exception as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
