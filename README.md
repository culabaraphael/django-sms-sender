# SMS Sender (Django)

A Django web app where a user enters a recipient phone number and a message, and the app sends the SMS through the TextBee gateway.

## Group members and responsibilities
| Member | Responsibility |
|---|---|
| (name) | Django setup, views, URLs |
| (name) | UI, forms, validation, feedback |
| (name) | SMS integration, testing, documentation, demo |

## Main features
- SMS form (phone number, message, Send button)
- Validation for empty and invalid inputs (Philippine and international formats)
- Error handling for missing or wrong API key, network errors, and provider rejection
- Character counter
- History of the last 10 sending attempts
- CSRF protection on the form

## Technologies
Python, Django, HTML/CSS, requests, python-dotenv, TextBee SMS gateway.

## Installation
```bash
git clone <your-repo-url>
cd <repo-folder>
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS or Linux
pip install -r requirements.txt
python manage.py migrate
```

## Configure the SMS provider (TextBee)
1. Create an account at textbee.dev and verify your email.
2. Install the TextBee Android app on a phone with a SIM and register the device.
3. Create an API key in the TextBee dashboard.
4. Copy `.env.example` to `.env` and fill in your own values. Never commit `.env`.

## Run
```bash
cd <repo-folder>
venv\Scripts\activate  
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Testing
```bash
python manage.py test
```
Automated tests mock the provider, so no real SMS is sent. Manual test results: (fill in a table of your own test cases and results here).

## Known limitations
- A successful response from TextBee means the message was accepted, not that it was delivered. Delivery status is not tracked yet.
