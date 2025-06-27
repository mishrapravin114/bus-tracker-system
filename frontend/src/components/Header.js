import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { FaBus, FaUser, FaSignOutAlt, FaBars, FaTimes } from 'react-icons/fa';
import './Header.css';

const Header = () => {
  const { driver, logout } = useAuth();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const location = useLocation();

  const handleLogout = () => {
    logout();
    setIsMenuOpen(false);
  };

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <header className="header">
      <div className="header-container">
        <div className="header-left">
          <Link to="/dashboard" className="logo">
            <FaBus size={24} />
            <span>Bus Tracker</span>
          </Link>
        </div>

        <nav className={`nav-menu ${isMenuOpen ? 'active' : ''}`}>
          <Link 
            to="/dashboard" 
            className={`nav-link ${isActive('/dashboard') ? 'active' : ''}`}
            onClick={() => setIsMenuOpen(false)}
          >
            Dashboard
          </Link>
          <Link 
            to="/trip-control" 
            className={`nav-link ${isActive('/trip-control') ? 'active' : ''}`}
            onClick={() => setIsMenuOpen(false)}
          >
            Trip Control
          </Link>
          <Link 
            to="/trip-history" 
            className={`nav-link ${isActive('/trip-history') ? 'active' : ''}`}
            onClick={() => setIsMenuOpen(false)}
          >
            Trip History
          </Link>
          <Link 
            to="/profile" 
            className={`nav-link ${isActive('/profile') ? 'active' : ''}`}
            onClick={() => setIsMenuOpen(false)}
          >
            Profile
          </Link>
        </nav>

        <div className="header-right">
          <div className="user-menu">
            <button className="user-button" onClick={toggleMenu}>
              <FaUser size={16} />
              <span>{driver?.name || 'Driver'}</span>
              {isMenuOpen ? <FaTimes size={16} /> : <FaBars size={16} />}
            </button>
            
            {isMenuOpen && (
              <div className="user-dropdown">
                <div className="user-info">
                  <strong>{driver?.name}</strong>
                  <span>Bus {driver?.bus_number}</span>
                </div>
                <button className="dropdown-item" onClick={handleLogout}>
                  <FaSignOutAlt size={14} />
                  Logout
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header; 