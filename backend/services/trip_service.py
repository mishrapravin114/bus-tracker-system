from sqlalchemy.orm import Session
from database.models import Trip, TripStatus
from schemas import TripCreate, TripResponse
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException

class TripService:
    def start_trip(self, db: Session, trip: TripCreate, driver_id: int) -> TripResponse:
        """Start a new trip"""
        # Check if driver already has an active trip
        active_trip = db.query(Trip).filter(
            Trip.driver_id == driver_id,
            Trip.status == TripStatus.ACTIVE
        ).first()
        
        if active_trip:
            raise HTTPException(
                status_code=400,
                detail="Driver already has an active trip"
            )
        
        # Create new trip
        db_trip = Trip(
            driver_id=driver_id,
            route_name=trip.route_name,
            start_location=trip.start_location,
            end_location=trip.end_location,
            status=TripStatus.ACTIVE
        )
        
        db.add(db_trip)
        db.commit()
        db.refresh(db_trip)
        
        return TripResponse.from_orm(db_trip)
    
    def end_trip(self, db: Session, trip_id: int, driver_id: int) -> Trip:
        """End a trip"""
        trip = db.query(Trip).filter(
            Trip.id == trip_id,
            Trip.driver_id == driver_id
        ).first()
        
        if not trip:
            raise HTTPException(
                status_code=404,
                detail="Trip not found"
            )
        
        if trip.status != TripStatus.ACTIVE:
            raise HTTPException(
                status_code=400,
                detail="Trip is not active"
            )
        
        trip.status = TripStatus.COMPLETED
        trip.ended_at = datetime.utcnow()
        
        db.commit()
        db.refresh(trip)
        
        return trip
    
    def get_trip_by_id(self, db: Session, trip_id: int) -> Optional[Trip]:
        """Get trip by ID"""
        return db.query(Trip).filter(Trip.id == trip_id).first()
    
    def get_driver_trips(self, db: Session, driver_id: int) -> List[Trip]:
        """Get all trips for a driver"""
        return db.query(Trip).filter(Trip.driver_id == driver_id).order_by(Trip.created_at.desc()).all()
    
    def get_active_trip(self, db: Session, driver_id: int) -> Optional[Trip]:
        """Get active trip for a driver"""
        return db.query(Trip).filter(
            Trip.driver_id == driver_id,
            Trip.status == TripStatus.ACTIVE
        ).first()
    
    def get_all_trips(self, db: Session) -> List[Trip]:
        """Get all trips (admin function)"""
        return db.query(Trip).order_by(Trip.created_at.desc()).all()
    
    def cancel_trip(self, db: Session, trip_id: int, driver_id: int) -> Trip:
        """Cancel a trip"""
        trip = db.query(Trip).filter(
            Trip.id == trip_id,
            Trip.driver_id == driver_id
        ).first()
        
        if not trip:
            raise HTTPException(
                status_code=404,
                detail="Trip not found"
            )
        
        if trip.status != TripStatus.ACTIVE:
            raise HTTPException(
                status_code=400,
                detail="Trip is not active"
            )
        
        trip.status = TripStatus.CANCELLED
        trip.ended_at = datetime.utcnow()
        
        db.commit()
        db.refresh(trip)
        
        return trip
    
    def get_trips_by_date_range(self, db: Session, start_date: datetime, end_date: datetime) -> List[Trip]:
        """Get trips within a date range"""
        return db.query(Trip).filter(
            Trip.created_at >= start_date,
            Trip.created_at <= end_date
        ).order_by(Trip.created_at.desc()).all() 