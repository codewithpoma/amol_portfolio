# Amol Pomaji: developer portfolio

A Django website that presents my work and takes enquiries through a contact form.
It uses Django templates, plain CSS and a small amount of JavaScript, with no build step.

## Run it locally

You need Python 3.10 or later.

```bash
git clone https://github.com/codewithpoma/amol_portfolio.git
cd amol_portfolio
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000. With `DJANGO_DEBUG=True`, contact form emails are printed
in the terminal instead of being sent.

To read messages in the admin, run `python manage.py createsuperuser` and open `/admin/`.

## Run the tests

```bash
python manage.py test
```

## Where things are

| Path | Contents |
| --- | --- |
| `portfolio/content.py` | All text about skills, jobs, projects and services, plus contact details |
| `portfolio/forms.py`, `services.py` | Contact form validation, spam protection and email |
| `templates/base.html` | Page shell and metadata |
| `templates/portfolio/sections/` | One template per home page section |
| `templates/portfolio/partials/` | Reusable parts: header, footer, tags, form field |
| `static/css/style.css` | All styles; colors for both themes are at the top |
| `amol_portfolio/settings.py` | Settings, read from environment variables |

### Add a project

Add a `Project` to `PROJECTS` in `portfolio/content.py`. With `featured=True` it also gets
its own page at `/projects/<slug>/` and an entry in the sitemap.

## Configuration

Settings come from environment variables or a `.env` file. [.env.example](.env.example)
explains each one. Never commit `.env`.

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Credits

The [Hanken Grotesk](https://github.com/marcologous/hanken-grotesk) typeface is used under
the SIL Open Font License, included in `static/fonts/`.
