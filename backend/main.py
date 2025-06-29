from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from dotenv import load_dotenv
from pydantic import BaseModel

from database.database import get_db, engine
from database.models import Base
from schemas import (
    DriverCreate, DriverResponse, TripCreate, TripResponse, 
    ParentCreate, ParentResponse, LocationUpdate, SubscriptionCreate,
    StaffCreate, StaffResponse, ComplaintCreate, ComplaintUpdate, ComplaintResponse,
    DashboardStats, TripAnalytics, DriverAnalytics, ComplaintAnalytics, RevenueAnalytics
)
from services.driver_service import DriverService
from services.trip_service import TripService
from services.parent_service import ParentService
from services.whatsapp_service import WhatsAppService
from services.location_service import LocationService
from services.staff_service import StaffService
from services.complaint_service import ComplaintService
from utils.auth import get_current_driver, create_access_token, get_current_staff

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
    allow_origins=["http://localhost:3000", "http://localhost:3002", "https://your-frontend-domain.com"],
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
staff_service = StaffService()
complaint_service = ComplaintService()

# Request models
class LoginRequest(BaseModel):
    phone: str
    password: str

@app.get("/")
async def root():
    return {"message": "🚌 Bus Tracker API is running!"}

# Driver endpoints
@app.post("/drivers/", response_model=DriverResponse)
async def create_driver(driver: DriverCreate, db: Session = Depends(get_db)):
    """Create a new driver account"""
    return driver_service.create_driver(db, driver)

@app.post("/drivers/login")
async def driver_login(login_request: LoginRequest, db: Session = Depends(get_db)):
    """Driver login"""
    driver = driver_service.authenticate_driver(db, login_request.phone, login_request.password)
    if not driver:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": driver.phone})
    return {"access_token": access_token, "token_type": "bearer", "driver_id": driver.id, "user_type": "driver"}

@app.get("/drivers/me", response_model=DriverResponse)
async def get_driver_profile(current_driver = Depends(get_current_driver), db: Session = Depends(get_db)):
    """Get current driver profile"""
    return current_driver

# Staff endpoints
@app.post("/staff/", response_model=StaffResponse)
async def create_staff(staff: StaffCreate, db: Session = Depends(get_db)):
    """Create a new staff account"""
    return staff_service.create_staff(db, staff)

@app.post("/staff/login")
async def staff_login(login_request: LoginRequest, db: Session = Depends(get_db)):
    """Staff login"""
    staff = staff_service.authenticate_staff(db, login_request.phone, login_request.password)
    if not staff:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = staff_service.create_access_token(data={"sub": staff.phone, "user_type": "staff"})
    return {"access_token": access_token, "token_type": "bearer", "user_id": staff.id, "user_type": "staff"}

@app.get("/staff/me", response_model=StaffResponse)
async def get_staff_profile(current_staff = Depends(get_current_staff), db: Session = Depends(get_db)):
    """Get current staff profile"""
    return current_staff

@app.get("/staff/", response_model=List[StaffResponse])
async def get_all_staff(db: Session = Depends(get_db)):
    """Get all staff members"""
    return staff_service.get_all_staff(db)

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

# Complaint endpoints
@app.post("/complaints/", response_model=ComplaintResponse)
async def create_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db)):
    """Create a new complaint"""
    return complaint_service.create_complaint(db, complaint)

@app.get("/complaints/", response_model=List[ComplaintResponse])
async def get_all_complaints(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """Get all complaints with pagination"""
    return complaint_service.get_all_complaints(db, skip, limit)

@app.get("/complaints/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint(complaint_id: int, db: Session = Depends(get_db)):
    """Get a specific complaint"""
    complaint = complaint_service.get_complaint_by_id(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint

@app.put("/complaints/{complaint_id}", response_model=ComplaintResponse)
async def update_complaint(
    complaint_id: int,
    complaint_update: ComplaintUpdate,
    db: Session = Depends(get_db)
):
    """Update a complaint"""
    complaint = complaint_service.update_complaint(db, complaint_id, complaint_update)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint

@app.post("/complaints/{complaint_id}/assign")
async def assign_complaint(
    complaint_id: int,
    staff_id: int,
    db: Session = Depends(get_db)
):
    """Assign a complaint to a staff member"""
    complaint = complaint_service.assign_complaint(db, complaint_id, staff_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint or staff not found")
    return complaint

@app.post("/complaints/{complaint_id}/resolve")
async def resolve_complaint(
    complaint_id: int,
    resolution_notes: str,
    db: Session = Depends(get_db)
):
    """Resolve a complaint"""
    complaint = complaint_service.resolve_complaint(db, complaint_id, resolution_notes)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint

# Analytics endpoints (Staff only)
@app.get("/analytics/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    return staff_service.get_dashboard_stats(db)

@app.get("/analytics/trips", response_model=TripAnalytics)
async def get_trip_analytics(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get trip analytics"""
    return staff_service.get_trip_analytics(db, days)

@app.get("/analytics/drivers", response_model=List[DriverAnalytics])
async def get_driver_analytics(db: Session = Depends(get_db)):
    """Get driver analytics"""
    return staff_service.get_driver_analytics(db)

@app.get("/analytics/complaints", response_model=ComplaintAnalytics)
async def get_complaint_analytics(db: Session = Depends(get_db)):
    """Get complaint analytics"""
    return staff_service.get_complaint_analytics(db)

@app.get("/analytics/revenue", response_model=RevenueAnalytics)
async def get_revenue_analytics(db: Session = Depends(get_db)):
    """Get revenue analytics"""
    return staff_service.get_revenue_analytics(db)

@app.get("/analytics/complaints/stats")
async def get_complaint_stats(db: Session = Depends(get_db)):
    """Get complaint statistics"""
    return complaint_service.get_complaint_stats(db)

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