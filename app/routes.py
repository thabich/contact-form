from flask import Blueprint, request, jsonify, current_app
from flask_babel import gettext as _
from app.forms import ContactForm
import requests, smtplib, logging
from email.mime.text import MIMEText
import bleach

root_bp = Blueprint("root", __name__)

HCAPTCHA_VERIFY_URL = "https://hcaptcha.com/siteverify"

def bleach_sanitize(text, allowed_tags=None, strip=True, remove_newlines=False):
    allowed_tags = allowed_tags or []
    cleaned = bleach.clean(text, tags=allowed_tags, strip=strip)
    if remove_newlines:
        cleaned = cleaned.replace("\n", " ").replace("\r", " ")
    return cleaned

@root_bp.route("/", methods=["POST"], endpoint="contact")
def contact():
    form = ContactForm()

    if not form.validate_on_submit():
        logging.warning(f"Ungültige Formulardaten von IP {request.remote_addr}")
        return jsonify({"success": False, "message": _("validation_fail")}), 400

    hcaptcha_token = request.form.get("h-captcha-response")

    try:
        response = requests.post(HCAPTCHA_VERIFY_URL, data={
            "secret": current_app.config["HCAPTCHA_SECRET_KEY"],
            "response": hcaptcha_token,
            "remoteip": request.remote_addr
        }, timeout=5)
        result = response.json()
        hcaptcha_success = result.get("success", False)
    except requests.RequestException as e:
        logging.error(f"hCaptcha Request Fehler: {e}, IP={request.remote_addr}")
        return jsonify({"success": False, "message": _("hcaptcha_error")}), 500

    if not hcaptcha_success:
        logging.warning(f"hCaptcha Validierung fehlgeschlagen: token={hcaptcha_token}, IP={request.remote_addr}")
        return jsonify({"success": False, "message": _("hcaptcha_fail")}), 403

    # Felder säubern
    name = bleach_sanitize(form.name.data, remove_newlines=True)
    email = bleach_sanitize(form.email.data, remove_newlines=True)
    subject = bleach_sanitize(form.subject.data, remove_newlines=True)
    message = bleach_sanitize(form.message.data)

    # Mailtext
    email_body = f"Name: {name}\nE-Mail: {email}\nBetreff: {subject}\n\nNachricht:\n{message}"
    msg = MIMEText(email_body)
    msg["Subject"] = f"[Kontaktformular] {subject}"
    msg["From"] = current_app.config["MAIL_DEFAULT_SENDER"]  # feste App-Adresse
    msg["To"] = current_app.config["MAIL_DEFAULT_SENDER"]

    try:
        with smtplib.SMTP(current_app.config["MAIL_SERVER"], current_app.config["MAIL_PORT"]) as server:
            server.send_message(msg)
        logging.info(f"Nachricht gesendet von {email} mit Betreff '{subject}', IP={request.remote_addr}")
        return jsonify({"success": True, "message": _("mail_success")}), 200
    except smtplib.SMTPException as e:
        logging.error(f"SMTP-Fehler: {e}, IP={request.remote_addr}")
        return jsonify({"success": False, "message": _("mail_fail")}), 500

# Flask Route um Token bereitzustellen
from flask_wtf.csrf import generate_csrf
from flask import jsonify

@root_bp.route("/csrf-token")
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})
