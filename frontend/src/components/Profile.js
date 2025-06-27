import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { FaUser, FaPhone, FaIdCard, FaBus, FaEdit, FaSave, FaTimes } from 'react-icons/fa';
import './Profile.css';

const Profile = () => {
  const { driver, updateProfile } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    name: driver?.name || '',
    phone: driver?.phone || '',
    license_number: driver?.license_number || '',
    bus_number: driver?.bus_number || ''
  });

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSave = async () => {
    setLoading(true);
    const success = await updateProfile(formData);
    if (success) {
      setIsEditing(false);
    }
    setLoading(false);
  };

  const handleCancel = () => {
    setFormData({
      name: driver?.name || '',
      phone: driver?.phone || '',
      license_number: driver?.license_number || '',
      bus_number: driver?.bus_number || ''
    });
    setIsEditing(false);
  };

  if (!driver) {
    return (
      <div className="profile-loading">
        <div className="spinner"></div>
        <p>Loading profile...</p>
      </div>
    );
  }

  return (
    <div className="profile">
      <div className="profile-header">
        <h1>Driver Profile</h1>
        <p>Manage your account information</p>
      </div>

      <div className="profile-content">
        {/* Profile Card */}
        <div className="card profile-card">
          <div className="profile-avatar">
            <FaUser size={48} />
          </div>
          
          <div className="profile-info">
            {isEditing ? (
              <form className="profile-form">
                <div className="form-group">
                  <label className="form-label">
                    <FaUser /> Full Name
                  </label>
                  <input
                    type="text"
                    name="name"
                    className="form-input"
                    value={formData.name}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">
                    <FaPhone /> Phone Number
                  </label>
                  <input
                    type="tel"
                    name="phone"
                    className="form-input"
                    value={formData.phone}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">
                    <FaIdCard /> License Number
                  </label>
                  <input
                    type="text"
                    name="license_number"
                    className="form-input"
                    value={formData.license_number}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">
                    <FaBus /> Bus Number
                  </label>
                  <input
                    type="text"
                    name="bus_number"
                    className="form-input"
                    value={formData.bus_number}
                    onChange={handleInputChange}
                    required
                  />
                </div>

                <div className="profile-actions">
                  <button
                    type="button"
                    className="btn btn-success"
                    onClick={handleSave}
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <div className="spinner-small"></div>
                        Saving...
                      </>
                    ) : (
                      <>
                        <FaSave /> Save Changes
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={handleCancel}
                    disabled={loading}
                  >
                    <FaTimes /> Cancel
                  </button>
                </div>
              </form>
            ) : (
              <>
                <div className="profile-details">
                  <div className="detail-item">
                    <FaUser className="detail-icon" />
                    <div>
                      <label>Full Name</label>
                      <p>{driver.name}</p>
                    </div>
                  </div>

                  <div className="detail-item">
                    <FaPhone className="detail-icon" />
                    <div>
                      <label>Phone Number</label>
                      <p>{driver.phone}</p>
                    </div>
                  </div>

                  <div className="detail-item">
                    <FaIdCard className="detail-icon" />
                    <div>
                      <label>License Number</label>
                      <p>{driver.license_number}</p>
                    </div>
                  </div>

                  <div className="detail-item">
                    <FaBus className="detail-icon" />
                    <div>
                      <label>Bus Number</label>
                      <p>{driver.bus_number}</p>
                    </div>
                  </div>

                  <div className="detail-item">
                    <div>
                      <label>Account Status</label>
                      <p className="status-active">Active</p>
                    </div>
                  </div>

                  <div className="detail-item">
                    <div>
                      <label>Member Since</label>
                      <p>{new Date(driver.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                </div>

                <button
                  className="btn btn-primary edit-btn"
                  onClick={() => setIsEditing(true)}
                >
                  <FaEdit /> Edit Profile
                </button>
              </>
            )}
          </div>
        </div>

        {/* Account Information */}
        <div className="card">
          <h2>Account Information</h2>
          <div className="account-info">
            <div className="info-item">
              <h4>Account Type</h4>
              <p>Bus Driver</p>
            </div>
            
            <div className="info-item">
              <h4>Permissions</h4>
              <ul>
                <li>Start and end trips</li>
                <li>Share location with parents</li>
                <li>View trip history</li>
                <li>Update profile information</li>
              </ul>
            </div>
            
            <div className="info-item">
              <h4>Security</h4>
              <p>Your account is secured with JWT authentication and password hashing.</p>
            </div>
          </div>
        </div>

        {/* Support Information */}
        <div className="card">
          <h2>Support & Contact</h2>
          <div className="support-info">
            <div className="support-item">
              <h4>Technical Support</h4>
              <p>For technical issues with the app, contact your administrator.</p>
            </div>
            
            <div className="support-item">
              <h4>Emergency Contact</h4>
              <p>In case of emergencies during trips, contact the school administration immediately.</p>
            </div>
            
            <div className="support-item">
              <h4>App Version</h4>
              <p>Bus Tracker Driver App v1.0.0</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Profile; 