# Flask Personal Portfolio (EC2 + Gunicorn + Nginx)

A responsive Computer Science student portfolio web application built with **Flask**, **Jinja2**, and **Bootstrap 5**, ready for production deployment on **AWS EC2 (Ubuntu Linux)** using **Gunicorn** and **Nginx**.

## Project Structure

```text
flask-portfolio/
├── app.py                          # Flask application, routes, and form validation
├── wsgi.py                         # WSGI entry point for Gunicorn
├── gunicorn.conf.py                # Gunicorn production server settings
├── requirements.txt                # Python dependencies
├── deploy/
│   ├── nginx-flask-portfolio.conf  # Nginx reverse proxy server block
│   └── flask-portfolio.service     # Systemd service unit for Gunicorn
├── templates/
│   ├── base.html                   # Shared navbar, flash messages, and footer
│   ├── index.html                  # Hero, About Me, Skills, and Featured Projects
│   ├── projects.html               # Full filterable project showcase
│   └── contact.html                # Validated contact form and info card
└── static/
    ├── css/
    │   └── style.css               # Custom styling on top of Bootstrap 5
    ├── js/
    │   └── main.js                 # Client-side validation, character counter, filters
    └── images/
        └── avatar.svg              # Vector profile illustration
```

---

## Local Development Setup

```bash
cd flask-portfolio
python3 -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows PowerShell:
# .\venv\Scripts\Activate.ps1

pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## AWS EC2 Ubuntu Deployment Guide

### 1. Configure the EC2 Security Group
In the **AWS EC2 Console**:
1. Launch an **Ubuntu Server (22.04 LTS or 24.04 LTS)** instance.
2. Go to **Security Groups** -> select the instance's security group -> **Edit inbound rules**.
3. Ensure these inbound rules are configured:
   - **SSH (Port 22)**: Source `My IP` (recommended for security)
   - **HTTP (Port 80)**: Source `0.0.0.0/0` (allows public web traffic)

### 2. Connect via SSH and Install System Packages
Connect to your EC2 instance from your local terminal:

```bash
ssh -i /path/to/your-key.pem ubuntu@<EC2_PUBLIC_IP>
```

Update Ubuntu packages and install Python, venv, Git, and Nginx:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv nginx git
```

### 3. Transfer the Project & Set Up the Virtual Environment
Copy or clone `flask-portfolio` into `/home/ubuntu/flask-portfolio`, then create and activate a virtual environment:

```bash
cd /home/ubuntu/flask-portfolio
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run Flask with Gunicorn
First, verify Gunicorn serves the app cleanly:

```bash
gunicorn -c gunicorn.conf.py wsgi:app
```

> By default, `gunicorn.conf.py` binds to `127.0.0.1:8000` so Nginx can proxy requests to it securely. Press `Ctrl+C` after confirming it starts without errors.

To run Gunicorn persistently in the background using **systemd**:

```bash
# Generate a strong secret key and update SECRET_KEY inside deploy/flask-portfolio.service
python3 -c "import secrets; print(secrets.token_hex(32))"
nano deploy/flask-portfolio.service

# Install, enable, and start the systemd service
sudo cp deploy/flask-portfolio.service /etc/systemd/system/flask-portfolio.service
sudo systemctl daemon-reload
sudo systemctl enable flask-portfolio
sudo systemctl start flask-portfolio
sudo systemctl status flask-portfolio
```

### 5. Configure Nginx as a Reverse Proxy
Copy the sample Nginx configuration to `/etc/nginx/sites-available/`:

```bash
sudo cp deploy/nginx-flask-portfolio.conf /etc/nginx/sites-available/flask-portfolio
```

If your EC2 instance has a custom domain, replace `server_name _;` with `server_name yourdomain.com www.yourdomain.com;`.

Enable the site and disable the default Nginx welcome site:

```bash
sudo ln -s /etc/nginx/sites-available/flask-portfolio /etc/nginx/sites-enabled/flask-portfolio
sudo rm -f /etc/nginx/sites-enabled/default
```

Ensure Nginx (`www-data`) has execute/traverse permissions on `/home/ubuntu` to serve `/static/` directly:

```bash
sudo chmod 755 /home/ubuntu
```

Test the Nginx syntax, then enable and restart Nginx:

```bash
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx
sudo systemctl status nginx
```

### 6. Test the Deployed Website
1. From the EC2 terminal, verify Gunicorn and Nginx locally:
   ```bash
   curl -I http://127.0.0.1:8000/health
   curl -I http://127.0.0.1/
   ```
2. From your local machine, test via HTTP using your EC2 public IP:
   ```bash
   curl -I http://<EC2_PUBLIC_IP>
   ```
3. Open `http://<EC2_PUBLIC_IP>` in any web browser and verify:
   - Home page (`/`) loads with Bootstrap 5 styling
   - Projects page (`/projects`) filters categories cleanly
   - Contact page (`/contact`) validates invalid inputs and displays Flask flash messages on submission

---

## Docker Deployment (Alternative to Systemd + Host Nginx)

> **Read the LinkedIn post about this Docker deployment:** [**View on LinkedIn**](https://lnkd.in/p/e7hxwyiX)

The app can also run as two containers with Docker Compose:

```text
Browser ──► EC2 :80 ──► [nginx container] ──► [web container: Gunicorn + Flask :8000]
```

| File | Purpose |
|---|---|
| `Dockerfile` | Builds the Flask + Gunicorn image (Python 3.12 slim, non-root user, health check) |
| `docker-compose.yml` | Runs the `web` and `nginx` services |
| `deploy/nginx-docker.conf` | Nginx config that proxies to the `web` container |
| `.env.example` | Template for the required `SECRET_KEY` (copy to `.env`) |

### Run Locally

```bash
cp .env.example .env        # then set a real SECRET_KEY
docker compose up -d --build
```

Open `http://localhost`.

### Deploy on EC2 (Ubuntu)

```bash
# 1. Install Docker
sudo apt update
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu   # log out and back in afterwards

# 2. If the systemd/Nginx setup above was used, free port 80
sudo systemctl disable --now nginx flask-portfolio

# 3. Get the code and create .env
git clone <your-repo-url>
cd <your-repo>/flask-portfolio
echo "SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" > .env

# 4. Start
docker compose up -d --build
docker compose ps
curl -I http://localhost/
```

Open `http://<EC2_PUBLIC_IP>`. Both containers restart automatically after a reboot (`restart: unless-stopped`).

### Update After Code Changes

```bash
git pull
docker compose up -d --build
docker image prune -f
```
