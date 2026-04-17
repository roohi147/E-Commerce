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
@app.route('/order', methods=['POST'])
def process_order():
    """Handles stock validation, deduction, and order creation"""
    data = request.json
    product_id = data.get("product_id")
    quantity = data.get("quantity", 0)

    # 1. Validation: Item exists?
    if product_id not in inventory:
        return jsonify({"error": "Invalid Product ID"}), 404

    product = inventory[product_id]

    # 2. Validation: Sufficient stock?
    if product["stock"] < quantity:
        return jsonify({
            "error": "Insufficient stock",
            "requested": quantity,
            "available": product["stock"]
        }), 400

    # 3. Validation: Positive quantity?
    if quantity <= 0:
        return jsonify({"error": "Quantity must be at least 1"}), 400

    # 4. Success Logic: Update Stock
    product["stock"] -= quantity
    
    # 5. Generate Order Record
    order_id = str(uuid.uuid4())[:8] # Short unique ID
    order_details = {
        "order_id": order_id,
        "product_name": product["name"],
        "quantity": quantity,
        "total_cost": round(product["price"] * quantity, 2),
        "status": "Confirmed",
        "date": datetime.datetime.now().isoformat()
    }
    
    orders[order_id] = order_details
    return jsonify(order_details), 201
@app.route('/orders', methods=['GET'])
def get_orders():
    """Retrieves all processed orders"""
    return jsonify({
        "total_orders": len(orders),
        "history": orders
    }), 200

# --- Health Check (Required for K8s) ---
@app.route('/health', methods=['GET'])
def health_check():
    """Service status for Kubernetes probes"""
    return jsonify({
        "status": "active", 
        "server_time": datetime.datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    # host='0.0.0.0' allows access inside Docker/K8s
    app.run(host='0.0.0.0', port=5000)