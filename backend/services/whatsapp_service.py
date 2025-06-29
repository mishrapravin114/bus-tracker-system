import os
from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Trip, Parent, Subscription, NotificationLog
from services.parent_service import ParentService
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Twilio configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Initialize Twilio client only if credentials are available
twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    try:
        from twilio.rest import Client
        twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        print("Twilio client initialized successfully")
    except ImportError:
        print("Twilio package not installed. WhatsApp notifications will be disabled.")
else:
    print("Twilio credentials not found. WhatsApp notifications will be disabled.")

class WhatsAppService:
    def __init__(self):
        self.parent_service = ParentService()
        self.geolocator = Nominatim(user_agent="bus_tracker")
        self.client = twilio_client
        self.phone_number = TWILIO_PHONE_NUMBER
    
    async def send_location_update(self, trip_id: int, location_data: dict, db: Session = None):
        """Send location update to all subscribed parents"""
        if not self.client or not self.phone_number:
            print("WhatsApp disabled. Skipping WhatsApp notification.")
            return
        
        # Get trip details
        trip = db.query(Trip).filter(Trip.id == trip_id).first()
        if not trip:
            return
        
        # Get all active subscriptions for this driver
        active_subscriptions = self.parent_service.get_active_subscriptions(db, trip.driver_id)
        
        # Get location details
        location_address = await self._get_address_from_coordinates(
            location_data['latitude'], 
            location_data['longitude']
        )
        
        # Calculate ETA to school (simplified)
        eta_minutes = await self._calculate_eta(location_data['latitude'], location_data['longitude'])
        
        # Send message to each subscribed parent
        for subscription in active_subscriptions:
            parent = subscription.parent
            message = self._format_location_message(
                parent.child_name,
                location_address,
                eta_minutes,
                trip.driver.bus_number
            )
            
            await self._send_whatsapp_message(parent.phone, message, db, trip_id, parent.id)
    
    async def send_trip_started_message(self, trip: Trip, db: Session):
        """Send trip started notification to parents"""
        if not self.client or not self.phone_number:
            print("WhatsApp disabled. Skipping trip started notification.")
            return
        
        active_subscriptions = self.parent_service.get_active_subscriptions(db, trip.driver_id)
        
        for subscription in active_subscriptions:
            parent = subscription.parent
            message = f"🚌 {parent.child_name}'s bus (Bus {trip.driver.bus_number}) has started the trip to school. You'll receive location updates every 5 minutes."
            
            await self._send_whatsapp_message(parent.phone, message, db, trip.id, parent.id, "trip_started")
    
    async def send_trip_completed_message(self, trip: Trip, db: Session):
        """Send trip completed notification to parents"""
        if not self.client or not self.phone_number:
            print("WhatsApp disabled. Skipping trip completed notification.")
            return
        
        active_subscriptions = self.parent_service.get_active_subscriptions(db, trip.driver_id)
        
        for subscription in active_subscriptions:
            parent = subscription.parent
            message = f"✅ {parent.child_name} has reached school safely at {trip.ended_at.strftime('%I:%M %p')}. Bus {trip.driver.bus_number} trip completed."
            
            await self._send_whatsapp_message(parent.phone, message, db, trip.id, parent.id, "trip_completed")
    
    async def _send_whatsapp_message(self, phone: str, message: str, db: Session, trip_id: int, parent_id: int, message_type: str = "location_update"):
        """Send WhatsApp message using Twilio"""
        if not self.client or not self.phone_number:
            print(f"WhatsApp disabled - would send to {phone}: {message}")
            return True  # Return True for demo purposes
        
        try:
            # Format phone number for WhatsApp
            formatted_phone = f"whatsapp:+{phone.replace('+', '')}"
            
            # Send message via Twilio
            twilio_message = self.client.messages.create(
                from_=f"whatsapp:{self.phone_number}",
                body=message,
                to=formatted_phone
            )
            
            # Log the notification
            notification_log = NotificationLog(
                parent_id=parent_id,
                trip_id=trip_id,
                message=message,
                message_type=message_type,
                status="sent",
                whatsapp_message_id=twilio_message.sid
            )
            
            db.add(notification_log)
            db.commit()
            
            print(f"WhatsApp message sent to {phone}: {message[:50]}...")
            
            return True
        except Exception as e:
            print(f"Error sending WhatsApp message to {phone}: {str(e)}")
            
            # Log failed notification
            notification_log = NotificationLog(
                parent_id=parent_id,
                trip_id=trip_id,
                message=message,
                message_type=message_type,
                status="failed"
            )
            
            db.add(notification_log)
            db.commit()
            
            return False
    
    async def _get_address_from_coordinates(self, latitude: float, longitude: float) -> str:
        """Get address from coordinates using geopy"""
        try:
            location = self.geolocator.reverse(f"{latitude}, {longitude}")
            if location:
                # Extract street name or area name
                address_parts = location.address.split(',')
                return address_parts[0] if len(address_parts) > 0 else "Unknown location"
            return "Unknown location"
        except Exception as e:
            print(f"Error getting address: {str(e)}")
            return "Unknown location"
    
    async def _calculate_eta(self, latitude: float, longitude: float) -> int:
        """Calculate ETA to school (simplified)"""
        # This is a simplified calculation
        # In a real implementation, you would use Google Maps API or similar
        # For now, return a random ETA between 5-15 minutes
        import random
        return random.randint(5, 15)
    
    def _format_location_message(self, child_name: str, location: str, eta_minutes: int, bus_number: str) -> str:
        """Format location update message"""
        return f"🚌 {child_name}'s bus (Bus {bus_number}) is currently at {location}. ETA to school: {eta_minutes} minutes."
    
    async def send_bulk_notification(self, parent_ids: List[int], message: str, db: Session):
        """Send bulk notification to multiple parents"""
        parents = db.query(Parent).filter(Parent.id.in_(parent_ids)).all()
        
        for parent in parents:
            await self._send_whatsapp_message(
                parent.phone, 
                message, 
                db, 
                None, 
                parent.id, 
                "bulk_notification"
            )
    
    def get_notification_history(self, db: Session, parent_id: Optional[int] = None, trip_id: Optional[int] = None) -> List[NotificationLog]:
        """Get notification history"""
        query = db.query(NotificationLog)
        
        if parent_id:
            query = query.filter(NotificationLog.parent_id == parent_id)
        
        if trip_id:
            query = query.filter(NotificationLog.trip_id == trip_id)
        
        return query.order_by(NotificationLog.sent_at.desc()).all() 