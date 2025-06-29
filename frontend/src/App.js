import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Login from './components/Login';
import StaffLogin from './components/StaffLogin';
import Dashboard from './components/Dashboard';
import StaffDashboard from './components/StaffDashboard';
import TripControl from './components/TripControl';
import TripHistory from './components/TripHistory';
import Profile from './components/Profile';
import Header from './components/Header';
import './App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <div className="spinner"></div>
      </div>
    );
  }
  
  return isAuthenticated ? children : <Navigate to="/login" />;
};

// Staff Protected Route Component
const StaffProtectedRoute = ({ children }) => {
  const [isStaffAuthenticated, setIsStaffAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const staffToken = localStorage.getItem('staffToken');
    const userType = localStorage.getItem('userType');
    
    if (staffToken && userType === 'staff') {
      setIsStaffAuthenticated(true);
    }
    setLoading(false);
  }, []);

  if (loading) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh' 
      }}>
        <div className="spinner"></div>
      </div>
    );
  }
  
  return isStaffAuthenticated ? children : <Navigate to="/staff/login" />;
};

// Staff Login Wrapper Component
const StaffLoginWrapper = () => {
  const navigate = useNavigate();
  
  const handleLoginSuccess = (data) => {
    // Navigate to staff dashboard after successful login
    navigate('/staff/dashboard');
  };
  
  return <StaffLogin onLoginSuccess={handleLoginSuccess} />;
};

// Main App Content
const AppContent = () => {
  const { isAuthenticated } = useAuth();
  const [userType, setUserType] = useState(null);

  useEffect(() => {
    const storedUserType = localStorage.getItem('userType');
    setUserType(storedUserType);
  }, []);

  return (
    <div className="App">
      {isAuthenticated && userType === 'driver' && <Header />}
      <main className="main-content">
        <Routes>
          {/* Driver Routes */}
          <Route path="/login" element={
            isAuthenticated && userType === 'driver' ? <Navigate to="/dashboard" /> : <Login />
          } />
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          } />
          <Route path="/trip-control" element={
            <ProtectedRoute>
              <TripControl />
            </ProtectedRoute>
          } />
          <Route path="/trip-history" element={
            <ProtectedRoute>
              <TripHistory />
            </ProtectedRoute>
          } />
          <Route path="/profile" element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          } />
          
          {/* Staff Routes */}
          <Route path="/staff/login" element={
            userType === 'staff' ? <Navigate to="/staff/dashboard" /> : <StaffLoginWrapper />
          } />
          <Route path="/staff/dashboard" element={
            <StaffProtectedRoute>
              <StaffDashboard />
            </StaffProtectedRoute>
          } />
          
          {/* Default Routes */}
          <Route path="/" element={
            userType === 'staff' ? <Navigate to="/staff/login" /> : <Navigate to="/login" />
          } />
        </Routes>
      </main>
    </div>
  );
};

// Main App Component
const App = () => {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
};

export default App;
 