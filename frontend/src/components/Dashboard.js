import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';
import toast from 'react-hot-toast';
import { 
  FaPlay, 
  FaStop, 
  FaMapMarkedAlt, 
  FaHistory, 
  FaUsers, 
  FaRoute,
  FaClock,
  FaCheckCircle
} from 'react-icons/fa';
import './Dashboard.css';

const Dashboard = () => {
  const { driver } = useAuth();
  const [activeTrip, setActiveTrip] = useState(null);
  const [stats, setStats] = useState({
    totalTrips: 0,
    completedTrips: 0,
    totalDistance: 0,
    totalParents: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Get active trip
      const tripsResponse = await axios.get('/trips/');
      const activeTripData = tripsResponse.data.find(trip => trip.status === 'active');
      setActiveTrip(activeTripData);

      // Get statistics (you would implement these endpoints in the backend)
      // For now, using mock data
      setStats({
        totalTrips: tripsResponse.data.length,
        completedTrips: tripsResponse.data.filter(trip => trip.status === 'completed').length,
        totalDistance: 1250, // km
        totalParents: 15
      });
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const startTrip = async () => {
    try {
      const response = await axios.post('/trips/', {
        route_name: 'Morning Route',
        start_location: 'Bus Depot',
        end_location: 'School'
      });
      
      setActiveTrip(response.data);
      toast.success('Trip started successfully!');
      fetchDashboardData();
    } catch (error) {
      console.error('Error starting trip:', error);
      toast.error('Failed to start trip');
    }
  };

  const endTrip = async () => {
    if (!activeTrip) return;
    
    try {
      await axios.post(`/trips/${activeTrip.id}/end`);
      setActiveTrip(null);
      toast.success('Trip ended successfully!');
      fetchDashboardData();
    } catch (error) {
      console.error('Error ending trip:', error);
      toast.error('Failed to end trip');
    }
  };

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="spinner"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Welcome back, {driver?.name}!</h1>
        <p>Bus {driver?.bus_number} • {driver?.license_number}</p>
      </div>

      {/* Trip Status Card */}
      <div className="card trip-status-card">
        <div className="trip-status-header">
          <h2>Trip Status</h2>
          {activeTrip && <span className="status-active">Active Trip</span>}
        </div>
        
        {activeTrip ? (
          <div className="active-trip-info">
            <div className="trip-details">
              <h3>{activeTrip.route_name}</h3>
              <p>Started: {new Date(activeTrip.started_at).toLocaleTimeString()}</p>
              <p>From: {activeTrip.start_location}</p>
              <p>To: {activeTrip.end_location}</p>
            </div>
            <button className="btn btn-danger" onClick={endTrip}>
              <FaStop /> End Trip
            </button>
          </div>
        ) : (
          <div className="no-active-trip">
            <p>No active trip</p>
            <button className="btn btn-success" onClick={startTrip}>
              <FaPlay /> Start Trip
            </button>
          </div>
        )}
      </div>

      {/* Statistics Grid */}
      <div className="stats-grid">
        <div className="card stat-card">
          <div className="stat-icon">
            <FaRoute />
          </div>
          <div className="stat-content">
            <h3>{stats.totalTrips}</h3>
            <p>Total Trips</p>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon">
            <FaCheckCircle />
          </div>
          <div className="stat-content">
            <h3>{stats.completedTrips}</h3>
            <p>Completed Trips</p>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon">
            <FaMapMarkedAlt />
          </div>
          <div className="stat-content">
            <h3>{stats.totalDistance} km</h3>
            <p>Total Distance</p>
          </div>
        </div>

        <div className="card stat-card">
          <div className="stat-icon">
            <FaUsers />
          </div>
          <div className="stat-content">
            <h3>{stats.totalParents}</h3>
            <p>Subscribed Parents</p>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="quick-actions">
        <h2>Quick Actions</h2>
        <div className="actions-grid">
          <Link to="/trip-control" className="action-card">
            <div className="action-icon">
              <FaPlay />
            </div>
            <h3>Trip Control</h3>
            <p>Start, stop, and manage trips</p>
          </Link>

          <Link to="/trip-history" className="action-card">
            <div className="action-icon">
              <FaHistory />
            </div>
            <h3>Trip History</h3>
            <p>View past trips and statistics</p>
          </Link>

          <Link to="/profile" className="action-card">
            <div className="action-icon">
              <FaUsers />
            </div>
            <h3>Profile</h3>
            <p>Update your information</p>
          </Link>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2>Recent Activity</h2>
        <div className="activity-list">
          {activeTrip ? (
            <div className="activity-item">
              <div className="activity-icon active">
                <FaPlay />
              </div>
              <div className="activity-content">
                <h4>Trip Started</h4>
                <p>Started {activeTrip.route_name} at {new Date(activeTrip.started_at).toLocaleTimeString()}</p>
              </div>
            </div>
          ) : (
            <div className="activity-item">
              <div className="activity-icon">
                <FaClock />
              </div>
              <div className="activity-content">
                <h4>No Active Trip</h4>
                <p>Ready to start a new trip</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard; 