FROM ubuntu:22.04

# Basis-Pakete
RUN apt-get update && apt-get install -y \
    apache2 \
    libapache2-mod-wsgi-py3 \
    python3 \
    python3-venv \
    python3-pip \
    && apt-get clean

# Apache Mods aktivieren
RUN a2enmod wsgi rewrite headers

# Arbeitsverzeichnis
WORKDIR /var/www/

# Verzeichnisse
RUN mkdir contact site

# VENV für Flask App
RUN python3 -m venv /var/www/contact/venv
ENV VIRTUAL_ENV=/var/www/contact/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

COPY requirements.txt /var/www/contact/requirements.txt
# Installiere Abhängigkeiten
RUN pip install --upgrade pip
RUN if [ -f /var/www/contact/requirements.txt ]; then pip install -r /var/www/contact/requirements.txt; fi &&\
    mkdir  /var/www/contact/logs && chown www-data:www-data  /var/www/contact/logs &&\
    rm -f /etc/apache2/mods-enabled/alias.conf

# Apache Config
COPY apache_contact.conf /etc/apache2/sites-available/000-default.conf
COPY wsgi.py /var/www/contact/

COPY app/ /var/www/contact/app
RUN pybabel compile -d contact/app/translations
# Ports
EXPOSE 80

# CMD: Venv aktivieren und Apache starten
CMD ["/bin/bash", "-c", "source /var/www/contact/venv/bin/activate && apachectl -D FOREGROUND"]
