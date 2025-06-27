import asyncio
import time
from sqlalchemy.orm import Session
from database.models import Location, Trip, TripStatus
from schemas import LocationUpdate, LocationResponse
from typing import Optional
from datetime import datetime
import threading

class LocationService:
    def __init__(self):
        self.active_tracking = {}  # Store active tracking threads
    
    def update_location(self, db: Session, trip_id: int, location: LocationUpdate, driver_id: int) -> LocationResponse:
        """Update current location for a trip"""
        # Verify trip exists and belongs to driver
        trip = db.query(Trip).filter(
            Trip.id == trip_id,
            Trip.driver_id == driver_id,
            Trip.status == TripStatus.ACTIVE
        ).first()
        
        if not trip:
            raise ValueError("Trip not found or not active")
        
        # Create location record
        db_location = Location(
            trip_id=trip_id,
            latitude=location.latitude,
            longitude=location.longitude,
            address=location.address,
            speed=location.speed,
            heading=location.heading,
            accuracy=location.accuracy
        )
        
        db.add(db_location)
        db.commit()
        db.refresh(db_location)
        
        return LocationResponse.from_orm(db_location)
    
    def start_location_tracking(self, trip_id: int, driver_id: int):
        """Start automatic location tracking for a trip"""
        if trip_id in self.active_tracking:
            return  # Already tracking
        
        # Start tracking in a separate thread
        tracking_thread = threading.Thread(
            target=self._track_location_loop,
            args=(trip_id, driver_id),
            daemon=True
        )
        tracking_thread.start()
        
        self.active_tracking[trip_id] = tracking_thread
        print(f"Started location tracking for trip {trip_id}")
    
    def stop_location_tracking(self, trip_id: int):
        """Stop location tracking for a trip"""
        if trip_id in self.active_tracking:
            del self.active_tracking[trip_id]
            print(f"Stopped location tracking for trip {trip_id}")
    
    def _track_location_loop(self, trip_id: int, driver_id: int):
        """Background loop for location tracking"""
        from database.database import SessionLocal
        from services.whatsapp_service import WhatsAppService
        
        whatsapp_service = WhatsAppService()
        
        while trip_id in self.active_tracking:
            try:
                # Get current location from driver's device
                # This would typically come from the frontend via API
                # For now, we'll simulate location updates
                
                # Wait 5 minutes before next update
                time.sleep(300)  # 5 minutes
                
                # Check if trip is still active
                db = SessionLocal()
                trip = db.query(Trip).filter(
                    Trip.id == trip_id,
                    Trip.status == TripStatus.ACTIVE
                ).first()
                
                if not trip:
                    self.stop_location_tracking(trip_id)
                    break
                
                # In a real implementation, you would get the actual location
                # from the driver's device here
                
            except Exception as e:
                print(f"Error in location tracking loop: {str(e)}")
                time.sleep(60)  # Wait 1 minute before retrying
            finally:
                if 'db' in locals():
                    db.close()
    
    def get_trip_locations(self, db: Session, trip_id: int) -> list:
        """Get all locations for a trip"""
        locations = db.query(Location).filter(Location.trip_id == trip_id).order_by(Location.timestamp).all()
        return [LocationResponse.from_orm(loc) for loc in locations]
    
    def get_latest_location(self, db: Session, trip_id: int) -> Optional[LocationResponse]:
        """Get the latest location for a trip"""
        location = db.query(Location).filter(Location.trip_id == trip_id).order_by(Location.timestamp.desc()).first()
        return LocationResponse.from_orm(location) if location else None 