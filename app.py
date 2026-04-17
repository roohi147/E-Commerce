from flask import Flask, request, jsonify
import uuid
import datetime

app = Flask(__name__)

# --- Real-World Inventory Data ---
# Pre-stored items across different categories
inventory = {
    "PRD-001": {"name": "Wireless Mechanical Keyboard", "stock": 25, "price": 89.99},
    "PRD-002": {"name": "Ergonomic Gaming Mouse", "stock": 40, "price": 45.50},
    "PRD-003": {"name": "32-inch 4K Monitor", "stock": 10, "price": 349.99},
    "PRD-004": {"name": "USB-C Hub Adapter", "stock": 100, "price": 29.00},
    "PRD-005": {"name": "Noise Cancelling Headphones", "stock": 15, "price": 199.99},
    "PRD-006": {"name": "Laptop Cooling Pad", "stock": 0, "price": 35.00}  # Out of stock item
}

orders = {}

@app.route('/health', methods=['GET'])
def health_check():
    """Service status for Kubernetes probes"""
    return jsonify({"status": "active", "server_time": datetime.datetime.now().isoformat()}), 200
@app.route('/inventory', methods=['GET'])
def get_inventory():
    """Returns all products and current stock levels"""
    return jsonify({
        "timestamp": datetime.datetime.now().isoformat(),
        "inventory_count": len(inventory),
        "items": inventory
    }), 200