# MtaaCare — Report • Resolve • Thrive

## Project Overview

MtaaCare is a community issue reporting and management system designed to help residents report local problems and follow their progress.

The system uses AI to assist with categorising reported issues and assessing their urgency. Administrators can review reports and assign them to response teams, while teams update the progress until issues are resolved.

## Main Features

- Resident registration and login.
- Community issue reporting.
- AI-assisted report categorisation and urgency assessment.
- Administrative report review and assignment.
- Response team dashboard and status updates.
- Resident report tracking and progress notifications.
- County, constituency and ward location selection.

## Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- HTML
- CSS
- Bootstrap
- JavaScript

## Running the Project Locally

1. Open PowerShell in the project folder.
2. Activate the virtual environment:

   `.\venv\Scripts\Activate.ps1`

3. Load the Django secret key into the current PowerShell session:

   `$env:DJANGO_SECRET_KEY = [Environment]::GetEnvironmentVariable("DJANGO_SECRET_KEY", "User")`

4. Start the development server:

   `python manage.py runserver`

5. Open the application in your browser:

   `http://127.0.0.1:8000/`

## Project Purpose

MtaaCare aims to make community issue reporting more organised, transparent and accessible by connecting residents, administrators and response teams through one system.