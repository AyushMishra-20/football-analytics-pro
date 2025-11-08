# 🚀 Deployment Guide

This guide covers multiple deployment options for Football Analytics Pro.

## 📋 Prerequisites

- Python 3.12+
- API keys (optional but recommended):
  - Football-Data.org API key
  - RapidAPI key (optional)

## 🐳 Docker Deployment (Recommended)

### 1. Build Docker Image

```bash
docker build -t football-analytics-pro:latest .
```

### 2. Run Container

```bash
docker run -d \
    --name football-analytics \
    -p 8501:8501 \
    -e FOOTBALL_DATA_API_KEY="your_key_here" \
    -e RAPID_API_KEY="your_key_here" \
    --restart unless-stopped \
    football-analytics-pro:latest
```

### 3. Using Deployment Script

```bash
chmod +x deploy.sh
export FOOTBALL_DATA_API_KEY="your_key_here"
./deploy.sh
```

### 4. Access Application

Open your browser at: `http://localhost:8501`

### 5. Docker Commands

```bash
# View logs
docker logs -f football-analytics

# Stop container
docker stop football-analytics

# Start container
docker start football-analytics

# Remove container
docker rm football-analytics

# Remove image
docker rmi football-analytics-pro:latest
```

## ☁️ Streamlit Cloud Deployment

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/football-analytics.git
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository
5. Set main file path: `dashboard/enhanced_app.py`
6. Add secrets in Streamlit Cloud:
   - `FOOTBALL_DATA_API_KEY`: Your API key
   - `RAPID_API_KEY`: Your RapidAPI key (optional)
7. Click "Deploy"

## 🌐 Heroku Deployment

### 1. Create Procfile

```bash
echo "web: streamlit run dashboard/enhanced_app.py --server.port=\$PORT --server.address=0.0.0.0" > Procfile
```

### 2. Create setup.sh

```bash
mkdir -p .streamlit
echo "[server]
port = \$PORT
address = 0.0.0.0
" > .streamlit/config.toml
```

### 3. Deploy

```bash
heroku create your-app-name
heroku config:set FOOTBALL_DATA_API_KEY="your_key_here"
heroku config:set RAPID_API_KEY="your_key_here"
git push heroku main
```

## 🐳 Docker Compose Deployment

### 1. Create docker-compose.yml

```yaml
version: '3.8'

services:
  football-analytics:
    build: .
    ports:
      - "8501:8501"
    environment:
      - FOOTBALL_DATA_API_KEY=${FOOTBALL_DATA_API_KEY}
      - RAPID_API_KEY=${RAPID_API_KEY}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 2. Deploy

```bash
docker-compose up -d
```

## 🔒 Environment Variables

Set these environment variables for production:

```bash
FOOTBALL_DATA_API_KEY=your_football_data_api_key
RAPID_API_KEY=your_rapidapi_key
```

### Setting in Different Platforms

**Docker:**
```bash
docker run -e FOOTBALL_DATA_API_KEY="key" ...
```

**Streamlit Cloud:**
Add in Settings → Secrets

**Heroku:**
```bash
heroku config:set FOOTBALL_DATA_API_KEY="key"
```

**Linux Server:**
```bash
export FOOTBALL_DATA_API_KEY="key"
# Or add to ~/.bashrc or /etc/environment
```

## 🌍 Production Server (Linux)

### 1. Install Dependencies

```bash
sudo apt update
sudo apt install python3.12 python3-pip nginx
```

### 2. Setup Application

```bash
cd /opt
git clone https://github.com/yourusername/football-analytics.git
cd football-analytics
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Create Systemd Service

Create `/etc/systemd/system/football-analytics.service`:

```ini
[Unit]
Description=Football Analytics Pro
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/football-analytics
Environment="PATH=/opt/football-analytics/venv/bin"
Environment="FOOTBALL_DATA_API_KEY=your_key"
Environment="RAPID_API_KEY=your_key"
ExecStart=/opt/football-analytics/venv/bin/streamlit run dashboard/enhanced_app.py --server.port=8501 --server.address=0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

### 4. Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable football-analytics
sudo systemctl start football-analytics
```

### 5. Setup Nginx Reverse Proxy

Create `/etc/nginx/sites-available/football-analytics`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable and restart:

```bash
sudo ln -s /etc/nginx/sites-available/football-analytics /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 🔐 Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **Environment Variables**: Use environment variables for sensitive data
3. **HTTPS**: Use HTTPS in production (Let's Encrypt with Certbot)
4. **Firewall**: Configure firewall rules to restrict access
5. **Rate Limiting**: Implement rate limiting for API calls

## 📊 Monitoring

### Health Check

```bash
curl http://localhost:8501/_stcore/health
```

### Logs

**Docker:**
```bash
docker logs -f football-analytics
```

**Systemd:**
```bash
sudo journalctl -u football-analytics -f
```

## 🚨 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8501
lsof -i :8501
# Kill process
kill -9 <PID>
```

### API Key Issues

- Verify API key is set correctly
- Check API key permissions
- Verify API rate limits

### Container Won't Start

```bash
# Check logs
docker logs football-analytics

# Check container status
docker ps -a
```

## 📝 Notes

- Default port: 8501
- Health check endpoint: `/_stcore/health`
- Main application file: `dashboard/enhanced_app.py`
- Environment file: `.env` (not committed to git)

## 🔗 Useful Links

- [Streamlit Documentation](https://docs.streamlit.io)
- [Docker Documentation](https://docs.docker.com)
- [Streamlit Cloud](https://share.streamlit.io)
- [Football-Data.org API](https://www.football-data.org/documentation/quickstart)
