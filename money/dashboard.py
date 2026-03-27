from flask import Flask, jsonify, render_template_string
import json
import os
from pathlib import Path

app = Flask(__name__)

STATS_FILE = Path("bot_stats.json")
TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Grid Trading Bot Monitor</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #1a1a2e; color: #eee; }
        h1 { color: #00d4ff; }
        .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }
        .stat-box { background: #16213e; padding: 15px; border-radius: 8px; text-align: center; }
        .stat-box .label { font-size: 12px; color: #888; }
        .stat-box .value { font-size: 24px; color: #00d4ff; }
        .profit { color: #00ff88; }
        .loss { color: #ff4444; }
        .orders { background: #16213e; padding: 15px; border-radius: 8px; margin-top: 20px; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
        th { color: #00d4ff; }
        .disclaimer { background: #ff444422; padding: 15px; border-radius: 8px; margin-top: 30px; border: 1px solid #ff4444; }
    </style>
</head>
<body>
    <h1>📊 Grid Trading Bot Monitor</h1>
    {% if stats %}
    <div class="stats">
        <div class="stat-box">
            <div class="label">Total Trades</div>
            <div class="value">{{ stats.total_trades }}</div>
        </div>
        <div class="stat-box">
            <div class="label">Filled Levels</div>
            <div class="value">{{ stats.filled_levels }}</div>
        </div>
        <div class="stat-box">
            <div class="label">Total Profit</div>
            <div class="value {% if stats.total_profit > 0 %}profit{% else %}loss{% endif %}">${{ "%.4f"|format(stats.total_profit) }}</div>
        </div>
        <div class="stat-box">
            <div class="label">Peak Profit</div>
            <div class="value profit">${{ "%.4f"|format(stats.peak_profit) }}</div>
        </div>
    </div>
    <div class="orders">
        <h3>📋 Active Orders</h3>
        {% if stats.orders %}
        <table>
            <tr><th>Level</th><th>Order ID</th></tr>
            {% for level, order_id in stats.orders.items() %}
            <tr><td>{{ level }}</td><td>{{ order_id }}</td></tr>
            {% endfor %}
        </table>
        {% else %}
        <p>No active orders</p>
        {% endif %}
    </div>
    {% else %}
    <p>No stats available - bot may not be running</p>
    {% endif %}
    <div class="disclaimer">
        ⚠️ <strong>DISCLAIMER:</strong> This bot is for educational purposes only. Trading cryptocurrency involves substantial risk. 
        Use at your own risk. Not financial advice.
    </div>
</body>
</html>
"""


@app.route("/")
def index():
    stats = None
    if STATS_FILE.exists():
        try:
            with open(STATS_FILE) as f:
                stats = json.load(f)
        except:
            pass
    return render_template_string(TEMPLATE, stats=stats)


@app.route("/api/stats")
def api_stats():
    if STATS_FILE.exists():
        try:
            with open(STATS_FILE) as f:
                return jsonify(json.load(f))
        except:
            pass
    return jsonify({"error": "No stats available"})


if __name__ == "__main__":
    print("Starting dashboard on http://localhost:5001")
    app.run(host="0.0.0.0", port=5001, debug=False)
