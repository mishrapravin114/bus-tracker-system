from sqlalchemy.orm import Session
from database.models import Driver
from schemas import DriverCreate, DriverResponse
from utils.auth import get_password_hash, verify_password
from typing import List, Optional
from fastapi import HTTPException

class DriverService:
    def create_driver(self, db: Session, driver: DriverCreate) -> DriverResponse:
        """Create a new driver"""
        # Check if driver already exists
        existing_driver = db.query(Driver).filter(
            (Driver.phone == driver.phone) | 
            (Driver.license_number == driver.license_number)
        ).first()
        
        if existing_driver:
            raise HTTPException(
                status_code=400, 
                detail="Driver with this phone or license number already exists"
            )
        
        # Create new driver
        hashed_password = get_password_hash(driver.password)
        db_driver = Driver(
            name=driver.name,
            phone=driver.phone,
            password_hash=hashed_password,
            license_number=driver.license_number,
            bus_number=driver.bus_number
        )
        
        db.add(db_driver)
        db.commit()
        db.refresh(db_driver)
        
        return DriverResponse.from_orm(db_driver)
    
    def authenticate_driver(self, db: Session, phone: str, password: str) -> Optional[Driver]:
        """Authenticate a driver"""
        driver = db.query(Driver).filter(Driver.phone == phone).first()
        if not driver:
            return None
        
        if not verify_password(password, driver.password_hash):
            return None
        
        return driver
    
    def get_driver_by_id(self, db: Session, driver_id: int) -> Optional[Driver]:
        """Get driver by ID"""
        return db.query(Driver).filter(Driver.id == driver_id).first()
    
    def get_driver_by_phone(self, db: Session, phone: str) -> Optional[Driver]:
        """Get driver by phone number"""
        return db.query(Driver).filter(Driver.phone == phone).first()
    
    def get_all_drivers(self, db: Session) -> List[Driver]:
        """Get all active drivers"""
        return db.query(Driver).filter(Driver.is_active == True).all()
    
    def update_driver(self, db: Session, driver_id: int, **kwargs) -> Optional[Driver]:
        """Update driver information"""
        driver = self.get_driver_by_id(db, driver_id)
        if not driver:
            return None
        
        for key, value in kwargs.items():
            if hasattr(driver, key):
                setattr(driver, key, value)
        
        db.commit()
        db.refresh(driver)
        return driver
    
    def deactivate_driver(self, db: Session, driver_id: int) -> bool:
        """Deactivate a driver"""
        driver = self.get_driver_by_id(db, driver_id)
        if not driver:
            return False
        
        driver.is_active = False
        db.commit()
        return True 