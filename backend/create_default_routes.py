#!/usr/bin/env python3
"""
Script to create default bus routes for testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database import SessionLocal
from database.models import BusRoute
from schemas import BusRouteCreate
import json

def create_default_routes():
    """Create default bus routes"""
    db = SessionLocal()
    
    try:
        # Check if routes already exist
        existing_routes = db.query(BusRoute).filter(BusRoute.route_number == "R001").first()
        if existing_routes:
            print("Default routes already exist!")
            return
        
        # Create default bus routes
        default_routes = [
            {
                "route_name": "Morning Route",
                "route_number": "R001",
                "start_location": "Bus Depot",
                "end_location": "School",
                "estimated_duration": 45,
                "distance": 12.5,
                "stops": json.dumps([
                    "Bus Depot",
                    "Central Market",
                    "Residential Area A",
                    "Residential Area B",
                    "School"
                ])
            },
            {
                "route_name": "Afternoon Route",
                "route_number": "R002",
                "start_location": "School",
                "end_location": "Bus Depot",
                "estimated_duration": 50,
                "distance": 13.2,
                "stops": json.dumps([
                    "School",
                    "Residential Area B",
                    "Residential Area A",
                    "Central Market",
                    "Bus Depot"
                ])
            },
            {
                "route_name": "Express Route",
                "route_number": "R003",
                "start_location": "Bus Depot",
                "end_location": "School",
                "estimated_duration": 30,
                "distance": 10.8,
                "stops": json.dumps([
                    "Bus Depot",
                    "Highway Junction",
                    "School"
                ])
            }
        ]
        
        for route_data in default_routes:
            try:
                route_create = BusRouteCreate(**route_data)
                db_route = BusRoute(
                    route_name=route_create.route_name,
                    route_number=route_create.route_number,
                    start_location=route_create.start_location,
                    end_location=route_create.end_location,
                    estimated_duration=route_create.estimated_duration,
                    distance=route_create.distance,
                    stops=route_create.stops
                )
                
                db.add(db_route)
                print(f"✅ Created route: {route_create.route_name} ({route_create.route_number})")
            except Exception as e:
                print(f"❌ Failed to create {route_data['route_name']}: {str(e)}")
        
        db.commit()
        print("\n🎉 Default bus routes created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating routes: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    create_default_routes() 