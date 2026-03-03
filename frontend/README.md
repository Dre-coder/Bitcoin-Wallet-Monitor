# Bitcoin Wallet Monitor - Frontend

Modern web-based UI for the Bitcoin Wallet Monitor API with fraud detection alerts.

## Architecture Overview

### Folder Structure

```
frontend/
├── index.html              # Main HTML page
├── css/
│   └── style.css          # Stylesheet (responsive design)
├── js/
│   ├── config.js          # API configuration
│   ├── api-client.js      # API client class
│   └── app.js             # Main application logic
├── .env.example           # Environment variable template
└── README.md              # This file
```

### Technology Stack

- **HTML5** - Semantic markup
- **CSS3** - Responsive design (mobile-first)
- **Vanilla JavaScript** (No frameworks)
  - Modern ES6+ syntax
  - Async/await for API calls
  - Fetch API for HTTP requests

### Why No Framework?

- **Lightweight** - Single HTML file loads fast
- **No build step** - Serve directly from static hosting
- **No dependencies** - No npm, no breaking changes
- **Easy deployment** - Works anywhere (S3, Netlify, GitHub Pages)
- **Simple maintenance** - Pure JS, easy to understand

## Installation & Setup

### Option 1: Python HTTP Server (Development)

```bash
cd frontend

# Python 3+
python -m http.server 5500

# Then visit: http://localhost:5500
```

### Option 2: Live Server (VS Code Extension)

1. Install "Live Server" extension
2. Right-click `index.html`
3. Select "Open with Live Server"

### Option 3: Any Static Web Server

```bash
# Node.js http-server
npx http-server

# Using PHP
php -S localhost:8080

# Using Ruby
python -m SimpleHTTPServer 8000
```

## Configuration

### Set API Base URL

The frontend needs to know where your backend is running.

#### Method 1: Environment Variable (Recommended)

Create a `.env` file (or `.env.local`):

```
API_BASE_URL=http://localhost:8000
```

Then inject into index.html:
```html
<script>
  window.API_BASE_URL = '${API_BASE_URL}';
</script>
```

#### Method 2: In index.html

Edit `js/config.js`:

```javascript
window.API_BASE_URL = 'http://your-backend-url:8000';
```

#### Method 3: Query Parameter

```
http://localhost:5500?api=http://your-backend:8000
```

Then in `js/config.js`:

```javascript
const params = new URLSearchParams(window.location.search);
window.API_BASE_URL = params.get('api') || 'http://localhost:8000';
```

## File Structure Explanation

### index.html
- **Purpose**: Single-page application shell
- **Contains**: Page layout, form elements, result containers
- **Loads**: CSS and JavaScript in correct order (config → api-client → app)

### css/style.css
- **Purpose**: All styling (no external CSS libraries)
- **Features**:
  - CSS Grid for layout
  - CSS Variables for theming
  - Responsive design (mobile-first)
  - Animated transitions
  - Dark theme with bitcoin orange accent

### js/config.js
- **Purpose**: Initialize API base URL
- **Loads first**: Before API client and app
- **Sets**: `window.API_BASE_URL`

### js/api-client.js
- **Purpose**: HTTP client for backend API
- **Provides Class**: `ApiClient`
- **Methods**:
  - `getHealth()` - Health check
  - `getConfig()` - App configuration
  - `createWallet(label)` - Create wallet
  - `getWalletTransactions(walletId)` - Fetch transactions
  - `getWalletAlerts(walletId)` - Fetch fraud alerts
- **Error Handling**: Consistent error format

### js/app.js
- **Purpose**: Main application logic
- **Initializes**: API client, event listeners
- **Handles**: User interactions, API calls, UI updates
- **Functions**:
  - `initializeApp()` - Setup
  - `handleCreateWallet()` - Create wallet
  - `handleGetTransactions()` - Fetch & display transactions
  - `handleGetAlerts()` - Fetch & display alerts
  - `displayTransactions()` - Render transaction list
  - `displayAlerts()` - Render alerts list
  - `showSuccess/Error/Warning()` - Display notifications

## Features

### 1. Wallet Management
- Create new wallets with labels
- Enter existing wallet IDs
- Clear form validation

### 2. Transaction History
- Fetch and display transaction list
- Shows: amount, type, status, date, address, confirmations
- Color-coded status badges (confirmed, pending, failed)
- Color-coded transaction type (inbound/outbound)

### 3. Fraud Alerts
- Real-time fraud detection display
- Multiple alert types:
  - High-frequency transactions
  - Large transactions
  - Repeated failed transactions
- Color-coded severity (HIGH/MEDIUM/LOW)
- Related transactions listed

### 4. Application Info
- Display configuration from backend
- Transaction threshold settings
- Rate limit information
- Links to API documentation

### 5. Notifications
- Auto-dismissing notifications (5 sec)
- Color-coded: success, error, warning, info
- Slide-in animation

## API Integration

### Request Format
```javascript
const apiClient = new ApiClient('http://localhost:8000');
const wallets = await apiClient.createWallet('My Wallet');
```

### Response Format
```json
{
  "wallet_id": "wallet_123",
  "address": "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
  "created_at": "2026-01-23T10:30:00Z"
}
```

### Error Handling
```javascript
try {
  const data = await apiClient.getWalletTransactions(walletId);
} catch (error) {
  console.error(error);
  showError(`Failed: ${error.message}`);
}
```

## Styling & UI

### Theme Colors

```css
--primary-color: #f7931a      /* Bitcoin orange */
--secondary-color: #1a1a2e    /* Dark blue */
--success-color: #27ae60      /* Green */
--warning-color: #e74c3c      /* Red */
--info-color: #3498db         /* Blue */
```

### Responsive Breakpoints

- **Desktop**: 1200px max-width, 2-column grid
- **Tablet**: Stacked layout
- **Mobile**: Full-width, single column

### Accessibility

- Semantic HTML (`<header>`, `<main>`, `<article>`)
- Focus states on interactive elements
- Color contrast (WCAG AA compliant)
- Alt text for icons

## Deployment Options

### 1. GitHub Pages (Free)

```bash
# Push to gh-pages branch
git subtree push --prefix frontend origin gh-pages

# Visit: https://your-username.github.io/your-repo
```

### 2. Netlify (Free)

```bash
# Connect GitHub repo
# Set deploy directory to 'frontend'
# Automatic deploys on push
```

### 3. Vercel (Free)

```bash
# Connect GitHub repo
# Set root directory to 'frontend'
# Automatic deploys on push
```

### 4. AWS S3 + CloudFront

```bash
# Upload frontend to S3
aws s3 sync frontend/ s3://your-bucket/

# Create CloudFront distribution
# Point to S3 bucket
```

### 5. Traditional Server

```bash
# Copy files to web server
scp -r frontend/* user@host:/var/www/html/

# Or use rsync
rsync -avz frontend/ user@host:/var/www/html/
```

### 6. Docker

```dockerfile
FROM nginx:alpine
COPY frontend/ /usr/share/nginx/html/
EXPOSE 80
```

```bash
docker build -t bitcoin-wallet-frontend .
docker run -p 80:80 bitcoin-wallet-frontend
```

## Environment Configuration for Different Stages

### Development
```
API_BASE_URL=http://localhost:8000
```

### Staging
```
API_BASE_URL=https://staging-api.example.com
```

### Production
```
API_BASE_URL=https://api.example.com
```

## CORS Handling

The backend must include your frontend origin in CORS_ORIGINS:

```env
CORS_ORIGINS=http://localhost:5500,https://your-domain.com
```

Without proper CORS configuration, API requests will fail.

## Performance Optimization

### Current Optimizations

✓ **No frameworks** - Lighter than React/Vue
✓ **Vanilla CSS** - No CSS-in-JS overhead
✓ **Single HTML file** - One HTTP request
✓ **Async operations** - Non-blocking API calls
✓ **Event delegation** - Efficient event handling

### Further Optimization

1. **Minify CSS/JS** - Reduce file size
2. **Service Worker** - Offline support
3. **Lazy loading** - Load images on demand
4. **Compression** - gzip on server
5. **CDN** - Distribute globally

## Browser Support

- Chrome/Chromium 60+
- Firefox 55+
- Safari 12+
- Edge 79+
- Mobile browsers (iOS Safari, Chrome Mobile)

**Not supported**: Internet Explorer (use Edge)

## Development Workflow

### 1. Local Development
```bash
cd frontend
python -m http.server 5500
# Edit files, browser auto-reloads with Live Server
```

### 2. Testing
```bash
# Open browser DevTools (F12)
# Check Console for errors
# Test API calls in Network tab
```

### 3. Debugging
- Check `console.log()` statements
- Use browser DevTools debugger
- Check API responses in Network tab
- Inspect HTML/CSS in Elements tab

### 4. Building for Production

For static hosting, just upload the files. No build step needed!

### 5. Optimization
```bash
# Minify CSS
npx cssnano frontend/css/style.css

# Minify JS
npx terser frontend/js/*.js --compress --mangle
```

## Troubleshooting

### "Failed to connect to API"
1. Check backend is running on configured URL
2. Check CORS_ORIGINS in backend `.env`
3. Check network tab for 404/500 errors
4. Check browser console for CORS errors

### "API_BASE_URL is undefined"
1. Ensure `config.js` loads before `app.js`
2. Check script order in `index.html`
3. Check `config.js` sets `window.API_BASE_URL`

### Notifications not appearing
1. Check `#notifications` element exists
2. Check CSS for `.notification` class
3. Check JavaScript console for errors

### Styling looks broken
1. Clear browser cache (Ctrl+Shift+Del)
2. Hard refresh (Ctrl+Shift+R)
3. Check CSS file loaded (Network tab)
4. Check for CSS syntax errors (DevTools)

## Security Considerations

✓ **No sensitive data stored locally**
✓ **API calls use HTTPS in production**
✓ **User input validated before API calls**
✓ **Error messages don't expose internals**
✓ **CORS configured properly**
✓ **No eval() or innerHTML with user data**

## Browser DevTools Tips

### Check API Configuration
```javascript
// In console
console.log(window.API_BASE_URL)
```

### Test API Client
```javascript
// In console
const client = new ApiClient();
client.getHealth().then(console.log)
```

### Watch Network Requests
1. Open DevTools (F12)
2. Go to Network tab
3. Perform action in app
4. Click request to see details

## Further Reading

- **MDN Web Docs**: https://developer.mozilla.org
- **Fetch API**: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API
- **CSS Grid**: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Grid_Layout
- **Async/Await**: https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Asynchronous

## License

Proprietary - Bitcoin Wallet Monitor
