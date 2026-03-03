/**
 * API Client for Bitcoin Wallet Monitor
 * Handles all HTTP requests to the backend API
 */

class ApiClient {
    constructor(baseURL = null) {
        // Get BASE_URL from environment variables or use default
        this.baseURL = baseURL || window.API_BASE_URL || 'http://localhost:8000';

        // Remove trailing slash if present
        if (this.baseURL.endsWith('/')) {
            this.baseURL = this.baseURL.slice(0, -1);
        }
    }

    /**
     * Make a generic HTTP request
     * @param {string} path - API endpoint path
     * @param {string} method - HTTP method (GET, POST, etc.)
     * @param {object} body - Request body for POST/PUT requests
     * @returns {Promise<object>} Parsed JSON response
     */
    async request(path, method = 'GET', body = null) {
        const url = `${this.baseURL}${path}`;

        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
        };

        if (body) {
            options.body = JSON.stringify(body);
        }

        try {
            const response = await fetch(url, options);

            // Handle response
            if (!response.ok) {
                const error = await response.json().catch(() => ({}));
                throw {
                    status: response.status,
                    message: error.message || `HTTP ${response.status}`,
                    error: error,
                };
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error: ${path}`, error);
            throw error;
        }
    }

    /**
     * Health check
     * @returns {Promise<object>} Health status
     */
    async getHealth() {
        return this.request('/health', 'GET');
    }

    /**
     * Get application configuration
     * @returns {Promise<object>} App configuration
     */
    async getConfig() {
        return this.request('/config', 'GET');
    }

    /**
     * Create a new wallet
     * @param {string} label - Optional wallet label
     * @returns {Promise<object>} Created wallet with ID and address
     */
    async createWallet(label = null) {
        const body = {};
        if (label) {
            body.label = label;
        }
        return this.request('/wallet/create', 'POST', body);
    }

    /**
     * Get transactions for a wallet
     * @param {string} walletId - Wallet ID
     * @param {number} limit - Number of transactions to fetch
     * @returns {Promise<object>} Transaction list
     */
    async getWalletTransactions(walletId, limit = 50) {
        return this.request(`/wallet/${walletId}/transactions?limit=${limit}`, 'GET');
    }

    /**
     * Get fraud alerts for a wallet
     * @param {string} walletId - Wallet ID
     * @returns {Promise<Array>} List of fraud alerts
     */
    async getWalletAlerts(walletId) {
        return this.request(`/wallet/${walletId}/alerts`, 'GET');
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ApiClient;
}
