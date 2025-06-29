from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, or_
from datetime import datetime
from typing import List, Optional
from database.models import Complaint, Parent, Driver, Staff
from schemas import ComplaintCreate, ComplaintUpdate, ComplaintResponse
from database.models import ComplaintStatus, ComplaintPriority

class ComplaintService:
    def create_complaint(self, db: Session, complaint: ComplaintCreate) -> ComplaintResponse:
        """Create a new complaint"""
        db_complaint = Complaint(
            parent_id=complaint.parent_id,
            driver_id=complaint.driver_id,
            title=complaint.title,
            description=complaint.description,
            category=complaint.category,
            priority=complaint.priority
        )
        
        db.add(db_complaint)
        db.commit()
        db.refresh(db_complaint)
        
        return ComplaintResponse.from_orm(db_complaint)

    def get_complaint_by_id(self, db: Session, complaint_id: int) -> Optional[ComplaintResponse]:
        """Get complaint by ID"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        return ComplaintResponse.from_orm(complaint) if complaint else None

    def get_all_complaints(self, db: Session, skip: int = 0, limit: int = 100) -> List[ComplaintResponse]:
        """Get all complaints with pagination"""
        complaints = db.query(Complaint).offset(skip).limit(limit).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def get_complaints_by_status(self, db: Session, status: ComplaintStatus) -> List[ComplaintResponse]:
        """Get complaints by status"""
        complaints = db.query(Complaint).filter(Complaint.status == status).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def get_complaints_by_priority(self, db: Session, priority: ComplaintPriority) -> List[ComplaintResponse]:
        """Get complaints by priority"""
        complaints = db.query(Complaint).filter(Complaint.priority == priority).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def get_complaints_by_driver(self, db: Session, driver_id: int) -> List[ComplaintResponse]:
        """Get complaints for a specific driver"""
        complaints = db.query(Complaint).filter(Complaint.driver_id == driver_id).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def get_complaints_by_parent(self, db: Session, parent_id: int) -> List[ComplaintResponse]:
        """Get complaints from a specific parent"""
        complaints = db.query(Complaint).filter(Complaint.parent_id == parent_id).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def update_complaint(self, db: Session, complaint_id: int, complaint_update: ComplaintUpdate) -> Optional[ComplaintResponse]:
        """Update a complaint"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        
        if not complaint:
            return None
        
        # Update fields
        update_data = complaint_update.dict(exclude_unset=True)
        
        # If status is being updated to resolved, set resolved_at
        if update_data.get('status') == ComplaintStatus.RESOLVED:
            update_data['resolved_at'] = datetime.now()
        
        for key, value in update_data.items():
            if hasattr(complaint, key):
                setattr(complaint, key, value)
        
        db.commit()
        db.refresh(complaint)
        
        return ComplaintResponse.from_orm(complaint)

    def assign_complaint(self, db: Session, complaint_id: int, staff_id: int) -> Optional[ComplaintResponse]:
        """Assign a complaint to a staff member"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        staff = db.query(Staff).filter(Staff.id == staff_id).first()
        
        if not complaint or not staff:
            return None
        
        complaint.assigned_staff_id = staff_id
        complaint.status = ComplaintStatus.IN_PROGRESS
        
        db.commit()
        db.refresh(complaint)
        
        return ComplaintResponse.from_orm(complaint)

    def resolve_complaint(self, db: Session, complaint_id: int, resolution_notes: str) -> Optional[ComplaintResponse]:
        """Resolve a complaint"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        
        if not complaint:
            return None
        
        complaint.status = ComplaintStatus.RESOLVED
        complaint.resolution_notes = resolution_notes
        complaint.resolved_at = datetime.now()
        
        db.commit()
        db.refresh(complaint)
        
        return ComplaintResponse.from_orm(complaint)

    def close_complaint(self, db: Session, complaint_id: int) -> Optional[ComplaintResponse]:
        """Close a complaint"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        
        if not complaint:
            return None
        
        complaint.status = ComplaintStatus.CLOSED
        
        db.commit()
        db.refresh(complaint)
        
        return ComplaintResponse.from_orm(complaint)

    def delete_complaint(self, db: Session, complaint_id: int) -> bool:
        """Delete a complaint"""
        complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        
        if not complaint:
            return False
        
        db.delete(complaint)
        db.commit()
        
        return True

    def get_complaint_stats(self, db: Session) -> dict:
        """Get complaint statistics"""
        total_complaints = db.query(Complaint).count()
        
        # Complaints by status
        open_complaints = db.query(Complaint).filter(Complaint.status == ComplaintStatus.OPEN).count()
        in_progress_complaints = db.query(Complaint).filter(Complaint.status == ComplaintStatus.IN_PROGRESS).count()
        resolved_complaints = db.query(Complaint).filter(Complaint.status == ComplaintStatus.RESOLVED).count()
        closed_complaints = db.query(Complaint).filter(Complaint.status == ComplaintStatus.CLOSED).count()
        
        # Complaints by priority
        urgent_complaints = db.query(Complaint).filter(Complaint.priority == ComplaintPriority.URGENT).count()
        high_complaints = db.query(Complaint).filter(Complaint.priority == ComplaintPriority.HIGH).count()
        medium_complaints = db.query(Complaint).filter(Complaint.priority == ComplaintPriority.MEDIUM).count()
        low_complaints = db.query(Complaint).filter(Complaint.priority == ComplaintPriority.LOW).count()
        
        # Complaints by category
        complaints_by_category = db.query(
            Complaint.category,
            func.count(Complaint.id)
        ).group_by(Complaint.category).all()
        
        return {
            "total_complaints": total_complaints,
            "by_status": {
                "open": open_complaints,
                "in_progress": in_progress_complaints,
                "resolved": resolved_complaints,
                "closed": closed_complaints
            },
            "by_priority": {
                "urgent": urgent_complaints,
                "high": high_complaints,
                "medium": medium_complaints,
                "low": low_complaints
            },
            "by_category": dict(complaints_by_category)
        }

    def get_recent_complaints(self, db: Session, limit: int = 10) -> List[ComplaintResponse]:
        """Get recent complaints"""
        complaints = db.query(Complaint).order_by(desc(Complaint.created_at)).limit(limit).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints]

    def search_complaints(self, db: Session, search_term: str) -> List[ComplaintResponse]:
        """Search complaints by title or description"""
        complaints = db.query(Complaint).filter(
            or_(
                Complaint.title.ilike(f"%{search_term}%"),
                Complaint.description.ilike(f"%{search_term}%")
            )
        ).all()
        return [ComplaintResponse.from_orm(complaint) for complaint in complaints] 