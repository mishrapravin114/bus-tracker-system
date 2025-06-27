from sqlalchemy.orm import Session
from database.models import Parent, Subscription, SubscriptionStatus
from schemas import ParentCreate, ParentResponse, SubscriptionCreate, SubscriptionResponse
from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import HTTPException

class ParentService:
    def create_parent(self, db: Session, parent: ParentCreate) -> ParentResponse:
        """Create a new parent account"""
        # Check if parent already exists
        existing_parent = db.query(Parent).filter(
            (Parent.phone == parent.phone) | 
            (Parent.email == parent.email)
        ).first()
        
        if existing_parent:
            raise HTTPException(
                status_code=400,
                detail="Parent with this phone or email already exists"
            )
        
        # Create new parent
        db_parent = Parent(
            name=parent.name,
            phone=parent.phone,
            email=parent.email,
            child_name=parent.child_name,
            address=parent.address
        )
        
        db.add(db_parent)
        db.commit()
        db.refresh(db_parent)
        
        return ParentResponse.from_orm(db_parent)
    
    def get_parent_by_id(self, db: Session, parent_id: int) -> Optional[Parent]:
        """Get parent by ID"""
        return db.query(Parent).filter(Parent.id == parent_id).first()
    
    def get_parent_by_phone(self, db: Session, phone: str) -> Optional[Parent]:
        """Get parent by phone number"""
        return db.query(Parent).filter(Parent.phone == phone).first()
    
    def get_all_parents(self, db: Session) -> List[Parent]:
        """Get all active parents"""
        return db.query(Parent).filter(Parent.is_active == True).all()
    
    def subscribe_parent(self, db: Session, parent_id: int, subscription: SubscriptionCreate) -> SubscriptionResponse:
        """Subscribe a parent to bus tracking"""
        # Check if parent exists
        parent = self.get_parent_by_id(db, parent_id)
        if not parent:
            raise HTTPException(
                status_code=404,
                detail="Parent not found"
            )
        
        # Check if subscription already exists
        existing_subscription = db.query(Subscription).filter(
            Subscription.parent_id == parent_id,
            Subscription.driver_id == subscription.driver_id,
            Subscription.status == SubscriptionStatus.ACTIVE
        ).first()
        
        if existing_subscription:
            raise HTTPException(
                status_code=400,
                detail="Parent already has an active subscription for this driver"
            )
        
        # Create new subscription
        db_subscription = Subscription(
            parent_id=parent_id,
            driver_id=subscription.driver_id,
            amount_paid=subscription.amount_paid,
            payment_method=subscription.payment_method,
            payment_status="completed",  # Assuming payment is completed
            end_date=datetime.utcnow() + timedelta(days=30)  # 30 days subscription
        )
        
        db.add(db_subscription)
        db.commit()
        db.refresh(db_subscription)
        
        return SubscriptionResponse.from_orm(db_subscription)
    
    def get_parent_subscriptions(self, db: Session, parent_id: int) -> List[Subscription]:
        """Get all subscriptions for a parent"""
        return db.query(Subscription).filter(Subscription.parent_id == parent_id).all()
    
    def get_active_subscriptions(self, db: Session, driver_id: int) -> List[Subscription]:
        """Get all active subscriptions for a driver"""
        return db.query(Subscription).filter(
            Subscription.driver_id == driver_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.end_date > datetime.utcnow()
        ).all()
    
    def get_parent_trips(self, db: Session, parent_id: int) -> List[dict]:
        """Get trip history for a parent"""
        # Get parent's subscriptions
        subscriptions = self.get_parent_subscriptions(db, parent_id)
        driver_ids = [sub.driver_id for sub in subscriptions]
        
        # Get trips for those drivers
        from database.models import Trip
        trips = db.query(Trip).filter(Trip.driver_id.in_(driver_ids)).order_by(Trip.created_at.desc()).all()
        
        # Format response
        trip_data = []
        for trip in trips:
            trip_data.append({
                "trip_id": trip.id,
                "route_name": trip.route_name,
                "status": trip.status,
                "started_at": trip.started_at,
                "ended_at": trip.ended_at,
                "driver_name": trip.driver.name,
                "bus_number": trip.driver.bus_number
            })
        
        return trip_data
    
    def update_parent(self, db: Session, parent_id: int, **kwargs) -> Optional[Parent]:
        """Update parent information"""
        parent = self.get_parent_by_id(db, parent_id)
        if not parent:
            return None
        
        for key, value in kwargs.items():
            if hasattr(parent, key):
                setattr(parent, key, value)
        
        db.commit()
        db.refresh(parent)
        return parent
    
    def deactivate_parent(self, db: Session, parent_id: int) -> bool:
        """Deactivate a parent account"""
        parent = self.get_parent_by_id(db, parent_id)
        if not parent:
            return False
        
        parent.is_active = False
        db.commit()
        return True
    
    def check_subscription_status(self, db: Session, parent_id: int, driver_id: int) -> bool:
        """Check if parent has active subscription for driver"""
        subscription = db.query(Subscription).filter(
            Subscription.parent_id == parent_id,
            Subscription.driver_id == driver_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.end_date > datetime.utcnow()
        ).first()
        
        return subscription is not None 