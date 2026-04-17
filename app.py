from flask import Flask, request, jsonify, render_template_string
import uuid
import datetime

app = Flask(__name__)

inventory = {
    "PRD-001": {"name": "Wireless Mechanical Keyboard", "stock": 25, "price": 89.99, "img": "⌨️"},
    "PRD-002": {"name": "Ergonomic Gaming Mouse", "stock": 40, "price": 45.50, "img": "🖱️"},
    "PRD-003": {"name": "32-inch 4K Monitor", "stock": 10, "price": 349.99, "img": "🖥️"},
    "PRD-004": {"name": "USB-C Hub Adapter", "stock": 100, "price": 29.00, "img": "🔌"},
    "PRD-005": {"name": "Noise Cancelling Headphones", "stock": 15, "price": 199.99, "img": "🎧"},
    "PRD-006": {"name": "Laptop Cooling Pad", "stock": 0, "price": 35.00, "img": "❄️"}
}
orders = {}

# --- Extraordinary HTML Dashboard ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NexGen Inventory | Dashboard</title>
    <script src="https://tailwindcss.com"></script>
    <link href="https://googleapis.com" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; background: radial-gradient(circle at top left, #1e293b, #0f172a); min-height: 100vh; color: white; }
        .glass { background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 24px; }
        .card-hover:hover { transform: translateY(-5px); transition: all 0.3s ease; box-shadow: 0 20px 40px rgba(0,0,0,0.4); }
        .status-pill { padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; }
        .glow { box-shadow: 0 0 20px rgba(56, 189, 248, 0.4); }
    </style>
</head>
<body class="p-8">
    <div class="max-w-6xl mx-auto">
        <!-- Header -->
        <div class="flex justify-between items-center mb-12">
            <div>
                <h1 class="text-4xl font-bold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">NexGen Systems</h1>
                <p class="text-slate-400 mt-2">Real-time Inventory & Order Control</p>
            </div>
            <div class="glass px-6 py-3 flex items-center gap-4">
                <div class="w-3 h-3 bg-emerald-500 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium">System Active</span>
            </div>
        </div>

        <!-- Inventory Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {% for id, item in inventory.items() %}
            <div class="glass p-6 card-hover">
                <div class="flex justify-between mb-4">
                    <span class="text-3xl">{{ item.img }}</span>
                    <span class="text-xs text-slate-500 font-mono">{{ id }}</span>
                </div>
                <h3 class="text-xl font-semibold mb-1">{{ item.name }}</h3>
                <p class="text-2xl font-bold text-blue-400 mb-4">${{ item.price }}</p>
                
                <div class="flex justify-between items-center">
                    <span class="text-sm text-slate-400">Stock Available</span>
                    <span class="status-pill {% if item.stock > 0 %}bg-emerald-500/20 text-emerald-400{% else %}bg-red-500/20 text-red-400{% endif %}">
                        {{ item.stock }} units
                    </span>
                </div>
                
                <button onclick="placeOrder('{{ id }}')" class="w-full mt-6 py-3 bg-blue-600 hover:bg-blue-500 rounded-xl font-semibold transition-colors glow">
                    Quick Purchase
                </button>
            </div>
            {% endfor %}
        </div>
    </div>

    <script>
        async function placeOrder(id) {
            const response = await fetch('/order', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ product_id: id, quantity: 1 })
            });
            const data = await response.json();
            if (response.ok) {
                alert('Order Successful! Order ID: ' + data.order_id);
                location.reload();
            } else {
                alert('Error: ' + data.error);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    return render_template_string(HTML_TEMPLATE, inventory=inventory)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "active", "server_time": datetime.datetime.now().isoformat()}), 200

@app.route('/inventory', methods=['GET'])
def get_inventory():
    return jsonify({"items": inventory}), 200

@app.route('/order', methods=['POST'])
def process_order():
    data = request.json
    product_id = data.get("product_id")
    quantity = data.get("quantity", 0)

    if product_id not in inventory:
        return jsonify({"error": "Invalid Product ID"}), 404

    product = inventory[product_id]
    if product["stock"] < quantity:
        return jsonify({"error": "Insufficient stock"}), 400

    product["stock"] -= quantity
    order_id = str(uuid.uuid4())[:8]
    order_details = {"order_id": order_id, "status": "Confirmed"}
    orders[order_id] = order_details
    return jsonify(order_details), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
