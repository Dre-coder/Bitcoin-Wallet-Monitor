/**
 * Configure API base URL
 * This is loaded before app.js
 */

// Get API base URL from environment or use default
window.API_BASE_URL = window.API_BASE_URL || 'http://localhost:8000';

console.log('API Base URL:', window.API_BASE_URL);
