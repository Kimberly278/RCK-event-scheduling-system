# Event Calendar in Django

https://www.youtube.com/watch?v=HvnPeeLEVq0&t=0s

# Demo
![image](https://user-images.githubusercontent.com/39632170/123464377-88ec3600-d60e-11eb-8df6-88a138d23126.png)


## How To Setup
```
git clone https://github.com/sajib1066/event-calendar.git
```
```
cd event-calendar
```
```
python3 -m venv venv
```
```Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
# then activate as before:
& "C:\Users\kimbe\OneDrive\Desktop\bcc-eventcalendar\calendarenv\Scripts\Activate.ps1"
source venv/bin/activate
```
```
pip install -r requirements.txt
```
```
python manage.py makemigrations
```
```
python manage.py migrate
```
```
python manage.py createsuperuser
```
```
python manage.py runserver
```
aikl mvqs bjzv ubnz

## New changes: email distribution & event fields

This branch adds:

- An email distribution feature (header button + dashboard form) that sends emails via the SMTP settings configured in `eventcalendar/settings.py`. Configure these with environment variables (see below).
- Event model schema updated: `description` was replaced by `head`, `importance`, and `location`. A migration has been added.

Apply database migrations after pulling these changes:

```powershell
python manage.py migrate
```

Environment variables required for email (example PowerShell):

```powershell
$env:EMAIL_HOST_USER = 'your.email@gmail.com'
$env:EMAIL_HOST_PASSWORD = 'your_app_password'
$env:NOTIFY_EMAIL_LIST = 'alice@example.com,bob@example.com'
```

Notes:
- For Gmail accounts use an App Password (recommended) or OAuth2. Do not commit credentials to source control.
- If you want the dashboard "Recipients" field to override the configured list, enable the recipients override in the backend (I can add this if you want).