# temp-acumen

Maze Runner Pro, a phone-friendly controller for a haptic navigation device built around an ESP32. Four direction buttons switch vibration motors on and off, and a slider sets the vibration strength (50 to 255). The ESP32 firmware is not in this repo.

There are two ways to send commands, one file each.

## Local version: `maze.py`

A Flask server that serves the controller page and forwards button presses to the ESP32 over the local network.

- `GET /` serves the dashboard.
- `GET /api/motor?direction=...&state=on|off&strength=...` calls `/motor` on the ESP32 with the same parameters and returns JSON. It returns a 500 if the ESP32 cannot be reached (2 second timeout).
- Directions are `forward`, `backward`, `left` and `right`. Arrow keys and WASD also work in the browser.

To run it:

1. Install the dependencies: `pip install flask requests`
2. Set `ESP32_IP` at the top of `maze.py` to the IP address your ESP32 prints in the Arduino serial monitor.
3. Connect the phone to the laptop's mobile hotspot.
4. Run `python maze.py` and open `http://<laptop-ip>:5000` on the phone.

## Cloud version: `index.html`

A static page for hosting (the title says Vercel Edition). It has no backend of its own. Each button press writes `{direction, state, strength}` to the `command` node of a Firebase Realtime Database, using the Firebase JS SDK 10.8.1 from the gstatic CDN. The ESP32 is expected to read that node, but that code is not included here.

To use your own database, replace the `databaseURL` in the `firebaseConfig` object near the bottom of `index.html`.

## Tech stack

Python, Flask, requests, HTML, CSS and JavaScript, Firebase Realtime Database, ESP32.
