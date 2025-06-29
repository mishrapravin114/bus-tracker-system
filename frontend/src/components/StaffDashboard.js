import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './StaffDashboard.css';

const StaffDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [dashboardStats, setDashboardStats] = useState(null);
  const [tripAnalytics, setTripAnalytics] = useState(null);
  const [driverAnalytics, setDriverAnalytics] = useState([]);
  const [complaintAnalytics, setComplaintAnalytics] = useState(null);
  const [revenueAnalytics, setRevenueAnalytics] = useState(null);
  const [complaints, setComplaints] = useState([]);
  const [drivers, setDrivers] = useState([]);
  const [parents, setParents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const token = localStorage.getItem('staffToken');

  const fetchDashboardData = useCallback(async () => {
    try {
      setLoading(true);
      const headers = { Authorization: `Bearer ${token}` };

      // Fetch all dashboard data
      const [
        statsResponse,
        tripsResponse,
        driversResponse,
        complaintsResponse,
        revenueResponse,
        complaintsListResponse,
        driversListResponse,
        parentsListResponse
      ] = await Promise.all([
        axios.get('http://localhost:8000/analytics/dashboard', { headers }),
        axios.get('http://localhost:8000/analytics/trips', { headers }),
        axios.get('http://localhost:8000/analytics/drivers', { headers }),
        axios.get('http://localhost:8000/analytics/complaints', { headers }),
        axios.get('http://localhost:8000/analytics/revenue', { headers }),
        axios.get('http://localhost:8000/complaints/', { headers }),
        axios.get('http://localhost:8000/admin/drivers', { headers }),
        axios.get('http://localhost:8000/admin/parents', { headers })
      ]);

      setDashboardStats(statsResponse.data);
      setTripAnalytics(tripsResponse.data);
      setDriverAnalytics(driversResponse.data);
      setComplaintAnalytics(complaintsResponse.data);
      setRevenueAnalytics(revenueResponse.data);
      setComplaints(complaintsListResponse.data);
      setDrivers(driversListResponse.data);
      setParents(parentsListResponse.data);
    } catch (err) {
      setError('Failed to fetch dashboard data');
      console.error('Dashboard data fetch error:', err);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const handleLogout = () => {
    localStorage.removeItem('staffToken');
    localStorage.removeItem('userType');
    localStorage.removeItem('userId');
    window.location.reload();
  };

  if (loading) {
    return (
      <div className="staff-dashboard-loading">
        <div className="loading-spinner"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="staff-dashboard-error">
        <h3>Error</h3>
        <p>{error}</p>
        <button onClick={fetchDashboardData}>Retry</button>
      </div>
    );
  }

  return (
    <div className="staff-dashboard">
      <header className="staff-dashboard-header">
        <div className="header-content">
          <h1>🏫 School Bus Management Dashboard</h1>
          <div className="header-actions">
            <span className="user-info">Welcome, Staff Member</span>
            <button onClick={handleLogout} className="logout-button">
              Logout
            </button>
          </div>
        </div>
      </header>

      <nav className="staff-dashboard-nav">
        <button 
          className={`nav-tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          📊 Overview
        </button>
        <button 
          className={`nav-tab ${activeTab === 'drivers' ? 'active' : ''}`}
          onClick={() => setActiveTab('drivers')}
        >
          🚌 Drivers
        </button>
        <button 
          className={`nav-tab ${activeTab === 'complaints' ? 'active' : ''}`}
          onClick={() => setActiveTab('complaints')}
        >
          📝 Complaints
        </button>
        <button 
          className={`nav-tab ${activeTab === 'revenue' ? 'active' : ''}`}
          onClick={() => setActiveTab('revenue')}
        >
          💰 Revenue
        </button>
        <button 
          className={`nav-tab ${activeTab === 'parents' ? 'active' : ''}`}
          onClick={() => setActiveTab('parents')}
        >
          👨‍👩‍👧‍👦 Parents
        </button>
      </nav>

      <main className="staff-dashboard-main">
        {activeTab === 'overview' && (
          <OverviewTab 
            dashboardStats={dashboardStats}
            tripAnalytics={tripAnalytics}
            complaintAnalytics={complaintAnalytics}
          />
        )}
        
        {activeTab === 'drivers' && (
          <DriversTab 
            drivers={drivers}
            driverAnalytics={driverAnalytics}
          />
        )}
        
        {activeTab === 'complaints' && (
          <ComplaintsTab 
            complaints={complaints}
            complaintAnalytics={complaintAnalytics}
          />
        )}
        
        {activeTab === 'revenue' && (
          <RevenueTab 
            revenueAnalytics={revenueAnalytics}
          />
        )}
        
        {activeTab === 'parents' && (
          <ParentsTab 
            parents={parents}
          />
        )}
      </main>
    </div>
  );
};

// Overview Tab Component
const OverviewTab = ({ dashboardStats, tripAnalytics, complaintAnalytics }) => (
  <div className="overview-tab">
    <div className="stats-grid">
      <div className="stat-card">
        <h3>Total Drivers</h3>
        <p className="stat-number">{dashboardStats?.total_drivers || 0}</p>
        <span className="stat-label">Active: {dashboardStats?.active_drivers || 0}</span>
      </div>
      
      <div className="stat-card">
        <h3>Total Parents</h3>
        <p className="stat-number">{dashboardStats?.total_parents || 0}</p>
        <span className="stat-label">Subscribed: {dashboardStats?.active_subscriptions || 0}</span>
      </div>
      
      <div className="stat-card">
        <h3>Today's Trips</h3>
        <p className="stat-number">{dashboardStats?.total_trips_today || 0}</p>
        <span className="stat-label">Active: {dashboardStats?.active_trips || 0}</span>
      </div>
      
      <div className="stat-card">
        <h3>Monthly Revenue</h3>
        <p className="stat-number">₹{dashboardStats?.monthly_revenue || 0}</p>
        <span className="stat-label">Average Rating: {dashboardStats?.avg_driver_rating?.toFixed(1) || 0}</span>
      </div>
    </div>

    <div className="analytics-grid">
      <div className="analytics-card">
        <h3>Trip Analytics (Last 30 Days)</h3>
        <div className="analytics-content">
          <div className="analytics-item">
            <span>Total Trips:</span>
            <strong>{tripAnalytics?.total_trips || 0}</strong>
          </div>
          <div className="analytics-item">
            <span>Completed:</span>
            <strong>{tripAnalytics?.completed_trips || 0}</strong>
          </div>
          <div className="analytics-item">
            <span>Total Distance:</span>
            <strong>{tripAnalytics?.total_distance?.toFixed(1) || 0} km</strong>
          </div>
          <div className="analytics-item">
            <span>Avg Duration:</span>
            <strong>{tripAnalytics?.avg_trip_duration?.toFixed(1) || 0} min</strong>
          </div>
        </div>
      </div>

      <div className="analytics-card">
        <h3>Complaint Analytics</h3>
        <div className="analytics-content">
          <div className="analytics-item">
            <span>Total Complaints:</span>
            <strong>{complaintAnalytics?.total_complaints || 0}</strong>
          </div>
          <div className="analytics-item">
            <span>Open:</span>
            <strong>{complaintAnalytics?.open_complaints || 0}</strong>
          </div>
          <div className="analytics-item">
            <span>Resolved:</span>
            <strong>{complaintAnalytics?.resolved_complaints || 0}</strong>
          </div>
          <div className="analytics-item">
            <span>Avg Resolution Time:</span>
            <strong>{complaintAnalytics?.avg_resolution_time?.toFixed(1) || 0} hrs</strong>
          </div>
        </div>
      </div>
    </div>
  </div>
);

// Drivers Tab Component
const DriversTab = ({ drivers, driverAnalytics }) => (
  <div className="drivers-tab">
    <h2>Driver Management</h2>
    
    <div className="drivers-grid">
      {drivers.map(driver => {
        const analytics = driverAnalytics.find(a => a.driver_id === driver.id);
        return (
          <div key={driver.id} className="driver-card">
            <div className="driver-header">
              <h3>{driver.name}</h3>
              <span className={`status ${driver.is_active ? 'active' : 'inactive'}`}>
                {driver.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
            
            <div className="driver-details">
              <p><strong>Phone:</strong> {driver.phone}</p>
              <p><strong>Bus:</strong> {driver.bus_number}</p>
              <p><strong>License:</strong> {driver.license_number}</p>
              <p><strong>Experience:</strong> {driver.experience_years} years</p>
              <p><strong>Rating:</strong> ⭐ {driver.rating?.toFixed(1) || 5.0}</p>
            </div>
            
            {analytics && (
              <div className="driver-analytics">
                <div className="analytics-item">
                  <span>Total Trips:</span>
                  <strong>{analytics.total_trips}</strong>
                </div>
                <div className="analytics-item">
                  <span>Distance:</span>
                  <strong>{analytics.total_distance?.toFixed(1)} km</strong>
                </div>
                <div className="analytics-item">
                  <span>Completion Rate:</span>
                  <strong>{analytics.completion_rate?.toFixed(1)}%</strong>
                </div>
                <div className="analytics-item">
                  <span>Complaints:</span>
                  <strong>{analytics.complaints_count}</strong>
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  </div>
);

// Complaints Tab Component
const ComplaintsTab = ({ complaints, complaintAnalytics }) => (
  <div className="complaints-tab">
    <h2>Complaint Management</h2>
    
    <div className="complaints-stats">
      <div className="stat-item">
        <span>Total:</span>
        <strong>{complaintAnalytics?.total_complaints || 0}</strong>
      </div>
      <div className="stat-item">
        <span>Open:</span>
        <strong>{complaintAnalytics?.open_complaints || 0}</strong>
      </div>
      <div className="stat-item">
        <span>Resolved:</span>
        <strong>{complaintAnalytics?.resolved_complaints || 0}</strong>
      </div>
    </div>
    
    <div className="complaints-list">
      {complaints.map(complaint => (
        <div key={complaint.id} className="complaint-card">
          <div className="complaint-header">
            <h4>{complaint.title}</h4>
            <div className="complaint-meta">
              <span className={`priority ${complaint.priority}`}>
                {complaint.priority}
              </span>
              <span className={`status ${complaint.status}`}>
                {complaint.status}
              </span>
            </div>
          </div>
          
          <p className="complaint-description">{complaint.description}</p>
          
          <div className="complaint-details">
            <span><strong>Category:</strong> {complaint.category || 'General'}</span>
            <span><strong>Created:</strong> {new Date(complaint.created_at).toLocaleDateString()}</span>
          </div>
          
          {complaint.resolution_notes && (
            <div className="resolution-notes">
              <strong>Resolution:</strong> {complaint.resolution_notes}
            </div>
          )}
        </div>
      ))}
    </div>
  </div>
);

// Revenue Tab Component
const RevenueTab = ({ revenueAnalytics }) => (
  <div className="revenue-tab">
    <h2>Revenue Analytics</h2>
    
    <div className="revenue-stats">
      <div className="stat-card">
        <h3>Monthly Revenue</h3>
        <p className="stat-number">₹{revenueAnalytics?.monthly_revenue || 0}</p>
      </div>
      
      <div className="stat-card">
        <h3>Total Subscriptions</h3>
        <p className="stat-number">{revenueAnalytics?.total_subscriptions || 0}</p>
      </div>
      
      <div className="stat-card">
        <h3>Active Subscriptions</h3>
        <p className="stat-number">{revenueAnalytics?.active_subscriptions || 0}</p>
      </div>
      
      <div className="stat-card">
        <h3>Growth Rate</h3>
        <p className="stat-number">{revenueAnalytics?.subscription_growth?.toFixed(1) || 0}%</p>
      </div>
    </div>
    
    <div className="revenue-chart">
      <h3>Revenue by Month</h3>
      <div className="chart-container">
        {revenueAnalytics?.revenue_by_month?.map((month, index) => (
          <div key={index} className="chart-bar">
            <div 
              className="bar-fill" 
              style={{ height: `${(month.revenue / 1000) * 2}px` }}
            ></div>
            <span className="bar-label">{month.month}</span>
            <span className="bar-value">₹{month.revenue}</span>
          </div>
        ))}
      </div>
    </div>
  </div>
);

// Parents Tab Component
const ParentsTab = ({ parents }) => (
  <div className="parents-tab">
    <h2>Parent Management</h2>
    
    <div className="parents-grid">
      {parents.map(parent => (
        <div key={parent.id} className="parent-card">
          <div className="parent-header">
            <h3>{parent.name}</h3>
            <span className={`status ${parent.is_active ? 'active' : 'inactive'}`}>
              {parent.is_active ? 'Active' : 'Inactive'}
            </span>
          </div>
          
          <div className="parent-details">
            <p><strong>Phone:</strong> {parent.phone}</p>
            <p><strong>Email:</strong> {parent.email || 'N/A'}</p>
            <p><strong>Child:</strong> {parent.child_name}</p>
            <p><strong>Address:</strong> {parent.address || 'N/A'}</p>
          </div>
        </div>
      ))}
    </div>
  </div>
);

export default StaffDashboard; 