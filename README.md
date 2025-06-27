# 🚌 Bus Location Notifier for Parents

A real-time bus tracking system that sends WhatsApp notifications to parents about their child's bus location.

## 🎯 Features

- **Driver Interface**: Simple web app for bus drivers to start/stop trips
- **Real-time GPS Tracking**: Location updates every 5 minutes
- **WhatsApp Notifications**: Automated messages to parents
- **Admin Dashboard**: Manage drivers, parents, and trips
- **Payment System**: ₹300/month subscription per parent

## 🏗️ Project Structure

```
bus-tracker/
├── frontend/          # React driver interface
├── backend/           # Python FastAPI backend
├── database/          # PostgreSQL schema
├── docs/             # Documentation
└── scripts/          # Setup and deployment scripts
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL
- WhatsApp Business API (Twilio/Gupshup)

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Database Setup
```bash
# Create PostgreSQL database
createdb bus_tracker

# Run migrations
cd backend
python -m alembic upgrade head
```

## 📱 Usage

1. **Driver**: Open the web app and click "Start Trip"
2. **System**: Automatically tracks GPS every 5 minutes
3. **Parents**: Receive WhatsApp messages with location updates
4. **Admin**: Manage subscriptions and view trip history

## 💰 Pricing
- ₹300/month per parent
- 7-day free trial available

## 🔧 Tech Stack
- **Frontend**: React.js
- **Backend**: Python FastAPI
- **Database**: PostgreSQL
- **WhatsApp**: Twilio API
- **GPS**: Browser Geolocation API
- **Hosting**: Render/Vercel ready

## 📞 Support
For technical support or feature requests, please contact the development team. 