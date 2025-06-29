from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import bcrypt
import jwt
from database.models import Staff, Driver, Trip, Parent, Subscription, Complaint, NotificationLog
from schemas import StaffCreate, StaffResponse, DashboardStats, TripAnalytics, DriverAnalytics, ComplaintAnalytics, RevenueAnalytics
from database.models import StaffRole, ComplaintStatus, TripStatus, SubscriptionStatus
import os

class StaffService:
    def __init__(self):
        self.secret_key = os.getenv("SECRET_KEY", "your-secret-key")
        self.algorithm = "HS256"

    def create_staff(self, db: Session, staff: StaffCreate) -> StaffResponse:
        """Create a new staff member"""
        # Check if phone or email already exists
        existing_staff = db.query(Staff).filter(
            (Staff.phone == staff.phone) | (Staff.email == staff.email)
        ).first()
        
        if existing_staff:
            raise ValueError("Phone number or email already registered")
        
        # Hash password
        password_hash = bcrypt.hashpw(staff.password.encode('utf-8'), bcrypt.gensalt())
        
        db_staff = Staff(
            name=staff.name,
            phone=staff.phone,
            email=staff.email,
            password_hash=password_hash.decode('utf-8'),
            role=staff.role,
            department=staff.department
        )
        
        db.add(db_staff)
        db.commit()
        db.refresh(db_staff)
        
        return StaffResponse.from_orm(db_staff)

    def authenticate_staff(self, db: Session, phone: str, password: str) -> Optional[Staff]:
        """Authenticate staff member"""
        staff = db.query(Staff).filter(Staff.phone == phone, Staff.is_active == True).first()
        
        if not staff:
            return None
        
        if bcrypt.checkpw(password.encode('utf-8'), staff.password_hash.encode('utf-8')):
            return staff
        
        return None

    def get_staff_by_id(self, db: Session, staff_id: int) -> Optional[Staff]:
        """Get staff member by ID"""
        return db.query(Staff).filter(Staff.id == staff_id).first()

    def get_all_staff(self, db: Session) -> List[StaffResponse]:
        """Get all staff members"""
        staff_members = db.query(Staff).filter(Staff.is_active == True).all()
        return [StaffResponse.from_orm(staff) for staff in staff_members]

    def update_staff(self, db: Session, staff_id: int, staff_data: dict) -> Optional[StaffResponse]:
        """Update staff member"""
        staff = db.query(Staff).filter(Staff.id == staff_id).first()
        
        if not staff:
            return None
        
        for key, value in staff_data.items():
            if hasattr(staff, key):
                setattr(staff, key, value)
        
        db.commit()
        db.refresh(staff)
        
        return StaffResponse.from_orm(staff)

    def delete_staff(self, db: Session, staff_id: int) -> bool:
        """Soft delete staff member"""
        staff = db.query(Staff).filter(Staff.id == staff_id).first()
        
        if not staff:
            return False
        
        staff.is_active = False
        db.commit()
        
        return True

    def get_dashboard_stats(self, db: Session) -> DashboardStats:
        """Get dashboard statistics"""
        today = datetime.now().date()
        
        # Driver stats
        total_drivers = db.query(Driver).count()
        active_drivers = db.query(Driver).filter(Driver.is_active == True).count()
        
        # Parent stats
        total_parents = db.query(Parent).count()
        active_subscriptions = db.query(Subscription).filter(
            Subscription.status == SubscriptionStatus.ACTIVE
        ).count()
        
        # Trip stats
        total_trips_today = db.query(Trip).filter(
            func.date(Trip.created_at) == today
        ).count()
        
        active_trips = db.query(Trip).filter(Trip.status == TripStatus.ACTIVE).count()
        
        # Complaint stats
        total_complaints = db.query(Complaint).count()
        open_complaints = db.query(Complaint).filter(
            Complaint.status.in_([ComplaintStatus.OPEN, ComplaintStatus.IN_PROGRESS])
        ).count()
        
        # Revenue stats
        monthly_revenue = db.query(func.sum(Subscription.amount_paid)).filter(
            and_(
                Subscription.status == SubscriptionStatus.ACTIVE,
                func.date(Subscription.created_at) >= today.replace(day=1)
            )
        ).scalar() or 0.0
        
        # Average driver rating
        avg_driver_rating = db.query(func.avg(Driver.rating)).scalar() or 0.0
        
        return DashboardStats(
            total_drivers=total_drivers,
            active_drivers=active_drivers,
            total_parents=total_parents,
            active_subscriptions=active_subscriptions,
            total_trips_today=total_trips_today,
            active_trips=active_trips,
            total_complaints=total_complaints,
            open_complaints=open_complaints,
            monthly_revenue=monthly_revenue,
            avg_driver_rating=float(avg_driver_rating)
        )

    def get_trip_analytics(self, db: Session, days: int = 30) -> TripAnalytics:
        """Get trip analytics for the last N days"""
        start_date = datetime.now() - timedelta(days=days)
        
        trips = db.query(Trip).filter(Trip.created_at >= start_date).all()
        
        total_trips = len(trips)
        completed_trips = len([t for t in trips if t.status == TripStatus.COMPLETED])
        cancelled_trips = len([t for t in trips if t.status == TripStatus.CANCELLED])
        
        total_distance = sum(t.distance_covered for t in trips if t.distance_covered)
        total_fuel = sum(t.fuel_consumed for t in trips if t.fuel_consumed)
        
        # Calculate average trip duration
        completed_trips_with_duration = [
            t for t in trips 
            if t.status == TripStatus.COMPLETED and t.ended_at and t.started_at
        ]
        
        if completed_trips_with_duration:
            avg_duration = sum(
                (t.ended_at - t.started_at).total_seconds() / 60 
                for t in completed_trips_with_duration
            ) / len(completed_trips_with_duration)
        else:
            avg_duration = 0
        
        # Calculate fuel efficiency (km/liter)
        fuel_efficiency = total_distance / total_fuel if total_fuel > 0 else 0
        
        return TripAnalytics(
            total_trips=total_trips,
            completed_trips=completed_trips,
            cancelled_trips=cancelled_trips,
            total_distance=total_distance,
            avg_trip_duration=avg_duration,
            fuel_efficiency=fuel_efficiency
        )

    def get_driver_analytics(self, db: Session) -> List[DriverAnalytics]:
        """Get analytics for all drivers"""
        drivers = db.query(Driver).filter(Driver.is_active == True).all()
        analytics = []
        
        for driver in drivers:
            # Get driver's trips
            trips = db.query(Trip).filter(Trip.driver_id == driver.id).all()
            total_trips = len(trips)
            completed_trips = len([t for t in trips if t.status == TripStatus.COMPLETED])
            
            # Calculate completion rate
            completion_rate = (completed_trips / total_trips * 100) if total_trips > 0 else 0
            
            # Calculate total distance
            total_distance = sum(t.distance_covered for t in trips if t.distance_covered)
            
            # Get complaints count
            complaints_count = db.query(Complaint).filter(Complaint.driver_id == driver.id).count()
            
            analytics.append(DriverAnalytics(
                driver_id=driver.id,
                driver_name=driver.name,
                total_trips=total_trips,
                total_distance=total_distance,
                avg_rating=driver.rating,
                completion_rate=completion_rate,
                complaints_count=complaints_count
            ))
        
        return analytics

    def get_complaint_analytics(self, db: Session) -> ComplaintAnalytics:
        """Get complaint analytics"""
        complaints = db.query(Complaint).all()
        
        total_complaints = len(complaints)
        open_complaints = len([c for c in complaints if c.status in [ComplaintStatus.OPEN, ComplaintStatus.IN_PROGRESS]])
        resolved_complaints = len([c for c in complaints if c.status == ComplaintStatus.RESOLVED])
        
        # Complaints by category
        complaints_by_category = {}
        for complaint in complaints:
            category = complaint.category or "other"
            complaints_by_category[category] = complaints_by_category.get(category, 0) + 1
        
        # Complaints by priority
        complaints_by_priority = {}
        for complaint in complaints:
            priority = complaint.priority.value
            complaints_by_priority[priority] = complaints_by_priority.get(priority, 0) + 1
        
        # Calculate average resolution time
        resolved_complaints_with_time = [
            c for c in complaints 
            if c.status == ComplaintStatus.RESOLVED and c.resolved_at and c.created_at
        ]
        
        if resolved_complaints_with_time:
            avg_resolution_time = sum(
                (c.resolved_at - c.created_at).total_seconds() / 3600  # hours
                for c in resolved_complaints_with_time
            ) / len(resolved_complaints_with_time)
        else:
            avg_resolution_time = 0
        
        return ComplaintAnalytics(
            total_complaints=total_complaints,
            open_complaints=open_complaints,
            resolved_complaints=resolved_complaints,
            complaints_by_category=complaints_by_category,
            complaints_by_priority=complaints_by_priority,
            avg_resolution_time=avg_resolution_time
        )

    def get_revenue_analytics(self, db: Session) -> RevenueAnalytics:
        """Get revenue analytics"""
        # Current month revenue
        today = datetime.now().date()
        current_month_start = today.replace(day=1)
        
        monthly_revenue = db.query(func.sum(Subscription.amount_paid)).filter(
            and_(
                Subscription.status == SubscriptionStatus.ACTIVE,
                func.date(Subscription.created_at) >= current_month_start
            )
        ).scalar() or 0.0
        
        # Subscription counts
        total_subscriptions = db.query(Subscription).count()
        active_subscriptions = db.query(Subscription).filter(
            Subscription.status == SubscriptionStatus.ACTIVE
        ).count()
        
        # Revenue by month (last 6 months)
        revenue_by_month = []
        for i in range(6):
            month_start = (current_month_start - timedelta(days=30*i)).replace(day=1)
            month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            month_revenue = db.query(func.sum(Subscription.amount_paid)).filter(
                and_(
                    Subscription.status == SubscriptionStatus.ACTIVE,
                    func.date(Subscription.created_at) >= month_start,
                    func.date(Subscription.created_at) <= month_end
                )
            ).scalar() or 0.0
            
            revenue_by_month.append({
                "month": month_start.strftime("%B %Y"),
                "revenue": float(month_revenue)
            })
        
        # Calculate subscription growth
        last_month_subscriptions = db.query(Subscription).filter(
            and_(
                func.date(Subscription.created_at) >= (current_month_start - timedelta(days=30)),
                func.date(Subscription.created_at) < current_month_start
            )
        ).count()
        
        current_month_subscriptions = db.query(Subscription).filter(
            func.date(Subscription.created_at) >= current_month_start
        ).count()
        
        if last_month_subscriptions > 0:
            subscription_growth = ((current_month_subscriptions - last_month_subscriptions) / last_month_subscriptions) * 100
        else:
            subscription_growth = 0
        
        return RevenueAnalytics(
            monthly_revenue=monthly_revenue,
            total_subscriptions=total_subscriptions,
            active_subscriptions=active_subscriptions,
            revenue_by_month=revenue_by_month,
            subscription_growth=subscription_growth
        )

    def create_access_token(self, data: dict) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(hours=24)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt 