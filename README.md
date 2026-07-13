# Depreciation Schedule API

A lightweight Django project that accepts an Excel asset register, processes it in memory, and returns a downloadable depreciation schedule workbook.

This application is intentionally stateless:

- No asset data is persisted to a database.
- No uploaded file is stored on disk.
- No report history is retained.
- The workbook is generated and streamed back to the browser or API client in the current request.

## Project purpose

The service is designed to help a user upload an `.xlsx` asset register, then immediately receive a depreciation schedule report in Excel format. The report can be generated through:

- a browser form at `/`
- an API endpoint at `/api/depreciation/generate/`
- OpenAPI documentation at `/docs/`

## Core architecture

The project uses Django 5 with Django REST Framework and drf-spectacular.

### Main components

- `config/settings.py` configures the Django app, REST API, static files, database, and admin UI.
- `config/urls.py` wires the main routes, including the upload page, API routes, schema docs, and health endpoint.
- `depreciation/views.py` contains the browser upload page and the API view used to generate the Excel file.
- `depreciation/serializers.py` validates the uploaded file and optional metadata.
- `depreciation/services.py` performs the actual processing:
  - reads the uploaded workbook,
  - maps headers to expected fields,
  - parses numeric/date values,
  - calculates monthly depreciation schedules,
  - writes the final report workbook and returns the resulting bytes.
- `templates/depreciation/upload.html` provides a simple HTML form for manual use.

## Business behavior

### Supported input workbook requirements

The uploaded workbook must include these required columns (aliases are accepted):

- `No` / `Number` / `Nomor`
- `Description` / `Asset Description` / `Asset Name` / `Asset`
- `Account Code` / `Account` / `Kode Akun`
- `Unit` / `Qty` / `Quantity`
- `Purchase Date`
- `Useful Life (in months)`
- `Asset Amount`
- `Depreciation Method`

Optional columns that may be present include:

- `Client Name`
- `Year`

The service scans the workbook header row and attempts to match those names using normalized aliases.

### Supported depreciation methods

The current implementation supports two depreciation methods:

1. `Straight Line`
2. `Double Declining Balance` / `DDB`

If the method is not recognized, the app raises a validation error explaining the unsupported value.

### Output behavior

The generated workbook contains:

- client information,
- report period / year,
- one row per asset,
- beginning book value,
- monthly depreciation values for all 12 months,
- total depreciation,
- ending book value.

The workbook is formatted and styled before being sent back to the client.

## API documentation

### Browser frontend

- Route: `/`
- Method: `GET` and `POST`
- Purpose: non-technical users can upload an `.xlsx` file and generate the report directly in the browser.

### API endpoint

- Route: `/api/depreciation/generate/`
- Method: `POST`
- Request content type: multipart form data
- Response: an `.xlsx` file download

#### Request fields

- `excel_file` (required): the source asset register workbook in `.xlsx` format
- `client_name` (optional): overrides the client name from the upload file
- `year` (optional): overrides the year from the upload file

#### Response behavior

On success, the endpoint returns:

- an Excel file attachment
- an `X-Row-Count` response header containing the number of processed assets

On failure, the endpoint returns a `400 Bad Request` response with a human-readable `detail` message.

## Available routes

- `/` → upload page
- `/admin/` → Django admin
- `/api/depreciation/generate/` → depreciation generation API
- `/api/schema/` → OpenAPI schema endpoint
- `/docs/` → Swagger UI for the API
- `/health/` → lightweight health check returning `{"status": "ok"}`

## Data and storage model

There are no application models in the depreciation app by design.

The project purposely avoids database persistence and file storage. The uploaded workbook and generated workbook are processed in memory only.

## Configuration

### Python dependencies

The `requirements.txt` file includes:

- Django
- Django REST Framework
- drf-spectacular
- django-jazzmin
- openpyxl
- whitenoise
- gunicorn

### Environment variables

The project supports the following optional environment variables:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`

If these are not set, the app falls back to development defaults defined in `config/settings.py`.

## Run locally

### 1. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install the project dependencies

```bash
pip install -r requirements.txt
```

### 3. Apply database migrations

```bash
python manage.py migrate
```

### 4. Start the Django development server

```bash
python manage.py runserver 0.0.0.0:8000
```

### 5. Open the app

- Browser upload page: `http://127.0.0.1:8000/`
- API documentation: `http://127.0.0.1:8000/docs/`

## Production startup

The repository includes `start.sh`, which is set up to:

1. activate a local virtual environment if it exists,
2. install dependencies,
3. run migrations,
4. collect static files,
5. launch the app with Gunicorn.

## Testing

The project includes service-level tests in `depreciation/tests.py` covering:

- straight-line depreciation behavior,
- double-declining balance behavior,
- workbook generation from a sample upload file when the sample exists.

Run tests using:

```bash
python manage.py test
```

## Notes

- The project uses SQLite by default in development.
- Static files are served through WhiteNoise.
- The admin UI uses Django Jazzmin with a dark theme.
- The OpenAPI schema is available through the Swagger page at `/docs/`.

## Summary

This project is a focused, stateless Excel-based depreciation reporting application. Its main value is the ability to turn a raw asset register workbook into a formatted depreciation schedule instantly, with no server-side persistence.
