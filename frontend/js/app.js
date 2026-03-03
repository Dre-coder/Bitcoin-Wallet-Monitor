/**
 * Main application logic
 * Handles UI interactions and API calls
 */

// Initialize API client
const apiClient = new ApiClient();

// UI state
const uiState = {
    currentWalletId: null,
    loading: false,
};

/**
 * Initialize the application
 */
async function initializeApp() {
    console.log('Initializing Bitcoin Wallet Monitor...');

    try {
        // Check API health
        const health = await apiClient.getHealth();
        console.log('API Status:', health);

        // Get app configuration
        const config = await apiClient.getConfig();
        console.log('App Config:', config);

        // Update UI with config
        updateConfigUI(config);
    } catch (error) {
        console.error('Failed to initialize app:', error);
        showError('Failed to connect to API. Please ensure the backend is running.');
    }

    // Attach event listeners
    attachEventListeners();
}

/**
 * Attach event listeners to DOM elements
 */
function attachEventListeners() {
    const createWalletBtn = document.getElementById('createWalletBtn');
    const createWalletForm = document.getElementById('createWalletForm');
    const walletLabelInput = document.getElementById('walletLabel');
    const submitWalletBtn = document.getElementById('submitWalletBtn');
    const cancelWalletBtn = document.getElementById('cancelWalletBtn');
    const walletIdInput = document.getElementById('walletId');
    const getTransactionsBtn = document.getElementById('getTransactionsBtn');
    const getAlertsBtn = document.getElementById('getAlertsBtn');

    if (createWalletBtn) {
        createWalletBtn.addEventListener('click', () => {
            createWalletForm.style.display = 'block';
            walletLabelInput.focus();
        });
    }

    if (submitWalletBtn) {
        submitWalletBtn.addEventListener('click', handleCreateWallet);
    }

    if (cancelWalletBtn) {
        cancelWalletBtn.addEventListener('click', () => {
            createWalletForm.style.display = 'none';
            walletLabelInput.value = '';
        });
    }

    if (getTransactionsBtn) {
        getTransactionsBtn.addEventListener('click', () => {
            const walletId = walletIdInput.value.trim();
            if (!walletId) {
                showError('Please enter a wallet ID');
                return;
            }
            handleGetTransactions(walletId);
        });
    }

    if (getAlertsBtn) {
        getAlertsBtn.addEventListener('click', () => {
            const walletId = walletIdInput.value.trim();
            if (!walletId) {
                showError('Please enter a wallet ID');
                return;
            }
            handleGetAlerts(walletId);
        });
    }
}

/**
 * Handle wallet creation
 */
async function handleCreateWallet() {
    const label = document.getElementById('walletLabel').value.trim();

    if (!label) {
        showError('Please enter a wallet label');
        return;
    }

    setLoading(true);

    try {
        const response = await apiClient.createWallet(label);

        document.getElementById('walletId').value = response.wallet_id;
        uiState.currentWalletId = response.wallet_id;

        showSuccess(`Wallet created successfully!`);
        console.log('Wallet created:', response);

        // Close form and clear input
        document.getElementById('createWalletForm').style.display = 'none';
        document.getElementById('walletLabel').value = '';
    } catch (error) {
        showError(`Failed to create wallet: ${error.message}`);
    } finally {
        setLoading(false);
    }
}

/**
 * Handle fetching transactions
 */
async function handleGetTransactions(walletId) {
    setLoading(true);

    try {
        const response = await apiClient.getWalletTransactions(walletId);
        displayTransactions(response);
        showSuccess(`Fetched ${response.total_count} transactions`);
    } catch (error) {
        showError(`Failed to fetch transactions: ${error.message}`);
        console.error(error);
    } finally {
        setLoading(false);
    }
}

/**
 * Handle fetching fraud alerts
 */
async function handleGetAlerts(walletId) {
    setLoading(true);

    try {
        const response = await apiClient.getWalletAlerts(walletId);
        displayAlerts(response);

        if (response.length === 0) {
            showSuccess('No fraud alerts detected');
        } else {
            showWarning(`Found ${response.length} fraud alert(s)`);
        }
    } catch (error) {
        showError(`Failed to fetch alerts: ${error.message}`);
        console.error(error);
    } finally {
        setLoading(false);
    }
}

/**
 * Display transactions in the UI
 */
function displayTransactions(data) {
    const container = document.getElementById('transactionsContainer');

    if (!data.transactions || data.transactions.length === 0) {
        container.innerHTML = '<p class="empty-message">No transactions found</p>';
        return;
    }

    let html = `<h3>Transactions (${data.total_count} total)</h3><div class="transactions-list">`;

    data.transactions.forEach(tx => {
        const timestamp = new Date(tx.timestamp).toLocaleString();
        html += `
      <div class="transaction-item">
        <div class="transaction-header">
          <span class="tx-type ${tx.transaction_type}">${tx.transaction_type.toUpperCase()}</span>
          <span class="tx-status ${tx.status}">${tx.status.toUpperCase()}</span>
        </div>
        <div class="transaction-details">
          <p><strong>Amount:</strong> ${tx.amount} BTC</p>
          <p><strong>ID:</strong> ${tx.transaction_id}</p>
          <p><strong>Address:</strong> ${tx.address}</p>
          <p><strong>Time:</strong> ${timestamp}</p>
          <p><strong>Confirmations:</strong> ${tx.confirmations}</p>
          ${tx.fee ? `<p><strong>Fee:</strong> ${tx.fee} BTC</p>` : ''}
        </div>
      </div>
    `;
    });

    html += '</div>';
    container.innerHTML = html;
}

/**
 * Display fraud alerts in the UI
 */
function displayAlerts(alerts) {
    const container = document.getElementById('alertsContainer');

    if (!alerts || alerts.length === 0) {
        container.innerHTML = '<p class="empty-message">No fraud alerts</p>';
        return;
    }

    let html = `<h3>Fraud Alerts (${alerts.length})</h3><div class="alerts-list">`;

    alerts.forEach(alert => {
        const timestamp = new Date(alert.triggered_at).toLocaleString();
        html += `
      <div class="alert-item severity-${alert.severity.toLowerCase()}">
        <div class="alert-header">
          <h4>${alert.alert_type}</h4>
          <span class="severity-badge ${alert.severity.toLowerCase()}">${alert.severity}</span>
        </div>
        <div class="alert-details">
          <p><strong>Message:</strong> ${alert.message}</p>
          <p><strong>Alert ID:</strong> ${alert.alert_id}</p>
          <p><strong>Time:</strong> ${timestamp}</p>
          ${alert.related_transactions.length > 0 ? `
            <p><strong>Related Transactions:</strong> ${alert.related_transactions.join(', ')}</p>
          ` : ''}
          ${Object.keys(alert.metadata).length > 0 ? `
            <p><strong>Metadata:</strong> ${JSON.stringify(alert.metadata)}</p>
          ` : ''}
        </div>
      </div>
    `;
    });

    html += '</div>';
    container.innerHTML = html;
}

/**
 * Update UI with application configuration
 */
function updateConfigUI(config) {
    const configContainer = document.getElementById('configInfo');
    if (configContainer) {
        configContainer.innerHTML = `
      <p><strong>App:</strong> ${config.app_name}</p>
      <p><strong>Version:</strong> ${config.version}</p>
      <p><strong>Transaction Threshold:</strong> ${config.transaction_amount_threshold} BTC</p>
      <p><strong>Rate Limit:</strong> ${config.transaction_rate_limit} tx/min</p>
    `;
    }
}

/**
 * Set loading state
 */
function setLoading(isLoading) {
    uiState.loading = isLoading;
    const buttons = document.querySelectorAll('button:not(#cancelWalletBtn)');
    buttons.forEach(btn => {
        btn.disabled = isLoading;
        if (isLoading) {
            btn.textContent = btn.textContent.replace('...', '') + '...';
        }
    });
}

/**
 * Show success message
 */
function showSuccess(message) {
    showNotification(message, 'success');
}

/**
 * Show error message
 */
function showError(message) {
    showNotification(message, 'error');
}

/**
 * Show warning message
 */
function showWarning(message) {
    showNotification(message, 'warning');
}

/**
 * Show notification
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;

    const container = document.getElementById('notifications');
    if (!container) {
        console.error('Notifications container not found');
        return;
    }

    container.appendChild(notification);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', initializeApp);
