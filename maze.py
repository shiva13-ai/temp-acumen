from flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)

# REPLACE THIS WITH THE IP PRINTED IN YOUR ARDUINO SERIAL MONITOR
ESP32_IP = "http://192.168.137.118" 

HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Maze Runner Pro Controller</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
        :root { --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%); --glass-bg: rgba(255, 255, 255, 0.1); --glass-border: rgba(255, 255, 255, 0.18); --active-color: rgba(255, 255, 255, 0.5); --success-color: #4ade80; --warning-color: #fbbf24; --error-color: #ef4444; }
        body { font-family: 'Poppins', sans-serif; background: var(--primary-gradient); min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 20px; color: white; overflow-x: hidden; }
        .header { text-align: center; margin-bottom: 30px; }
        h1 { font-size: 2.8rem; font-weight: 700; margin-bottom: 10px; text-shadow: 2px 2px 8px rgba(0,0,0,0.3); }
        .subtitle { font-size: 1.1rem; opacity: 0.9; }
        .controller { background: var(--glass-bg); backdrop-filter: blur(20px); border-radius: 30px; padding: 40px; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37); border: 1px solid var(--glass-border); max-width: 500px; width: 100%; }
        .connection-status { display: flex; align-items: center; justify-content: space-between; padding: 15px 20px; background: rgba(0, 0, 0, 0.2); border-radius: 15px; margin-bottom: 25px; font-size: 0.95rem; }
        .status-left { display: flex; align-items: center; gap: 10px; }
        .status-indicator { display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: var(--error-color); box-shadow: 0 0 10px currentColor; }
        .status-indicator.connected { background: var(--success-color); }
        .joystick-container { position: relative; width: 320px; height: 320px; margin: 30px auto; }
        .direction-btn { position: absolute; width: 95px; height: 95px; background: var(--glass-bg); border: 3px solid rgba(255, 255, 255, 0.3); border-radius: 50%; cursor: pointer; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 2.2rem; user-select: none; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2); }
        .direction-btn:active, .direction-btn.active { background: var(--active-color); border-color: rgba(255, 255, 255, 0.8); transform: scale(0.92); }
        .btn-label { font-size: 0.75rem; font-weight: 600; margin-top: 5px; opacity: 0.8; color: white;}
        #forward { top: 0; left: 50%; transform: translateX(-50%); }
        #backward { bottom: 0; left: 50%; transform: translateX(-50%); }
        #left { left: 0; top: 50%; transform: translateY(-50%); }
        #right { right: 0; top: 50%; transform: translateY(-50%); }
        .center-circle { position: absolute; width: 70px; height: 70px; background: rgba(255, 255, 255, 0.25); border: 3px solid rgba(255, 255, 255, 0.4); border-radius: 50%; top: 50%; left: 50%; transform: translate(-50%, -50%); display: flex; align-items: center; justify-content: center; font-size: 0.85rem; font-weight: 700; }
        .status-display { margin-top: 30px; text-align: center; padding: 20px; background: rgba(255, 255, 255, 0.08); border-radius: 15px; }
        #statusText { font-size: 1.1rem; font-weight: 600; margin-bottom: 5px; }
        #motorStatus { font-size: 0.85rem; opacity: 0.7; }
        .settings-panel { margin-top: 20px; background: rgba(0, 0, 0, 0.15); border-radius: 15px; padding: 15px;}
        .setting-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.1); }
        input[type="range"] { width: 120px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎮 Maze Runner Pro</h1>
        <p class="subtitle">Advanced Haptic Navigation System</p>
    </div>
    
    <div class="controller">
        <div class="connection-status">
            <div class="status-left">
                <span class="status-indicator connected" id="connectionIndicator"></span>
                <span id="connectionText">Server Online</span>
            </div>
        </div>
        
        <div class="joystick-container">
            <button class="direction-btn" id="forward" onmousedown="activateMotor('forward')" onmouseup="deactivateMotor('forward')" onmouseleave="deactivateMotor('forward')" ontouchstart="activateMotor('forward')" ontouchend="deactivateMotor('forward')">
                <span>⬆️</span><span class="btn-label">FORWARD</span>
            </button>
            <button class="direction-btn" id="left" onmousedown="activateMotor('left')" onmouseup="deactivateMotor('left')" onmouseleave="deactivateMotor('left')" ontouchstart="activateMotor('left')" ontouchend="deactivateMotor('left')">
                <span>⬅️</span><span class="btn-label">LEFT</span>
            </button>
            <button class="direction-btn" id="right" onmousedown="activateMotor('right')" onmouseup="deactivateMotor('right')" onmouseleave="deactivateMotor('right')" ontouchstart="activateMotor('right')" ontouchend="deactivateMotor('right')">
                <span>➡️</span><span class="btn-label">RIGHT</span>
            </button>
            <button class="direction-btn" id="backward" onmousedown="activateMotor('backward')" onmouseup="deactivateMotor('backward')" onmouseleave="deactivateMotor('backward')" ontouchstart="activateMotor('backward')" ontouchend="deactivateMotor('backward')">
                <span>⬇️</span><span class="btn-label">BACK</span>
            </button>
            <div class="center-circle">CTRL</div>
        </div>
        
        <div class="status-display">
            <div id="statusText">Ready to Guide</div>
            <div id="motorStatus">No motors active</div>
        </div>
        
        <div class="settings-panel">
            <div class="setting-item">
                <span>Vibration Strength</span>
                <input type="range" id="strengthSlider" min="50" max="255" value="255" oninput="updateStrength(this.value)">
            </div>
            <div class="setting-item"><span>Current Strength</span><span id="strengthValue">100%</span></div>
        </div>
    </div>
    
    <script>
        let vibrationStrength = 255;
        let activeMotors = new Set();
        
        function updateStrength(value) {
            vibrationStrength = parseInt(value);
            document.getElementById('strengthValue').textContent = Math.round((value / 255) * 100) + '%';
        }

        function updateStatus() {
            if (activeMotors.size > 0) {
                document.getElementById('statusText').textContent = 'Guiding...';
                document.getElementById('motorStatus').textContent = 'Active: ' + Array.from(activeMotors).join(', ');
            } else {
                document.getElementById('statusText').textContent = 'Ready to Guide';
                document.getElementById('motorStatus').textContent = 'No motors active';
            }
        }

        function activateMotor(direction) {
            event.preventDefault();
            if (activeMotors.has(direction)) return;
            activeMotors.add(direction);
            document.getElementById(direction).classList.add('active');
            updateStatus();
            
            // Send request to Python backend
            fetch(`/api/motor?direction=${direction}&state=on&strength=${vibrationStrength}`);
        }
        
        function deactivateMotor(direction) {
            event.preventDefault();
            if (!activeMotors.has(direction)) return;
            activeMotors.delete(direction);
            document.getElementById(direction).classList.remove('active');
            updateStatus();
            
            // Send request to Python backend
            fetch(`/api/motor?direction=${direction}&state=off`);
        }

        // Keyboard support
        const keyMap = { 'ArrowUp': 'forward', 'w': 'forward', 'ArrowDown': 'backward', 's': 'backward', 'ArrowLeft': 'left', 'a': 'left', 'ArrowRight': 'right', 'd': 'right' };
        document.addEventListener('keydown', e => { if (keyMap[e.key]) activateMotor(keyMap[e.key]); });
        document.addEventListener('keyup', e => { if (keyMap[e.key]) deactivateMotor(keyMap[e.key]); });
    </script>
</body>
</html>
"""

# ==================== FLASK ROUTES ====================

@app.route('/')
def home():
    """Serves the dashboard to your phone"""
    return render_template_string(HTML_DASHBOARD)

@app.route('/api/motor')
def proxy_motor():
    """Receives commands from the dashboard and safely forwards them to the ESP32"""
    direction = request.args.get('direction')
    state = request.args.get('state')
    strength = request.args.get('strength', 255)
    
    try:
        # Forward the command to the ESP32 over the local network
        esp_url = f"{ESP32_IP}/motor?direction={direction}&state={state}&strength={strength}"
        response = requests.get(esp_url, timeout=2)
        return jsonify({"status": "success", "esp_response": response.text})
    except requests.exceptions.RequestException as e:
        print(f"FAILED TO REACH ESP32: {e}")
        return jsonify({"status": "error", "message": "Could not reach ESP32"}), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 MAZE RUNNER PYTHON SERVER STARTED")
    print("1. Connect your phone to this laptop's Mobile Hotspot")
    print("2. Look at the local IP address below (usually starting with 192.168...)")
    print("3. Type that exact IP address followed by :5000 into your phone's browser")
    print("="*50 + "\n")
    
    # Run server allowing access from any device on the network
    
    app.run(host='0.0.0.0', port=5000)