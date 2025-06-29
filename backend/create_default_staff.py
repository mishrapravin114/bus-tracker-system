#!/usr/bin/env python3
"""
Script to create default staff accounts for testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import SessionLocal
from database.models import Staff, StaffRole
from services.staff_service import StaffService
from schemas import StaffCreate
import bcrypt

def create_default_staff():
    """Create default staff accounts"""
    db = SessionLocal()
    staff_service = StaffService()
    
    try:
        # Check if staff already exists
        existing_staff = db.query(Staff).filter(Staff.phone == "+919876543211").first()
        if existing_staff:
            print("Default staff account already exists!")
            return
        
        # Create default staff accounts
        default_staff = [
            {
                "name": "Principal Sharma",
                "phone": "+919876543211",
                "email": "principal@school.com",
                "password": "principal123",
                "role": StaffRole.PRINCIPAL,
                "department": "Administration"
            },
            {
                "name": "Admin Kumar",
                "phone": "+919876543212",
                "email": "admin@school.com",
                "password": "admin123",
                "role": StaffRole.ADMIN,
                "department": "IT"
            },
            {
                "name": "Staff Patel",
                "phone": "+919876543213",
                "email": "staff@school.com",
                "password": "staff123",
                "role": StaffRole.STAFF,
                "department": "Transport"
            }
        ]
        
        for staff_data in default_staff:
            try:
                staff_create = StaffCreate(**staff_data)
                staff = staff_service.create_staff(db, staff_create)
                print(f"✅ Created {staff.role} account: {staff.name} ({staff.phone})")
            except Exception as e:
                print(f"❌ Failed to create {staff_data['name']}: {str(e)}")
        
        print("\n🎉 Default staff accounts created successfully!")
        print("\n📋 Default Login Credentials:")
        print("=" * 50)
        print("Principal:")
        print("  Phone: +919876543211")
        print("  Password: principal123")
        print("\nAdmin:")
        print("  Phone: +919876543212")
        print("  Password: admin123")
        print("\nStaff:")
        print("  Phone: +919876543213")
        print("  Password: staff123")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error creating staff accounts: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_staff() 