# config.py (Test / Produktion)
import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    HCAPTCHA_SITE_KEY = os.environ.get("HCAPTCHA_SITE_KEY", "10000000-ffff-ffff-ffff-000000000001")  # Test-Key
    HCAPTCHA_SECRET_KEY = os.environ.get("HCAPTCHA_SECRET_KEY", "0x0000000000000000000000000000000000000000")  # Test-Key
    WTF_CSRF_ENABLED = True  # <-- nur für Tests / WSGI lokal
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "mailhog")  # z.B. Docker MailHog Container
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 1025))
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "no-reply@test.local")
    CONTACT_LOG_FILE = "/var/www/contact/logs/contact.log"
