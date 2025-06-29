#!/usr/bin/env python3
"""
Script to create a default driver account for testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import SessionLocal
from database.models import Driver
from utils.auth import get_password_hash

def create_default_driver():
    """Create a default driver account"""
    db = SessionLocal()
    
    try:
        # Check if default driver already exists
        existing_driver = db.query(Driver).filter(Driver.phone == "+919876543210").first()
        
        if existing_driver:
            print("Default driver already exists!")
            return
        
        # Create default driver
        hashed_password = get_password_hash("password123")
        default_driver = Driver(
            name="John Doe",
            phone="+919876543210",
            password_hash=hashed_password,
            license_number="DL1234567890",
            bus_number="BUS001",
            is_active=True
        )
        
        db.add(default_driver)
        db.commit()
        db.refresh(default_driver)
        
        print("✅ Default driver created successfully!")
        print(f"Phone: +919876543210")
        print(f"Password: password123")
        print(f"Name: {default_driver.name}")
        print(f"Bus Number: {default_driver.bus_number}")
        
    except Exception as e:
        print(f"❌ Error creating default driver: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_default_driver() 