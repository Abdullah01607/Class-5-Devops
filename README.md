# Flask App on AWS EC2 with Nginx

> **LinkedIn posts about this project:**
> - **Part 2 (latest): Moving the app to Docker containers on EC2:** [**View on LinkedIn**](https://lnkd.in/p/e7hxwyiX)
> - **Part 1: Deploying Flask on EC2 with Gunicorn, Nginx and systemd:** [**View on LinkedIn**](https://lnkd.in/p/dMnea379)

A simple Flask app deployed on an AWS EC2 (Ubuntu) server using **Gunicorn** and **Nginx**.

```
Browser  ->  Nginx (port 80)  ->  Gunicorn (127.0.0.1:8000)  ->  Flask app
```

> **Containerized version:** the [`flask-portfolio/`](flask-portfolio/) folder holds a full portfolio site that runs on EC2 with **Docker Compose** (Gunicorn container + Nginx container). See its [README](flask-portfolio/README.md#docker-deployment-alternative-to-systemd--host-nginx) for the Docker deployment steps.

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

## Deploy on EC2

**1. Launch an instance** - Ubuntu, t2.micro / t3.micro. Allow SSH (22) and HTTP (80) in the security group.

**2. Connect**
```bash
ssh -i "your-key.pem" ubuntu@<EC2_PUBLIC_IP>
```

**3. Install software**
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv nginx git
```

**4. Get the code**
```bash
cd /home/ubuntu
git clone https://github.com/Abdullah01607/Class-5-Devops.git flask-app
cd flask-app
```

**5. Create venv and install packages**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
deactivate
```

**6. Start Gunicorn as a service**
```bash
sudo cp deploy/flaskapp.service /etc/systemd/system/flaskapp.service
sudo systemctl daemon-reload
sudo systemctl enable --now flaskapp
sudo systemctl status flaskapp      # press q to exit
```

**7. Set up Nginx**
```bash
sudo cp deploy/flaskapp.nginx /etc/nginx/sites-available/flaskapp
sudo ln -s /etc/nginx/sites-available/flaskapp /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
```

**8. Open** `http://<EC2_PUBLIC_IP>` in your browser.

## Troubleshooting

| Problem | Fix |
|---|---|
| **502 Bad Gateway** | Gunicorn is not reachable. Check `sudo systemctl status flaskapp` and `sudo journalctl -u flaskapp -n 50`. |
| Page does not load | Make sure port 80 is open in the security group and you use `http://`. |
| Changed the code | `sudo systemctl restart flaskapp` |
| Changed Nginx config | `sudo nginx -t && sudo systemctl reload nginx` |

> We first used a Unix socket in the home folder and got a 502 because Nginx had no permission to read it. Switching Gunicorn to `127.0.0.1:8000` fixed it.

## Next steps

- Add a domain and free HTTPS with Certbot:
  ```bash
  sudo apt install -y certbot python3-certbot-nginx
  sudo certbot --nginx -d yourdomain.com
  ```
- Attach an Elastic IP so the server address stays the same.
- Pull updates with `git pull` then `sudo systemctl restart flaskapp`.

## Report

A full step-by-step report with screenshots is in [`docs/Flask_EC2_Deployment_Report.docx`](docs/Flask_EC2_Deployment_Report.docx).
