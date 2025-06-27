# 🚌 Bus Location Notifier for Parents

A real-time bus tracking system that sends WhatsApp notifications to parents about their child's bus location.

[![React](https://img.shields.io/badge/React-18.2.0-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-blue.svg)](https://www.postgresql.org/)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-API-orange.svg)](https://www.whatsapp.com/business/api)

## 🎯 Features

- **Driver Interface**: Simple web app for bus drivers to start/stop trips
- **Real-time GPS Tracking**: Location updates every 5 minutes
- **WhatsApp Notifications**: Automated messages to parents
- **Admin Dashboard**: Manage drivers, parents, and trips
- **Payment System**: ₹300/month subscription per parent
- **Responsive Design**: Works on mobile and desktop

## 🏗️ Project Structure

```
bus-tracker/
├── frontend/          # React driver interface
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── contexts/      # Authentication context
│   │   └── styles/        # CSS files
│   └── package.json
├── backend/           # Python FastAPI backend
│   ├── services/      # Business logic
│   ├── database/      # Database models
│   ├── utils/         # Utilities
│   └── main.py        # FastAPI app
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
- **Frontend**: React.js, React Router, Axios, Styled Components
- **Backend**: Python FastAPI, SQLAlchemy, Alembic
- **Database**: PostgreSQL
- **WhatsApp**: Twilio API / Gupshup
- **GPS**: Browser Geolocation API
- **Hosting**: Render/Vercel ready

## 🔐 Default Login Credentials

**Phone:** `+919876543210`  
**Password:** `password123`

## 📊 Business Model

- **Revenue**: ₹300/month per parent
- **Cost**: ~₹67.50/month per parent (WhatsApp API)
- **Profit Margin**: 77.5%
- **Target Market**: School bus operators in India

## 🚀 Deployment

### Frontend (Vercel)
```bash
cd frontend
npm run build
# Deploy to Vercel
```

### Backend (Render)
```bash
cd backend
# Deploy to Render with PostgreSQL addon
```

## 📞 Support
For technical support or feature requests, please contact the development team.

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📈 Roadmap
- [ ] Mobile app for parents
- [ ] Route optimization
- [ ] Payment gateway integration
- [ ] Multi-language support
- [ ] Advanced analytics dashboard 