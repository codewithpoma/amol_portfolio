# Deployment

The project runs on any host that supports Python 3.11 or later and WSGI. Nothing here needs a paid
service, apart from a domain name if you want your own.

## Before you update the site that is already live

This version reads its settings from the environment and **will not start in production
without a secret key**. Set the variables first, then update the code.

The secret key used by earlier versions is in the public Git history, so do not reuse it.
A new key signs everyone out of the admin; it does not affect stored messages.

## 1. Settings

Create `.env` next to `manage.py` on the server:

```ini
DJANGO_DEBUG=False
DJANGO_SECRET_KEY='<new key>'
DJANGO_ALLOWED_HOSTS=example.com,www.example.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://example.com,https://www.example.com
SITE_URL=https://example.com
EMAIL_HOST_USER=<sending address>
DJANGO_EMAIL_HOST_PASSWORD=<app password>
CONTACT_RECIPIENT_EMAIL=<address that receives enquiries>
```

Generate the key on the server:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Gmail needs an [app password](https://support.google.com/accounts/answer/185833), which
requires 2-Step Verification.

### Behind a proxy

Most hosts, including PythonAnywhere, end HTTPS at a proxy in front of Django. Without the
next setting, the HTTPS redirect can loop there:

```ini
DJANGO_BEHIND_PROXY=True
```

Use it only if the proxy sets `X-Forwarded-Proto` itself and adds the visitor's address to
the end of `X-Forwarded-For`. Otherwise visitors could forge both.

## 2. Install and prepare

Run these on every deployment, then reload the web app:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

The check can still show W005 and W021. They concern subdomains and browser preload lists,
which are optional and hard to undo.

## 3. Start the site

**PythonAnywhere:** in the Web tab, point the WSGI file to `amol_portfolio.wsgi`. Map
`/static/` to the `staticfiles` folder, or leave the mapping out and WhiteNoise serves the
files.

**Your own server:** install `requirements-production.txt` and run Gunicorn behind a web
server such as Nginx or Caddy:

```bash
gunicorn amol_portfolio.wsgi --workers 2 --bind 127.0.0.1:8000
```

## 4. Database

SQLite is enough for one server with this amount of data. Include `db.sqlite3` in your
backups, because it holds the contact messages.

For PostgreSQL, install `requirements-production.txt` and set `DB_ENGINE=postgresql` with
`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT`. To move existing messages:

```bash
python manage.py dumpdata portfolio --output messages.json   # with the old settings
python manage.py migrate                                     # with the new settings
python manage.py loaddata messages.json
```

Delete `messages.json` afterwards. It contains personal data.

## 5. Domain and HTTPS

1. Check that your hosting plan supports custom domains.
2. At your domain registrar, create the DNS records that your host gives you. This is
   usually a CNAME for `www`, and an A record or a redirect for the bare domain.
3. Issue a certificate. Many hosts provide free Let's Encrypt certificates.
4. Choose one address, with or without `www`, and redirect the other to it at the host.
5. Update `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` and `SITE_URL`, then reload.
6. When HTTPS has worked for a few days, set `DJANGO_SECURE_HSTS_SECONDS=31536000`.

## 6. After deployment

- Open the home page, a project page and a page that does not exist.
- Send a contact message. Check that it arrives, and that it is in the admin.
- Submit `https://<domain>/sitemap.xml` in Google Search Console.
- Check the link preview by sharing the address in a private message.

## Notes

- **Spam limit:** each address can send five messages an hour. Counts are kept in memory
  per server process, so the real limit is higher with several processes.
- **Admin address:** set `DJANGO_ADMIN_URL` to something other than `admin/`, and use a
  strong password. Login attempts are not limited.
