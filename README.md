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
