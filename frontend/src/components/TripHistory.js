import React, { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { 
  FaHistory, 
  FaRoute, 
  FaClock, 
  FaMapMarkedAlt,
  FaCheckCircle,
  FaTimesCircle,
  FaCalendarAlt
} from 'react-icons/fa';
import './TripHistory.css';

const TripHistory = () => {
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchTripHistory();
  }, []);

  const fetchTripHistory = async () => {
    try {
      setLoading(true);
      const response = await axios.get('/trips/');
      setTrips(response.data);
    } catch (error) {
      console.error('Error fetching trip history:', error);
      toast.error('Failed to load trip history');
    } finally {
      setLoading(false);
    }
  };

  const getFilteredTrips = () => {
    if (filter === 'all') return trips;
    return trips.filter(trip => trip.status === filter);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <FaCheckCircle className="status-icon completed" />;
      case 'cancelled':
        return <FaTimesCircle className="status-icon cancelled" />;
      default:
        return <FaClock className="status-icon active" />;
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'completed':
        return 'Completed';
      case 'cancelled':
        return 'Cancelled';
      case 'active':
        return 'Active';
      default:
        return status;
    }
  };

  const formatDuration = (startTime, endTime) => {
    if (!endTime) return 'In Progress';
    
    const start = new Date(startTime);
    const end = new Date(endTime);
    const diffMs = end - start;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const remainingMins = diffMins % 60;
    
    if (diffHours > 0) {
      return `${diffHours}h ${remainingMins}m`;
    }
    return `${diffMins}m`;
  };

  if (loading) {
    return (
      <div className="trip-history-loading">
        <div className="spinner"></div>
        <p>Loading trip history...</p>
      </div>
    );
  }

  const filteredTrips = getFilteredTrips();

  return (
    <div className="trip-history">
      <div className="trip-history-header">
        <h1>Trip History</h1>
        <p>View your past trips and performance</p>
      </div>

      {/* Statistics */}
      <div className="stats-overview">
        <div className="stat-card">
          <div className="stat-icon">
            <FaRoute />
          </div>
          <div className="stat-content">
            <h3>{trips.length}</h3>
            <p>Total Trips</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">
            <FaCheckCircle />
          </div>
          <div className="stat-content">
            <h3>{trips.filter(t => t.status === 'completed').length}</h3>
            <p>Completed</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">
            <FaTimesCircle />
          </div>
          <div className="stat-content">
            <h3>{trips.filter(t => t.status === 'cancelled').length}</h3>
            <p>Cancelled</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">
            <FaClock />
          </div>
          <div className="stat-content">
            <h3>{trips.filter(t => t.status === 'active').length}</h3>
            <p>Active</p>
          </div>
        </div>
      </div>

      {/* Filter */}
      <div className="filter-section">
        <h2>Trip List</h2>
        <div className="filter-buttons">
          <button 
            className={`filter-btn ${filter === 'all' ? 'active' : ''}`}
            onClick={() => setFilter('all')}
          >
            All Trips
          </button>
          <button 
            className={`filter-btn ${filter === 'completed' ? 'active' : ''}`}
            onClick={() => setFilter('completed')}
          >
            Completed
          </button>
          <button 
            className={`filter-btn ${filter === 'cancelled' ? 'active' : ''}`}
            onClick={() => setFilter('cancelled')}
          >
            Cancelled
          </button>
          <button 
            className={`filter-btn ${filter === 'active' ? 'active' : ''}`}
            onClick={() => setFilter('active')}
          >
            Active
          </button>
        </div>
      </div>

      {/* Trip List */}
      <div className="trip-list">
        {filteredTrips.length === 0 ? (
          <div className="no-trips">
            <FaHistory size={48} />
            <h3>No trips found</h3>
            <p>No trips match the selected filter.</p>
          </div>
        ) : (
          filteredTrips.map(trip => (
            <div key={trip.id} className="trip-card">
              <div className="trip-header">
                <div className="trip-title">
                  {getStatusIcon(trip.status)}
                  <div>
                    <h3>{trip.route_name}</h3>
                    <span className={`status-badge ${trip.status}`}>
                      {getStatusText(trip.status)}
                    </span>
                  </div>
                </div>
                <div className="trip-date">
                  <FaCalendarAlt />
                  <span>{new Date(trip.started_at).toLocaleDateString()}</span>
                </div>
              </div>

              <div className="trip-details">
                <div className="trip-route">
                  <div className="route-point">
                    <FaMapMarkedAlt />
                    <span>{trip.start_location}</span>
                  </div>
                  <div className="route-arrow">→</div>
                  <div className="route-point">
                    <FaMapMarkedAlt />
                    <span>{trip.end_location}</span>
                  </div>
                </div>

                <div className="trip-timing">
                  <div className="time-info">
                    <strong>Started:</strong> {new Date(trip.started_at).toLocaleTimeString()}
                  </div>
                  {trip.ended_at && (
                    <div className="time-info">
                      <strong>Ended:</strong> {new Date(trip.ended_at).toLocaleTimeString()}
                    </div>
                  )}
                  <div className="time-info">
                    <strong>Duration:</strong> {formatDuration(trip.started_at, trip.ended_at)}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default TripHistory; 