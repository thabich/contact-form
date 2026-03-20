from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_babel import gettext as _
from app.forms import ContactForm
from app.config import Config
import requests, smtplib, logging
from email.mime.text import MIMEText

root_bp = Blueprint("root", __name__)  # Blueprint heißt "root"
# Logging
logging.basicConfig(
    filename="contact_form.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

HCAPTCHA_VERIFY_URL = "https://hcaptcha.com/siteverify"

@root_bp.route("/", methods=["GET", "POST"], endpoint="contact")
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        hcaptcha_token = request.form.get("h-captcha-response")

        # Test-Keys automatisch durchlassen
        if (current_app.config["HCAPTCHA_SITE_KEY"] == "10000000-ffff-ffff-ffff-000000000001" and
            current_app.config["HCAPTCHA_SECRET_KEY"] == "0x0000000000000000000000000000000000000000"):
            hcaptcha_success = True
        else:
            try:
                response = requests.post(HCAPTCHA_VERIFY_URL, data={
                    "secret": current_app.config["HCAPTCHA_SECRET_KEY"],
                    "response": hcaptcha_token,
                    "remoteip": request.remote_addr
                })
                result = response.json()
                hcaptcha_success = result.get("success", False)
            except requests.RequestException as e:
                logging.error(f"hCaptcha Request Fehler: {e}")
                hcaptcha_success = False

        if not hcaptcha_success:
            flash(_("hcaptcha_fail"), "danger")
            logging.warning(f"hCaptcha Validierung fehlgeschlagen: token={hcaptcha_token}")
            return redirect(url_for("root.contact"))

        # Felder säubern
        name = form.name.data.strip()
        email = form.email.data.strip()
        subject = form.subject.data.strip()
        message = form.message.data.strip()

        # Mailtext
        email_body = f"Name: {name}\nE-Mail: {email}\nBetreff: {subject}\n\nNachricht:\n{message}"
        msg = MIMEText(email_body)
        msg["Subject"] = f"[Kontaktformular] {subject}"
        msg["From"] = current_app.config["MAIL_DEFAULT_SENDER"]
        msg["To"] = current_app.config["MAIL_DEFAULT_SENDER"]

        try:
            with smtplib.SMTP(current_app.config["MAIL_SERVER"], current_app.config["MAIL_PORT"]) as server:
                server.send_message(msg)
            flash(_("mail_success"), "success")
            logging.info(f"Nachricht gesendet von {email} mit Betreff '{subject}'")
        except smtplib.SMTPException as e:
            logging.error(f"SMTP-Fehler: {e}")
            flash(_("mail_fail"), "danger")

        return redirect(url_for("root.contact"))

    return render_template("contact.html", form=form, hcaptcha_site_key=current_app.config["HCAPTCHA_SITE_KEY"])
