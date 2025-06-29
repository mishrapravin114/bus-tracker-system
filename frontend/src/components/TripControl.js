import React, { useState, useEffect, useRef, useCallback } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { 
  FaPlay, 
  FaStop, 
  FaMapMarkedAlt, 
  FaLocationArrow,
  FaRoute,
  FaClock,
  FaExclamationTriangle
} from 'react-icons/fa';
import './TripControl.css';

const TripControl = () => {
  const [activeTrip, setActiveTrip] = useState(null);
  const [currentLocation, setCurrentLocation] = useState(null);
  const [locationError, setLocationError] = useState(null);
  const [isTracking, setIsTracking] = useState(false);
  const [tripForm, setTripForm] = useState({
    route_name: '',
    start_location: '',
    end_location: ''
  });
  const [loading, setLoading] = useState(false);
  const locationIntervalRef = useRef(null);

  const getCurrentLocation = () => {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject(new Error('Geolocation is not supported by this browser.'));
        return;
      }

      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude, accuracy } = position.coords;
          resolve({
            latitude,
            longitude,
            accuracy,
            timestamp: new Date().toISOString()
          });
        },
        (error) => {
          reject(error);
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 300000 // 5 minutes
        }
      );
    });
  };

  const updateLocationOnServer = useCallback(async (location) => {
    if (!activeTrip) return;

    try {
      await axios.post(`/trips/${activeTrip.id}/location`, {
        latitude: location.latitude,
        longitude: location.longitude,
        accuracy: location.accuracy
      });
    } catch (error) {
      console.error('Error updating location on server:', error);
    }
  }, [activeTrip]);

  const startLocationTracking = useCallback(() => {
    setIsTracking(true);
    setLocationError(null);

    // Get initial location
    getCurrentLocation()
      .then(location => {
        setCurrentLocation(location);
        updateLocationOnServer(location);
      })
      .catch(error => {
        console.error('Error getting location:', error);
        setLocationError('Failed to get current location. Please check your GPS settings.');
      });

    // Set up interval for location updates (every 5 minutes)
    locationIntervalRef.current = setInterval(async () => {
      try {
        const location = await getCurrentLocation();
        setCurrentLocation(location);
        updateLocationOnServer(location);
      } catch (error) {
        console.error('Error updating location:', error);
        setLocationError('Failed to update location.');
      }
    }, 300000); // 5 minutes
  }, [updateLocationOnServer]);

  const fetchActiveTrip = useCallback(async () => {
    try {
      const response = await axios.get('/trips/active');
      if (response.data) {
        setActiveTrip(response.data);
        startLocationTracking();
      }
    } catch (error) {
      console.error('Error fetching active trip:', error);
    }
  }, [startLocationTracking]);

  useEffect(() => {
    fetchActiveTrip();
    return () => {
      if (locationIntervalRef.current) {
        clearInterval(locationIntervalRef.current);
      }
    };
  }, [fetchActiveTrip]);

  const stopLocationTracking = () => {
    setIsTracking(false);
    if (locationIntervalRef.current) {
      clearInterval(locationIntervalRef.current);
      locationIntervalRef.current = null;
    }
  };

  const handleStartTrip = async (e) => {
    e.preventDefault();
    
    if (!tripForm.route_name || !tripForm.start_location || !tripForm.end_location) {
      toast.error('Please fill in all fields');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post('/trips/', tripForm);
      setActiveTrip(response.data);
      startLocationTracking();
      toast.success('Trip started successfully!');
      
      // Reset form
      setTripForm({
        route_name: '',
        start_location: '',
        end_location: ''
      });
    } catch (error) {
      console.error('Error starting trip:', error);
      toast.error('Failed to start trip');
    } finally {
      setLoading(false);
    }
  };

  const handleEndTrip = async () => {
    if (!activeTrip) return;

    setLoading(true);
    try {
      await axios.post(`/trips/${activeTrip.id}/end`);
      setActiveTrip(null);
      stopLocationTracking();
      setCurrentLocation(null);
      toast.success('Trip ended successfully!');
    } catch (error) {
      console.error('Error ending trip:', error);
      toast.error('Failed to end trip');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    setTripForm({
      ...tripForm,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="trip-control">
      <div className="trip-control-header">
        <h1>Trip Control</h1>
        <p>Manage your bus trips and GPS tracking</p>
      </div>

      {/* Active Trip Status */}
      {activeTrip && (
        <div className="card active-trip-card">
          <div className="active-trip-header">
            <h2>Active Trip</h2>
            <span className="status-active">Running</span>
          </div>
          
          <div className="active-trip-details">
            <div className="trip-info">
              <h3>{activeTrip.route_name}</h3>
              <p><strong>Started:</strong> {new Date(activeTrip.started_at).toLocaleString()}</p>
              <p><strong>From:</strong> {activeTrip.start_location}</p>
              <p><strong>To:</strong> {activeTrip.end_location}</p>
            </div>
            
            <div className="location-info">
              <h4>Current Location</h4>
              {currentLocation ? (
                <div className="location-details">
                  <p><strong>Latitude:</strong> {currentLocation.latitude.toFixed(6)}</p>
                  <p><strong>Longitude:</strong> {currentLocation.longitude.toFixed(6)}</p>
                  <p><strong>Accuracy:</strong> {currentLocation.accuracy} meters</p>
                  <p><strong>Last Updated:</strong> {new Date(currentLocation.timestamp).toLocaleTimeString()}</p>
                </div>
              ) : (
                <p>Getting location...</p>
              )}
              
              {locationError && (
                <div className="location-error">
                  <FaExclamationTriangle />
                  <span>{locationError}</span>
                </div>
              )}
            </div>
          </div>
          
          <button 
            className="btn btn-danger" 
            onClick={handleEndTrip}
            disabled={loading}
          >
            <FaStop /> End Trip
          </button>
        </div>
      )}

      {/* Start New Trip Form */}
      {!activeTrip && (
        <div className="card">
          <h2>Start New Trip</h2>
          <form onSubmit={handleStartTrip} className="trip-form">
            <div className="form-group">
              <label className="form-label">
                <FaRoute /> Route Name
              </label>
              <input
                type="text"
                name="route_name"
                className="form-input"
                value={tripForm.route_name}
                onChange={handleInputChange}
                placeholder="e.g., Morning Route, Afternoon Route"
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">
                <FaMapMarkedAlt /> Start Location
              </label>
              <input
                type="text"
                name="start_location"
                className="form-input"
                value={tripForm.start_location}
                onChange={handleInputChange}
                placeholder="e.g., Bus Depot, School"
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">
                <FaMapMarkedAlt /> End Location
              </label>
              <input
                type="text"
                name="end_location"
                className="form-input"
                value={tripForm.end_location}
                onChange={handleInputChange}
                placeholder="e.g., School, Bus Depot"
                required
              />
            </div>

            <button
              type="submit"
              className="btn btn-success"
              disabled={loading}
            >
              {loading ? (
                <>
                  <div className="spinner-small"></div>
                  Starting Trip...
                </>
              ) : (
                <>
                  <FaPlay /> Start Trip
                </>
              )}
            </button>
          </form>
        </div>
      )}

      {/* GPS Status */}
      <div className="card">
        <h2>GPS Status</h2>
        <div className="gps-status">
          <div className="status-item">
            <div className="status-icon">
              <FaLocationArrow />
            </div>
            <div className="status-content">
              <h4>Location Tracking</h4>
              <p>{isTracking ? 'Active' : 'Inactive'}</p>
            </div>
          </div>
          
          <div className="status-item">
            <div className="status-icon">
              <FaClock />
            </div>
            <div className="status-content">
              <h4>Update Interval</h4>
              <p>Every 5 minutes</p>
            </div>
          </div>
        </div>
      </div>

      {/* Instructions */}
      <div className="card">
        <h2>Instructions</h2>
        <div className="instructions">
          <div className="instruction-item">
            <h4>Starting a Trip</h4>
            <p>Fill in the route details and click "Start Trip". GPS tracking will begin automatically.</p>
          </div>
          
          <div className="instruction-item">
            <h4>During the Trip</h4>
            <p>Your location will be automatically shared with parents every 5 minutes via WhatsApp.</p>
          </div>
          
          <div className="instruction-item">
            <h4>Ending a Trip</h4>
            <p>Click "End Trip" when you reach the destination. GPS tracking will stop automatically.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TripControl; 