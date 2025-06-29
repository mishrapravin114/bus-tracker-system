from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from database.models import TripStatus, SubscriptionStatus, ComplaintStatus, ComplaintPriority, StaffRole

# Driver schemas
class DriverBase(BaseModel):
    name: str
    phone: str
    license_number: str
    bus_number: str

class DriverCreate(DriverBase):
    password: str

class DriverResponse(DriverBase):
    id: int
    is_active: bool
    experience_years: int
    rating: float
    total_trips: int
    total_distance: float
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Staff schemas
class StaffBase(BaseModel):
    name: str
    phone: str
    email: EmailStr
    role: StaffRole
    department: Optional[str] = None

class StaffCreate(StaffBase):
    password: str

class StaffResponse(StaffBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Parent schemas
class ParentBase(BaseModel):
    name: str
    phone: str
    email: Optional[EmailStr] = None
    child_name: str
    address: Optional[str] = None

class ParentCreate(ParentBase):
    pass

class ParentResponse(ParentBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Bus Route schemas
class BusRouteBase(BaseModel):
    route_name: str
    route_number: str
    start_location: str
    end_location: str
    estimated_duration: Optional[int] = None
    distance: Optional[float] = None
    stops: Optional[str] = None

class BusRouteCreate(BusRouteBase):
    pass

class BusRouteResponse(BusRouteBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Trip schemas
class TripBase(BaseModel):
    route_name: str
    start_location: Optional[str] = None
    end_location: Optional[str] = None

class TripCreate(TripBase):
    pass

class TripResponse(TripBase):
    id: int
    driver_id: int
    route_id: int
    status: TripStatus
    started_at: datetime
    ended_at: Optional[datetime] = None
    distance_covered: float
    fuel_consumed: float
    passenger_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Location schemas
class LocationBase(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = None
    speed: Optional[float] = None
    heading: Optional[float] = None
    accuracy: Optional[float] = None

class LocationUpdate(LocationBase):
    pass

class LocationResponse(LocationBase):
    id: int
    trip_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

# Subscription schemas
class SubscriptionBase(BaseModel):
    driver_id: int
    amount_paid: float = 300.0
    payment_method: Optional[str] = None

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionResponse(SubscriptionBase):
    id: int
    parent_id: int
    status: SubscriptionStatus
    start_date: datetime
    end_date: Optional[datetime] = None
    payment_status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Complaint schemas
class ComplaintBase(BaseModel):
    title: str
    description: str
    category: Optional[str] = None
    priority: ComplaintPriority = ComplaintPriority.MEDIUM
    driver_id: Optional[int] = None

class ComplaintCreate(ComplaintBase):
    parent_id: int

class ComplaintUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[ComplaintPriority] = None
    status: Optional[ComplaintStatus] = None
    assigned_staff_id: Optional[int] = None
    resolution_notes: Optional[str] = None

class ComplaintResponse(ComplaintBase):
    id: int
    parent_id: int
    assigned_staff_id: Optional[int] = None
    status: ComplaintStatus
    resolution_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Analytics schemas
class DashboardStats(BaseModel):
    total_drivers: int
    active_drivers: int
    total_parents: int
    active_subscriptions: int
    total_trips_today: int
    active_trips: int
    total_complaints: int
    open_complaints: int
    monthly_revenue: float
    avg_driver_rating: float

class TripAnalytics(BaseModel):
    total_trips: int
    completed_trips: int
    cancelled_trips: int
    total_distance: float
    avg_trip_duration: float
    fuel_efficiency: float

class DriverAnalytics(BaseModel):
    driver_id: int
    driver_name: str
    total_trips: int
    total_distance: float
    avg_rating: float
    completion_rate: float
    complaints_count: int

class ComplaintAnalytics(BaseModel):
    total_complaints: int
    open_complaints: int
    resolved_complaints: int
    complaints_by_category: Dict[str, int]
    complaints_by_priority: Dict[str, int]
    avg_resolution_time: float

class RevenueAnalytics(BaseModel):
    monthly_revenue: float
    total_subscriptions: int
    active_subscriptions: int
    revenue_by_month: List[Dict[str, Any]]
    subscription_growth: float

# Notification schemas
class NotificationLogResponse(BaseModel):
    id: int
    parent_id: int
    trip_id: int
    message: str
    message_type: str
    sent_at: datetime
    status: str
    whatsapp_message_id: Optional[str] = None

    class Config:
        from_attributes = True

# Authentication schemas
class LoginRequest(BaseModel):
    phone: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    user_type: str  # driver, staff, parent

class TokenData(BaseModel):
    phone: Optional[str] = None

# WhatsApp message schemas
class WhatsAppMessage(BaseModel):
    to: str
    message: str
    message_type: str = "location_update"

# API Response schemas
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None

class ErrorResponse(BaseModel):
    detail: str 