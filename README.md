# Flask App on AWS EC2 with Nginx

A simple Flask app deployed on an AWS EC2 (Ubuntu) server using **Gunicorn** and **Nginx**.

```
Browser  ->  Nginx (port 80)  ->  Gunicorn (127.0.0.1:8000)  ->  Flask app
```

## Pages

| Route | What it does |
|---|---|
| `/` | Home page |
| `/api/health` | Returns `{"status": "ok"}` |
| `/api/hello/<name>` | Says hello to `<name>` |

## Project files

| File | Purpose |
|---|---|
| `app.py` | Flask app and routes |
| `wsgi.py` | Entry point for Gunicorn |
| `requirements.txt` | Python packages |
| `templates/index.html` | Home page |
| `deploy/flaskapp.service` | systemd service for Gunicorn |
| `deploy/flaskapp.nginx` | Nginx config |

## Run locally

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / Mac
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000
