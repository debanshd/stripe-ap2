# Minimalistic Frontend Plan for AP2 + Stripe Integration

This frontend plan creates a clean, minimalistic web interface that works seamlessly with the FastAPI backend from the main project plan.

## **Overview**

The minimalistic UI replaces the Python shopping agent script with a simple web interface. Users can browse products and initiate purchases through a clean, modern web page that communicates with the FastAPI backend using the AP2 protocol.

### **Frontend Architecture**

- **Static HTML/CSS/JavaScript** - No complex frameworks
- **AP2 Protocol Integration** - Direct communication with FastAPI backend
- **Stripe Checkout Integration** - Seamless payment processing
- **Responsive Design** - Works on desktop and mobile

## **Project Structure Addition**

Add these files to your existing project:

```
stripe-ap2/
├── static/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── src/merchant_agent/
│   ├── main.py (updated to serve static files)
│   └── ... (existing backend files)
└── ... (existing project files)
```

## **Implementation Plan**

### **Phase 1: Update FastAPI Backend for Static File Serving**

#### **1. Update `src/merchant_agent/main.py`**

Add static file serving to your existing FastAPI app:

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
import os
from pathlib import Path

from .routers import router
from .services import StripeService

load_dotenv()

app = FastAPI(
    title="AP2 + Stripe Merchant Agent",
    description="Agent-to-Agent E-commerce with Stripe Integration",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
static_dir = Path(__file__).parent.parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Dependency injection
def get_stripe_service() -> StripeService:
    return StripeService(api_key=os.getenv("STRIPE_SECRET_KEY"))

# Include routers
app.include_router(router, prefix="/api/v1", dependencies=[Depends(get_stripe_service)])

# Serve the main page
@app.get("/")
async def read_index():
    """Serve the main shopping page."""
    static_dir = Path(__file__).parent.parent.parent / "static"
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "AP2 + Stripe Merchant Agent API", "version": "0.1.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### **Phase 2: Create Minimalistic Frontend**

#### **1. Create `static/index.html`**

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AP2 Shop - AI-Powered E-commerce</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>AP2 Shop</h1>
            <p>AI-Powered Shopping Experience</p>
        </header>

        <main class="main-content">
            <div class="search-section">
                <div class="search-box">
                    <input type="text" id="search-input" placeholder="What are you looking for?" />
                    <button id="search-button">Search</button>
                </div>
            </div>

            <div class="products-grid" id="products-grid">
                <!-- Products will be loaded dynamically -->
            </div>

            <div class="loading" id="loading" style="display: none;">
                <div class="spinner"></div>
                <p>Processing your request...</p>
            </div>

            <div class="error" id="error" style="display: none;">
                <p>Something went wrong. Please try again.</p>
            </div>
        </main>
    </div>

    <script src="/static/app.js"></script>
</body>
</html>
```

#### **2. Create `static/style.css`**

```css
/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    color: #333;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

/* Header */
.header {
    text-align: center;
    color: white;
    margin-bottom: 40px;
}

.header h1 {
    font-size: 3rem;
    font-weight: 300;
    margin-bottom: 10px;
}

.header p {
    font-size: 1.2rem;
    opacity: 0.9;
}

/* Main content */
.main-content {
    background: white;
    border-radius: 20px;
    padding: 40px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
}

/* Search section */
.search-section {
    margin-bottom: 40px;
}

.search-box {
    display: flex;
    max-width: 600px;
    margin: 0 auto;
    gap: 10px;
}

#search-input {
    flex: 1;
    padding: 15px 20px;
    border: 2px solid #e1e5e9;
    border-radius: 10px;
    font-size: 16px;
    transition: border-color 0.3s ease;
}

#search-input:focus {
    outline: none;
    border-color: #667eea;
}

#search-button {
    padding: 15px 30px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s ease;
}

#search-button:hover {
    transform: translateY(-2px);
}

#search-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

/* Products grid */
.products-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 30px;
    margin-bottom: 40px;
}

.product-card {
    background: #f8f9fa;
    border-radius: 15px;
    padding: 30px;
    text-align: center;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    border: 1px solid #e9ecef;
}

.product-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 30px rgba(0, 0, 0, 0.1);
}

.product-card h3 {
    font-size: 1.5rem;
    margin-bottom: 10px;
    color: #2c3e50;
}

.product-card .price {
    font-size: 2rem;
    font-weight: 700;
    color: #667eea;
    margin-bottom: 15px;
}

.product-card .description {
    color: #6c757d;
    margin-bottom: 20px;
    line-height: 1.5;
}

.buy-button {
    width: 100%;
    padding: 15px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.2s ease;
}

.buy-button:hover {
    transform: translateY(-2px);
}

.buy-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

/* Loading state */
.loading {
    text-align: center;
    padding: 40px;
}

.spinner {
    width: 40px;
    height: 40px;
    border: 4px solid #f3f3f3;
    border-top: 4px solid #667eea;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto 20px;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Error state */
.error {
    text-align: center;
    padding: 40px;
    color: #dc3545;
    background: #f8d7da;
    border-radius: 10px;
    border: 1px solid #f5c6cb;
}

/* Responsive design */
@media (max-width: 768px) {
    .header h1 {
        font-size: 2rem;
    }
    
    .main-content {
        padding: 20px;
    }
    
    .search-box {
        flex-direction: column;
    }
    
    .products-grid {
        grid-template-columns: 1fr;
        gap: 20px;
    }
}
```

#### **3. Create `static/app.js`**

```javascript
// AP2 Shopping Agent - Frontend Implementation
class ShoppingAgent {
    constructor() {
        this.apiBaseUrl = window.location.origin + '/api/v1';
        this.currentProducts = [];
        this.initializeEventListeners();
        this.loadDefaultProducts();
    }

    initializeEventListeners() {
        // Search functionality
        const searchButton = document.getElementById('search-button');
        const searchInput = document.getElementById('search-input');
        
        searchButton.addEventListener('click', () => this.handleSearch());
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.handleSearch();
            }
        });
    }

    async loadDefaultProducts() {
        try {
            this.showLoading();
            const products = await this.searchProducts('');
            this.displayProducts(products);
        } catch (error) {
            this.showError('Failed to load products');
        } finally {
            this.hideLoading();
        }
    }

    async handleSearch() {
        const searchInput = document.getElementById('search-input');
        const searchButton = document.getElementById('search-button');
        const query = searchInput.value.trim();

        if (!query) {
            this.loadDefaultProducts();
            return;
        }

        try {
            this.showLoading();
            searchButton.disabled = true;
            searchButton.textContent = 'Searching...';

            const products = await this.searchProducts(query);
            this.displayProducts(products);

        } catch (error) {
            this.showError('Search failed. Please try again.');
        } finally {
            this.hideLoading();
            searchButton.disabled = false;
            searchButton.textContent = 'Search';
        }
    }

    async searchProducts(query) {
        // Create AP2 ProductSearchRequest message
        const message = {
            message_type: "ProductSearchRequest",
            message_id: `search_${Date.now()}`,
            timestamp: new Date().toISOString(),
            data: {
                query: query,
                max_price_cents: null,
                filters: {}
            }
        };

        const response = await fetch(`${this.apiBaseUrl}/merchant`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(message)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json();
        return result.data.products || [];
    }

    displayProducts(products) {
        const productsGrid = document.getElementById('products-grid');
        
        if (products.length === 0) {
            productsGrid.innerHTML = `
                <div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: #6c757d;">
                    <h3>No products found</h3>
                    <p>Try a different search term or browse our available products.</p>
                </div>
            `;
            return;
        }

        this.currentProducts = products;
        productsGrid.innerHTML = products.map(product => `
            <div class="product-card">
                <h3>${product.name}</h3>
                <div class="price">$${(product.price_cents / 100).toFixed(2)}</div>
                <div class="description">${product.description || 'No description available'}</div>
                <button class="buy-button" onclick="shoppingAgent.buyProduct('${product.id}')">
                    Buy Now
                </button>
            </div>
        `).join('');
    }

    async buyProduct(productId) {
        try {
            // Find the product to get its details
            const product = this.currentProducts.find(p => p.id === productId);
            if (!product) {
                throw new Error('Product not found');
            }

            // Update button state
            const buyButton = event.target;
            buyButton.disabled = true;
            buyButton.textContent = 'Processing...';

            // Create AP2 InitiatePurchaseRequest message
            const message = {
                message_type: "InitiatePurchaseRequest",
                message_id: `purchase_${Date.now()}`,
                timestamp: new Date().toISOString(),
                data: {
                    product_id: productId,
                    quantity: 1,
                    customer_info: {
                        email: "customer@example.com"
                    }
                }
            };

            const response = await fetch(`${this.apiBaseUrl}/merchant`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(message)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            const checkoutUrl = result.data.checkout_url;

            if (checkoutUrl) {
                // Redirect to Stripe Checkout
                window.location.href = checkoutUrl;
            } else {
                throw new Error('No checkout URL received');
            }

        } catch (error) {
            console.error('Purchase failed:', error);
            
            // Reset button state
            const buyButton = event.target;
            buyButton.disabled = false;
            buyButton.textContent = 'Buy Now';
            
            // Show error to user
            alert('Purchase failed. Please try again.');
        }
    }

    showLoading() {
        document.getElementById('loading').style.display = 'block';
        document.getElementById('error').style.display = 'none';
    }

    hideLoading() {
        document.getElementById('loading').style.display = 'none';
    }

    showError(message) {
        const errorDiv = document.getElementById('error');
        errorDiv.querySelector('p').textContent = message;
        errorDiv.style.display = 'block';
        document.getElementById('loading').style.display = 'none';
    }
}

// Initialize the shopping agent when the page loads
let shoppingAgent;
document.addEventListener('DOMContentLoaded', () => {
    shoppingAgent = new ShoppingAgent();
});
```

## **Usage Instructions**

### **1. Development Setup**

```bash
# Start the FastAPI server with static file serving
uvicorn src.merchant_agent.main:app --reload --port 8000

# Visit http://localhost:8000 to see the minimalistic shop
```

### **2. Production Deployment**

The static files will be automatically served by FastAPI when deployed to Google Cloud Run. No additional configuration needed.

### **3. Features**

- **🔍 Smart Search**: Natural language product search using AP2 protocol
- **💳 One-Click Purchase**: Direct integration with Stripe Checkout
- **📱 Responsive Design**: Works perfectly on desktop and mobile
- **⚡ Fast Loading**: Minimal JavaScript, optimized for performance
- **🎨 Modern UI**: Clean, gradient-based design with smooth animations

### **4. AP2 Protocol Integration**

The frontend seamlessly communicates with the FastAPI backend using the exact same AP2 message format:

- **ProductSearchRequest**: For searching products
- **InitiatePurchaseRequest**: For starting purchases
- **Stripe Checkout**: Automatic redirect to secure payment processing

This creates a complete end-to-end solution where users can search and buy products through a beautiful, minimalistic web interface while the backend handles all the complex AP2 protocol communication and Stripe integration.