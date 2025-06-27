# 🚌 Bus Tracker - Deployment Guide

This guide will help you deploy the Bus Tracker application to production.

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL 12+
- Twilio Account (for WhatsApp integration)
- Domain name (optional)
- SSL certificate (recommended)

## 🏗️ Local Development Setup

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd bus-tracker
   ```

2. **Run the setup script**
   ```bash
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

3. **Configure environment variables**
   ```bash
   cd backend
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Start the application**
   ```bash
   # Terminal 1 - Backend
   ./start_backend.sh
   
   # Terminal 2 - Frontend
   ./start_frontend.sh
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 🌐 Production Deployment

### Option 1: Docker Deployment (Recommended)

1. **Create Dockerfile for backend**
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY backend/requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY backend/ .
   EXPOSE 8000
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Create Dockerfile for frontend**
   ```dockerfile
   FROM node:16-alpine
   
   WORKDIR /app
   COPY frontend/package*.json ./
   RUN npm install
   
   COPY frontend/ .
   RUN npm run build
   
   FROM nginx:alpine
   COPY --from=0 /app/build /usr/share/nginx/html
   EXPOSE 80
   ```

3. **Create docker-compose.yml**
   ```yaml
   version: '3.8'
   
   services:
     postgres:
       image: postgres:13
       environment:
         POSTGRES_DB: bus_tracker
         POSTGRES_USER: bus_user
         POSTGRES_PASSWORD: your_password
       volumes:
         - postgres_data:/var/lib/postgresql/data
       ports:
         - "5432:5432"
   
     backend:
       build: ./backend
       environment:
         DATABASE_URL: postgresql://bus_user:your_password@postgres:5432/bus_tracker
         SECRET_KEY: your-secret-key
         TWILIO_ACCOUNT_SID: your_twilio_sid
         TWILIO_AUTH_TOKEN: your_twilio_token
         TWILIO_PHONE_NUMBER: your_twilio_number
       depends_on:
         - postgres
       ports:
         - "8000:8000"
   
     frontend:
       build: ./frontend
       ports:
         - "80:80"
       depends_on:
         - backend
   
   volumes:
     postgres_data:
   ```

4. **Deploy with Docker Compose**
   ```bash
   docker-compose up -d
   ```

### Option 2: Cloud Platform Deployment

#### Heroku Deployment

1. **Create Heroku app**
   ```bash
   heroku create your-bus-tracker-app
   ```

2. **Add PostgreSQL addon**
   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   ```

3. **Set environment variables**
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set TWILIO_ACCOUNT_SID=your_twilio_sid
   heroku config:set TWILIO_AUTH_TOKEN=your_twilio_token
   heroku config:set TWILIO_PHONE_NUMBER=your_twilio_number
   ```

4. **Deploy backend**
   ```bash
   cd backend
   git init
   git add .
   git commit -m "Initial commit"
   heroku git:remote -a your-bus-tracker-app
   git push heroku main
   ```

5. **Deploy frontend to Vercel/Netlify**
   - Connect your GitHub repository
   - Set build command: `npm run build`
   - Set output directory: `build`
   - Set environment variable: `REACT_APP_API_URL=https://your-backend-url.herokuapp.com`

#### AWS Deployment

1. **EC2 Setup**
   ```bash
   # Install dependencies
   sudo apt update
   sudo apt install python3 python3-pip nodejs npm postgresql postgresql-contrib nginx
   
   # Setup PostgreSQL
   sudo -u postgres createdb bus_tracker
   sudo -u postgres psql -d bus_tracker -f database/schema.sql
   ```

2. **Setup Nginx**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
   
       location / {
           root /var/www/bus-tracker/frontend/build;
           try_files $uri $uri/ /index.html;
       }
   
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **Setup systemd service**
   ```ini
   [Unit]
   Description=Bus Tracker Backend
   After=network.target
   
   [Service]
   User=ubuntu
   WorkingDirectory=/home/ubuntu/bus-tracker/backend
   Environment=PATH=/home/ubuntu/bus-tracker/backend/venv/bin
   ExecStart=/home/ubuntu/bus-tracker/backend/venv/bin/python main.py
   Restart=always
   
   [Install]
   WantedBy=multi-user.target
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/bus_tracker

# Security
SECRET_KEY=your-super-secret-key-here-change-this-in-production

# Twilio WhatsApp Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# CORS Configuration
ALLOWED_ORIGINS=https://your-frontend-domain.com

# Redis Configuration (for background tasks)
REDIS_URL=redis://localhost:6379

# Logging
LOG_LEVEL=INFO
```

### Twilio Setup

1. **Create Twilio account**
   - Sign up at https://www.twilio.com
   - Get your Account SID and Auth Token

2. **Setup WhatsApp Business API**
   - Go to Twilio Console > Messaging > Try it out > Send a WhatsApp message
   - Follow the setup instructions
   - Get your WhatsApp phone number

3. **Configure webhook (optional)**
   - Set webhook URL for message status updates
   - URL: `https://your-domain.com/api/webhooks/twilio`

## 🔒 Security Considerations

### SSL/TLS
- Use HTTPS in production
- Obtain SSL certificate (Let's Encrypt is free)
- Configure automatic redirects from HTTP to HTTPS

### Database Security
- Use strong passwords
- Restrict database access to application servers only
- Enable SSL connections
- Regular backups

### API Security
- Use strong SECRET_KEY
- Implement rate limiting
- Enable CORS only for trusted domains
- Use environment variables for sensitive data

### Authentication
- JWT tokens expire automatically
- Implement refresh token mechanism
- Use secure password hashing (already implemented)

## 📊 Monitoring & Logging

### Application Monitoring
- Use tools like Sentry for error tracking
- Implement health check endpoints
- Monitor API response times

### Database Monitoring
- Monitor query performance
- Set up slow query logging
- Regular database maintenance

### WhatsApp Delivery Monitoring
- Track message delivery status
- Implement retry mechanism for failed messages
- Monitor Twilio API usage

## 🚀 Performance Optimization

### Backend Optimization
- Use connection pooling for database
- Implement caching (Redis)
- Optimize database queries
- Use background tasks for heavy operations

### Frontend Optimization
- Enable gzip compression
- Use CDN for static assets
- Implement lazy loading
- Optimize bundle size

### Database Optimization
- Create appropriate indexes
- Regular VACUUM and ANALYZE
- Monitor query performance
- Consider read replicas for scaling

## 🔄 Backup & Recovery

### Database Backups
```bash
# Automated backup script
#!/bin/bash
pg_dump bus_tracker > backup_$(date +%Y%m%d_%H%M%S).sql
```

### Application Backups
- Backup configuration files
- Backup uploaded files (if any)
- Version control for code

### Disaster Recovery
- Document recovery procedures
- Test backup restoration
- Keep multiple backup locations

## 📈 Scaling Considerations

### Horizontal Scaling
- Use load balancers
- Implement session management
- Use shared database
- Consider microservices architecture

### Vertical Scaling
- Increase server resources
- Optimize application code
- Use better hardware

### Database Scaling
- Read replicas
- Connection pooling
- Query optimization
- Consider NoSQL for specific use cases

## 🆘 Troubleshooting

### Common Issues

1. **Database Connection Issues**
   - Check DATABASE_URL format
   - Verify PostgreSQL is running
   - Check firewall settings

2. **WhatsApp Notifications Not Working**
   - Verify Twilio credentials
   - Check phone number format
   - Monitor Twilio logs

3. **GPS Tracking Issues**
   - Check browser permissions
   - Verify HTTPS (required for GPS)
   - Test on mobile devices

4. **CORS Issues**
   - Check ALLOWED_ORIGINS configuration
   - Verify frontend URL is included
   - Check browser console for errors

### Logs Location
- Backend logs: Check console output or log files
- Frontend logs: Browser developer tools
- Database logs: PostgreSQL log files
- Nginx logs: `/var/log/nginx/`

## 📞 Support

For technical support:
- Check the troubleshooting section
- Review application logs
- Contact the development team
- Create an issue in the repository

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details. 