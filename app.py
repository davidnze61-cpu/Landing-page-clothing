from pathlib import Path
import os
import smtplib
from email.message import EmailMessage

from flask import Flask, redirect, request, send_from_directory, url_for

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent


@app.route('/')
def home():
    return send_from_directory(BASE_DIR, 'Order.html')


@app.route('/send-email', methods=['POST'])
def send_email():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    message = request.form.get('message', '').strip()

    if not name or not email or not message:
        return 'Please fill in all fields.', 400

    smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    smtp_user = os.getenv('SMTP_USER', '')
    smtp_pass = os.getenv('SMTP_PASS', '')
    to_email = os.getenv('TO_EMAIL', smtp_user)

    if not smtp_user or not smtp_pass:
        return 'Email settings are not configured.', 500

    msg = EmailMessage()
    msg['Subject'] = f'New contact message from {name}'
    msg['From'] = smtp_user
    msg['To'] = to_email
    msg.set_content(
        f'Name: {name}\n'
        f'Email: {email}\n\n'
        f'Message:\n{message}'
    )

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
    except Exception as exc:
        return f'Failed to send email: {exc}', 500

    return redirect(url_for('home', _anchor='contact'))


if __name__ == '__main__':
    app.run(debug=True)
