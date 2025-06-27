from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv

from database.database import get_db, engine
from database.models import Base
from schemas import (
    DriverCreate, DriverResponse, TripCreate, TripResponse, 
    ParentCreate, ParentResponse, LocationUpdate, SubscriptionCreate
)
from services.driver_service import DriverService
from services.trip_service import TripService
from services.parent_service import ParentService
from services.whatsapp_service import WhatsAppService
from services.location_service import LocationService
from utils.auth import get_current_driver, create_access_token

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Bus Tracker API",
    description="Real-time bus tracking system with WhatsApp notifications",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Services
driver_service = DriverService()
trip_service = TripService()
parent_service = ParentService()
whatsapp_service = WhatsAppService()
location_service = LocationService()

@app.get("/")
async def root():
    return {"message": "🚌 Bus Tracker API is running!"}

# Driver endpoints
@app.post("/drivers/", response_model=DriverResponse)
async def create_driver(driver: DriverCreate, db: Session = Depends(get_db)):
    """Create a new driver account"""
    return driver_service.create_driver(db, driver)

@app.post("/drivers/login")
async def driver_login(phone: str, password: str, db: Session = Depends(get_db)):
    """Driver login"""
    driver = driver_service.authenticate_driver(db, phone, password)
    if not driver:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": driver.phone})
    return {"access_token": access_token, "token_type": "bearer", "driver_id": driver.id}

@app.get("/drivers/me", response_model=DriverResponse)
async def get_driver_profile(current_driver = Depends(get_current_driver), db: Session = Depends(get_db)):
    """Get current driver profile"""
    return current_driver

# Trip endpoints
@app.post("/trips/", response_model=TripResponse)
async def start_trip(
    trip: TripCreate, 
    background_tasks: BackgroundTasks,
    current_driver = Depends(get_current_driver),
    db: Session = Depends(get_db)
):
    """Start a new trip"""
    trip_data = trip_service.start_trip(db, trip, current_driver.id)
    
    # Start location tracking in background
    background_tasks.add_task(
        location_service.start_location_tracking,
        trip_data.id,
        current_driver.id
    )
    
    return trip_data

@app.post("/trips/{trip_id}/end")
async def end_trip(
    trip_id: int,
    current_driver = Depends(get_current_driver),
    db: Session = Depends(get_db)
):
    """End a trip"""
    trip = trip_service.end_trip(db, trip_id, current_driver.id)
    
    # Send final notification to parents
    await whatsapp_service.send_trip_completed_message(trip)
    
    return {"message": "Trip ended successfully"}

@app.get("/trips/", response_model=List[TripResponse])
async def get_trips(
    current_driver = Depends(get_current_driver),
    db: Session = Depends(get_db)
):
    """Get all trips for current driver"""
    return trip_service.get_driver_trips(db, current_driver.id)

# Location endpoints
@app.post("/trips/{trip_id}/location")
async def update_location(
    trip_id: int,
    location: LocationUpdate,
    current_driver = Depends(get_current_driver),
    db: Session = Depends(get_db)
):
    """Update current location for a trip"""
    location_data = location_service.update_location(db, trip_id, location, current_driver.id)
    
    # Send WhatsApp notification to parents
    await whatsapp_service.send_location_update(trip_id, location_data)
    
    return location_data

# Parent endpoints
@app.post("/parents/", response_model=ParentResponse)
async def create_parent(parent: ParentCreate, db: Session = Depends(get_db)):
    """Create a new parent account"""
    return parent_service.create_parent(db, parent)

@app.post("/parents/{parent_id}/subscribe")
async def subscribe_parent(
    parent_id: int,
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db)
):
    """Subscribe a parent to bus tracking"""
    return parent_service.subscribe_parent(db, parent_id, subscription)

@app.get("/parents/{parent_id}/trips")
async def get_parent_trips(parent_id: int, db: Session = Depends(get_db)):
    """Get trip history for a parent"""
    return parent_service.get_parent_trips(db, parent_id)

# Admin endpoints
@app.get("/admin/drivers", response_model=List[DriverResponse])
async def get_all_drivers(db: Session = Depends(get_db)):
    """Get all drivers (admin only)"""
    return driver_service.get_all_drivers(db)

@app.get("/admin/trips", response_model=List[TripResponse])
async def get_all_trips(db: Session = Depends(get_db)):
    """Get all trips (admin only)"""
    return trip_service.get_all_trips(db)

@app.get("/admin/parents", response_model=List[ParentResponse])
async def get_all_parents(db: Session = Depends(get_db)):
    """Get all parents (admin only)"""
    return parent_service.get_all_parents(db)

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "bus-tracker-api"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    ) 