from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from database.models import TripStatus, SubscriptionStatus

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
    status: TripStatus
    started_at: datetime
    ended_at: Optional[datetime] = None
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
class Token(BaseModel):
    access_token: str
    token_type: str
    driver_id: int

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