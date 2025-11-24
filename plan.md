# Frontend Development Plan for Cardiovascular Simulation Dashboard

---

## 🔷 MODULAR DEVELOPMENT BREAKDOWN

The frontend will be divided into **5 independent modules** that can be developed separately and then integrated:

### **Module 1: Backend WebSocket Server** 🔌
**Purpose**: Stream simulation data to frontend via WebSocket  
**Location**: `frontend/server.py`  
**Dependencies**: Existing simulation code (read-only)  
**Deliverable**: Working Flask + SocketIO server that streams vital signs

**Key Components**:
- Flask application setup
- SocketIO configuration
- Simulation generator wrapper
- Event handlers (connect, start, pause, update_interventions)
- Background thread for simulation loop
- Data serialization and emission

**Can be tested independently**: Yes, using Socket.IO test client or Postman

---

### **Module 2: Chart Visualization Engine** 📊
**Purpose**: Real-time, continuously updating line charts  
**Location**: `frontend/static/js/charts.js`  
**Dependencies**: Chart.js library (CDN)  
**Deliverable**: 6 independent, smoothly animating charts

**Key Components**:
- Chart.js configuration factory
- Rolling window data management (keep last N points)
- Chart update function with animations
- Color-coded zones (normal/warning/critical)
- Responsive chart resizing
- Individual chart instances:
  1. Blood Pressure Chart (SBP + DBP)
  2. Heart Rate Chart
  3. MAP Chart
  4. Cardiac Output Chart
  5. Blood Volume Chart
  6. Urine Output Chart

**Can be tested independently**: Yes, with mock data array

---

### **Module 3: WebSocket Client Handler** 🌐
**Purpose**: Communicate with backend server  
**Location**: `frontend/static/js/websocket.js`  
**Dependencies**: Socket.IO client library (CDN)  
**Deliverable**: Robust real-time communication layer

**Key Components**:
- Socket.IO client initialization
- Connection management (connect, disconnect, reconnect)
- Event listeners (`vital_update`, `simulation_started`, errors)
- Event emitters (`start_simulation`, `update_interventions`, `pause`, `reset`)
- Connection status indicator
- Error handling and user notifications

**Can be tested independently**: Yes, with Module 1 server running

---

### **Module 4: Intervention Control Panel** 🎛️
**Purpose**: User interface for drug and fluid administration  
**Location**: `frontend/static/js/controls.js` + HTML section  
**Dependencies**: None (pure JavaScript)  
**Deliverable**: Interactive sliders with real-time feedback

**Key Components**:
- Drug sliders (3):
  - Norepinephrine (0.0 - 1.0)
  - Dobutamine (0.0 - 1.0)
  - Nitroglycerin (0.0 - 1.0)
- Fluid rate slider (0 - 1000 mL/min)
- Input validation
- Debounced value change handler (300ms)
- Visual feedback for active interventions
- Reset button

**Can be tested independently**: Yes, with console.log outputs

---

### **Module 5: UI/UX Design System** 🎨
**Purpose**: Consistent, modern visual design  
**Location**: `frontend/static/css/styles.css` + `frontend/templates/index.html`  
**Dependencies**: Google Fonts (Inter), Font Awesome (optional)  
**Deliverable**: Complete HTML structure and CSS styling

**Key Components**:

**HTML Structure**:
- Header with status and controls
- Patient profile card
- Charts grid (2-column responsive)
- Intervention control panel
- Statistics summary
- Footer

**CSS Features**:
- Color palette and CSS variables
- Glassmorphism card styles
- Dark theme
- Responsive grid layout
- Button styles and hover effects
- Slider customization
- Micro-animations (transitions, transforms)
- Mobile breakpoints

**Can be tested independently**: Yes, with static HTML content

---

## 📦 Module Integration Map

```
┌─────────────────────────────────────────────────────────────┐
│                    Module 5: UI/UX                          │
│                  (HTML Structure + CSS)                     │
└────────────┬────────────────────────────────────────────────┘
             │ Contains placeholders for charts & controls
             │
    ┌────────┴────────┬──────────────────┬────────────────────┐
    │                 │                  │                    │
    ▼                 ▼                  ▼                    ▼
┌────────┐      ┌──────────┐      ┌──────────┐      ┌──────────┐
│Module 4│      │Module 2  │      │Module 3  │      │Module 1  │
│Controls│◄─────┤Charts    │◄─────┤WebSocket │◄─────┤Backend   │
│        │      │          │      │Client    │      │Server    │
└────────┘      └──────────┘      └──────────┘      └──────────┘
  │ sends                             │ receives         │ emits
  │ intervention                      │ vital_update     │ data
  │ updates                           ▼                  │
  └──────────────────────────────────►WebSocket◄─────────┘
                                      Connection
```

**Integration Flow**:
1. Module 5 creates the visual structure
2. Module 1 streams data when requested
3. Module 3 receives data and triggers events
4. Module 2 updates charts with new data
5. Module 4 sends user interventions back to Module 1

---

## 🛠️ Development Order & Testing Strategy

### **Phase 1: Build Each Module Independently**

#### Module 1 (Backend) - 4 hours
```bash
# Create and test server in isolation
python frontend/server.py
# Test with Socket.IO test client or Postman WebSocket tool
```

**Test Criteria**:
- ✅ Server starts without errors
- ✅ WebSocket connection accepts clients
- ✅ Emits mock vital data at 1 Hz
- ✅ Receives intervention updates

---

#### Module 5 (UI/UX) - 6 hours
```bash
# Open index.html directly in browser
# No server needed for static testing
```

**Test Criteria**:
- ✅ Responsive layout works on mobile/desktop
- ✅ Glassmorphism effects render correctly
- ✅ All sections visible and properly aligned
- ✅ Hover animations work smoothly

---

#### Module 2 (Charts) - 6 hours
```html
<!-- Test with mock data in standalone HTML -->
<script>
  // Create charts with fake data
  setInterval(() => {
    updateChart(Math.random() * 100);
  }, 1000);
</script>
```

**Test Criteria**:
- ✅ All 6 charts render without errors
- ✅ Charts update smoothly at 1 Hz
- ✅ Rolling window works (old data removed)
- ✅ Tooltips and legends functional
- ✅ No memory leaks after 1000+ updates

---

#### Module 3 (WebSocket Client) - 4 hours
```javascript
// Test connection with Module 1 server
const socket = io('http://localhost:5000');
socket.on('vital_update', (data) => {
  console.log(data); // Verify data received
});
```

**Test Criteria**:
- ✅ Connects to server successfully
- ✅ Receives data events
- ✅ Handles disconnection gracefully
- ✅ Reconnects automatically
- ✅ Emits events to server

---

#### Module 4 (Controls) - 4 hours
```javascript
// Test slider logic independently
slider.addEventListener('input', (e) => {
  console.log('Drug value:', e.target.value);
});
```

**Test Criteria**:
- ✅ Sliders update displayed values
- ✅ Debouncing prevents spam
- ✅ Validation works (min/max)
- ✅ Reset button clears all values
- ✅ Visual feedback for active state

---

### **Phase 2: Module Integration** - 8 hours

**Integration Steps**:

1. **Step 1**: Integrate Module 5 (UI) + Module 2 (Charts)
   - Embed Chart.js instances into HTML placeholders
   - Test with mock data
   - Verify layout doesn't break

2. **Step 2**: Integrate Module 3 (WebSocket) + Module 1 (Backend)
   - Connect frontend client to backend server
   - Test bidirectional communication
   - Verify data flow

3. **Step 3**: Connect Module 2 (Charts) ← Module 3 (WebSocket)
   - WebSocket listener updates chart data
   - Test real-time graph updates
   - Verify no lag or frame drops

4. **Step 4**: Connect Module 4 (Controls) → Module 3 (WebSocket)
   - Controls emit intervention updates
   - Backend receives and applies to simulation
   - Verify charts reflect intervention effects

5. **Step 5**: Full System Integration
   - All modules working together
   - End-to-end testing
   - Performance optimization

---

### **Phase 3: Polish & Advanced Features** - 8 hours

- Patient profile form
- Simulation speed control
- Data export
- Statistics calculations
- Error handling
- Mobile optimization
- Cross-browser testing

---

## 📋 Module Checklists

### ✅ Module 1: Backend Server Checklist
- [ ] Flask app created with SocketIO
- [ ] Route to serve index.html
- [ ] Event handler: `connect`
- [ ] Event handler: `disconnect`
- [ ] Event handler: `start_simulation` (creates patient + generator)
- [ ] Event handler: `update_interventions` (sends to generator)
- [ ] Background thread for simulation loop
- [ ] Data emission at configurable interval (default 1 Hz)
- [ ] Error handling and logging
- [ ] requirements.txt created

### ✅ Module 2: Charts Checklist
- [ ] Chart.js library included (CDN)
- [ ] Blood Pressure chart (dual-line: SBP, DBP)
- [ ] Heart Rate chart
- [ ] MAP chart
- [ ] Cardiac Output chart
- [ ] Blood Volume chart
- [ ] Urine Output chart
- [ ] Rolling window function (keeps last 60 points)
- [ ] Chart update function with smooth animations
- [ ] Responsive resize handlers
- [ ] Color-coded zones implemented
- [ ] Gradient fills under lines

### ✅ Module 3: WebSocket Client Checklist
- [ ] Socket.IO client library included (CDN)
- [ ] Connection initialization
- [ ] `connect` event listener
- [ ] `disconnect` event listener
- [ ] `vital_update` event listener
- [ ] `error` event listener
- [ ] Emit `start_simulation` function
- [ ] Emit `update_interventions` function
- [ ] Emit `pause_simulation` function
- [ ] Emit `reset_simulation` function
- [ ] Connection status indicator in UI
- [ ] Reconnection logic
- [ ] Timeout handling

### ✅ Module 4: Controls Checklist
- [ ] Norepinephrine slider (0.0-1.0, step 0.1)
- [ ] Dobutamine slider (0.0-1.0, step 0.1)
- [ ] Nitroglycerin slider (0.0-1.0, step 0.1)
- [ ] Fluid rate slider (0-1000 mL/min, step 50)
- [ ] Value display labels (real-time update)
- [ ] Debounce function (300ms)
- [ ] Input validation
- [ ] Build intervention object function
- [ ] Send interventions via WebSocket
- [ ] Reset all controls button
- [ ] Visual feedback for active interventions (glow/pulse)
- [ ] Disable controls when simulation not running

### ✅ Module 5: UI/UX Checklist
- [ ] HTML structure complete
- [ ] Semantic HTML5 tags used
- [ ] CSS variables for colors defined
- [ ] Dark theme implemented
- [ ] Glassmorphism card styles
- [ ] Responsive grid layout (2-col → 1-col mobile)
- [ ] Header with title and controls
- [ ] Patient profile card
- [ ] Charts grid container (6 chart divs)
- [ ] Intervention panel container
- [ ] Statistics summary container
- [ ] Footer
- [ ] Google Fonts loaded (Inter)
- [ ] Button hover effects
- [ ] Slider custom styling
- [ ] Micro-animations (300ms transitions)
- [ ] Mobile breakpoints (@media queries)
- [ ] Cross-browser tested

---

## 🎯 Independent Testing Commands

```bash
# Module 1: Backend Server
cd frontend
python server.py
# Open http://localhost:5000 in browser
# Check browser console for WebSocket connection

# Module 2: Charts (standalone)
cd frontend/static/test
# Create test_charts.html with mock data
# Open in browser, verify smooth animations

# Module 3: WebSocket Client (standalone)
cd frontend/static/test
# Create test_websocket.html
# Connect to Module 1 server
# Verify data reception in console

# Module 4: Controls (standalone)
cd frontend/static/test
# Create test_controls.html
# Test slider inputs and debouncing
# Verify output in console

# Module 5: UI/UX (standalone)
cd frontend/templates
# Open index.html directly in browser
# Test responsive design (resize window)
# Verify visual aesthetics
```

---

## 1. Understanding the Simulation Structure

### Current Simulation Architecture
The `simulation` folder contains a sophisticated **cardiovascular physiological simulation engine** with the following components:

#### Core Modules:
- **`patient.py`**: Creates patient profiles with baseline physiological states (BSA, blood volume, HR, MAP, CO, SVR, compliance) based on demographics and medical history
- **`physiology.py`**: Hemodynamic physics engine implementing cardiovascular equations (resistance, MAP, pulse pressure, stroke volume calculations)
- **`interventions.py`**: Drug and intervention engine that translates medications (norepinephrine, dobutamine, nitroglycerin) and fluids into physiological multipliers
- **`renal.py`**: Kidney function module calculating urine output based on MAP
- **`generator.py`**: Main simulation engine - a Python generator that yields time-step outputs of vital signs
- **`parameters.py`**: Physiological constants and anthropometric formulas

#### Data Flow:
1. Patient profile created → Baseline vitals calculated
2. Generator initialized with patient state
3. Each timestep (dt=1.0 min):
   - Accepts interventions via `send()` (drugs, fluids)
   - Calculates physiological responses
   - Yields `SimulationOutput` with: time, HR, SBP, DBP, MAP, CO, urine_output, blood_volume

#### Output Data Structure:
```python
SimulationOutput:
  - time: float (minutes)
  - hr: float (bpm)
  - sbp: float (mmHg)
  - dbp: float (mmHg)
  - map: float (mmHg)
  - co: float (L/min)
  - urine_output: float (mL)
  - blood_volume: float (L)
```

---

## 2. Frontend Technology Stack

### Core Technologies:
- **HTML5**: Structure
- **Vanilla CSS**: Styling with modern aesthetics (glassmorphism, gradients, animations)
- **Vanilla JavaScript**: Logic and real-time communication
- **Chart.js**: High-performance, real-time line charts for vital signs
- **WebSocket (Socket.IO)**: Real-time bidirectional streaming between Python backend and frontend

### Why This Stack?
- **No build step required**: Quick development and deployment
- **Real-time capability**: WebSocket essential for streaming continuous data
- **Chart.js**: Excellent for live-updating line charts with smooth animations
- **Lightweight**: Fast load times and responsive UI

---

## 3. Architecture Overview

### System Components:

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Browser)                        │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Dashboard UI (HTML/CSS/JS)                         │    │
│  │  - Patient Info Panel                               │    │
│  │  - Live Vital Graphs (Chart.js)                     │    │
│  │  - Intervention Control Panel                       │    │
│  │  - Statistics Display                               │    │
│  └──────────────┬──────────────────────────────────────┘    │
│                 │ WebSocket (Socket.IO)                      │
└─────────────────┼──────────────────────────────────────────┘
                  │
┌─────────────────┼──────────────────────────────────────────┐
│                 ▼                                            │
│          Backend Server (Python)                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Flask + Flask-SocketIO Server                      │    │
│  │  - Serve static files (HTML/CSS/JS)                 │    │
│  │  - WebSocket event handlers                         │    │
│  │  - Simulation controller                            │    │
│  └──────────────┬──────────────────────────────────────┘    │
│                 │                                            │
│  ┌──────────────▼──────────────────────────────────────┐    │
│  │  Simulation Engine (Existing Code)                  │    │
│  │  - create_simulation_generator()                    │    │
│  │  - PatientProfiler                                  │    │
│  │  - InterventionEngine                               │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Directory Structure

Create a new `frontend` folder parallel to `simulation`:

```
BTP_2/
├── simulation/           (EXISTING - DO NOT TOUCH)
│   ├── patient.py
│   ├── generator.py
│   ├── physiology.py
│   ├── interventions.py
│   ├── renal.py
│   └── parameters.py
│
├── frontend/             (NEW)
│   ├── server.py         # Flask + SocketIO backend server
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css       # Main stylesheet with modern design
│   │   ├── js/
│   │   │   ├── main.js          # Core application logic
│   │   │   ├── charts.js        # Chart.js configuration
│   │   │   ├── websocket.js     # WebSocket client handler
│   │   │   └── controls.js      # Intervention controls
│   │   └── assets/
│   │       └── icons/           # SVG icons
│   ├── templates/
│   │   └── index.html           # Main dashboard
│   ├── requirements.txt         # Python dependencies
│   └── README.md                # Setup and usage instructions
│
└── project_plan.md       (EXISTING)
```

---

## 5. Detailed Frontend Design

### 5.1 Dashboard Layout (Mobile-First, Responsive)

```
┌─────────────────────────────────────────────────────────────┐
│                    HEADER (Sticky)                          │
│  🫀 Cardiovascular Simulation Dashboard                     │
│  [Status: Running] [Time: 15:23 min] [Reset] [Pause/Play]  │
└─────────────────────────────────────────────────────────────┘
│                                                             │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ Patient Profile Card (Glassmorphism)                  │   │
│ │  Name: John Doe  |  Age: 50  |  Gender: Male          │   │
│ │  Height: 175cm  |  Weight: 80kg  |  BSA: 1.95 m²      │   │
│ │  History: Hypertension ✓   Heart Disease ✗            │   │
│ └───────────────────────────────────────────────────────┘   │
│                                                             │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ 📊 Real-Time Vital Signs (2-column Grid)              │   │
│ │ ┌─────────────────────┐  ┌─────────────────────────┐  │   │
│ │ │  Blood Pressure     │  │  Heart Rate             │  │   │
│ │ │  (Line Chart)       │  │  (Line Chart)           │  │   │
│ │ │  120/80 mmHg        │  │  72 bpm                 │  │   │
│ │ └─────────────────────┘  └─────────────────────────┘  │   │
│ │                                                         │   │
│ │ ┌─────────────────────┐  ┌─────────────────────────┐  │   │
│ │ │  MAP (Chart)        │  │  Cardiac Output (Chart) │  │   │
│ │ │  93 mmHg            │  │  5.2 L/min              │  │   │
│ │ └─────────────────────┘  └─────────────────────────┘  │   │
│ │                                                         │   │
│ │ ┌─────────────────────┐  ┌─────────────────────────┐  │   │
│ │ │  Blood Volume       │  │  Urine Output           │  │   │
│ │ │  5.4 L              │  │  0.5 mL/min             │  │   │
│ │ └─────────────────────┘  └─────────────────────────┘  │   │
│ └───────────────────────────────────────────────────────┘   │
│                                                             │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ 💊 Intervention Control Panel                         │   │
│ │                                                         │   │
│ │  Drug Administration:                                   │   │
│ │  ┌─────────────────────────────────────────────────┐   │   │
│ │  │ Norepinephrine  [Slider 0.0 - 1.0]  [0.0] 🟢   │   │   │
│ │  │ Dobutamine      [Slider 0.0 - 1.0]  [0.0] 🟢   │   │   │
│ │  │ Nitroglycerin   [Slider 0.0 - 1.0]  [0.0] 🟢   │   │   │
│ │  └─────────────────────────────────────────────────┘   │   │
│ │                                                         │   │
│ │  IV Fluids:                                             │   │
│ │  ┌─────────────────────────────────────────────────┐   │   │
│ │  │ Fluid Rate  [Slider 0-1000 mL/min]  [0] 💧     │   │   │
│ │  └─────────────────────────────────────────────────┘   │   │
│ │                                                         │   │
│ │  [Apply Changes] [Reset All]                            │   │
│ └───────────────────────────────────────────────────────┘   │
│                                                             │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ 📈 Statistics Summary                                  │   │
│ │  Simulation Duration: 15.5 min                          │   │
│ │  Total Urine Output: 7.5 mL                             │   │
│ │  Average MAP: 95 mmHg                                   │   │
│ └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Design Aesthetics

#### Color Palette (Dark Theme):
```css
Primary Background: #0a0e27 (Deep navy)
Secondary Background: #141b3d (Lighter navy)
Card Background: rgba(20, 27, 61, 0.6) with backdrop-filter: blur(10px) (Glassmorphism)
Accent Color: #00d4ff (Electric cyan)
Success: #00ff88 (Bright green)
Warning: #ffaa00 (Amber)
Danger: #ff4466 (Red)
Text Primary: #ffffff
Text Secondary: #b0b8d4
```

#### Typography:
- **Font**: 'Inter' from Google Fonts (modern, clean, highly legible)
- **Headings**: 600-700 weight
- **Body**: 400-500 weight

#### Visual Effects:
1. **Glassmorphism Cards**:
   - Semi-transparent backgrounds
   - Backdrop blur
   - Subtle borders with gradients
   - Box shadows for depth

2. **Micro-animations**:
   - Smooth transitions on hover (300ms ease)
   - Pulsing indicators for active interventions
   - Fade-in animations for new data points
   - Slider thumb scale on drag

3. **Gradients**:
   - Animated gradient backgrounds
   - Gradient borders on active elements
   - Chart line gradients (fill under curve)

### 5.3 Chart Configuration (Chart.js)

Each vital sign will have a **scrolling line chart** showing the last 60 seconds (or configurable duration):

#### Features:
- **Smooth animations**: Animate new data points
- **Color-coded zones**: 
  - Green zone: Normal range
  - Yellow zone: Warning range
  - Red zone: Critical range
- **Gradient fills**: Under the line for visual appeal
- **Tooltips**: Show exact values on hover
- **Responsive**: Auto-resize on window resize
- **Time axis**: X-axis shows time in minutes
- **Auto-scroll**: Old data points slide off as new ones arrive

#### Example Chart Config (Blood Pressure):
```javascript
{
  type: 'line',
  data: {
    labels: [], // Time points
    datasets: [
      {
        label: 'SBP',
        data: [],
        borderColor: '#ff4466',
        backgroundColor: 'rgba(255, 68, 102, 0.1)',
        borderWidth: 2,
        tension: 0.4, // Smooth curves
        pointRadius: 0 // Hide points for cleaner look
      },
      {
        label: 'DBP',
        data: [],
        borderColor: '#00d4ff',
        backgroundColor: 'rgba(0, 212, 255, 0.1)',
        borderWidth: 2,
        tension: 0.4,
        pointRadius: 0
      }
    ]
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      duration: 500,
      easing: 'easeInOutQuad'
    },
    scales: {
      x: { 
        display: true,
        grid: { color: 'rgba(255, 255, 255, 0.05)' }
      },
      y: { 
        min: 40, 
        max: 200,
        grid: { color: 'rgba(255, 255, 255, 0.05)' }
      }
    },
    plugins: {
      legend: { display: true },
      tooltip: { enabled: true }
    }
  }
}
```

---

## 6. Backend Server Implementation (Flask + SocketIO)

### 6.1 Server Responsibilities:
1. **Serve static files**: HTML, CSS, JS
2. **WebSocket server**: Handle real-time communication
3. **Simulation controller**: Run the generator in a background thread
4. **Event handlers**:
   - `connect`: Client connection established
   - `disconnect`: Client disconnection
   - `start_simulation`: Initialize patient and start generator
   - `update_interventions`: Receive drug/fluid changes from frontend
   - `pause_simulation`: Pause data streaming
   - `resume_simulation`: Resume streaming
   - `reset_simulation`: Create new simulation instance

### 6.2 Data Streaming Pattern:
```python
# Pseudocode
def simulation_loop():
    while simulation_running:
        # Get next output from generator
        output = sim.send(current_interventions)
        
        # Emit to frontend via WebSocket
        socketio.emit('vital_update', {
            'time': output.time,
            'hr': output.hr,
            'sbp': output.sbp,
            'dbp': output.dbp,
            'map': output.map,
            'co': output.co,
            'urine_output': output.urine_output,
            'blood_volume': output.blood_volume
        })
        
        # Wait for dt (1.0 second real-time)
        time.sleep(1.0)
```

### 6.3 Key Server Files:

#### `server.py`:
- Flask app initialization
- SocketIO setup
- Route for serving index.html
- WebSocket event handlers
- Simulation thread management

#### `requirements.txt`:
```
Flask==3.0.0
Flask-SocketIO==5.3.5
python-socketio==5.10.0
eventlet==0.33.3
```

---

## 7. Frontend JavaScript Modules

### 7.1 `main.js` (Core Logic):
- Initialize application
- Manage application state (patient data, simulation status)
- Coordinate between modules
- Handle UI updates

### 7.2 `websocket.js` (WebSocket Client):
- Connect to Socket.IO server
- Listen for `vital_update` events
- Emit events for interventions, pause, reset
- Handle connection errors and reconnection

### 7.3 `charts.js` (Chart Management):
- Initialize all Chart.js instances
- Update charts with new data points
- Maintain rolling window (last N points)
- Handle chart animations and responsiveness

### 7.4 `controls.js` (Intervention Controls):
- Handle slider inputs
- Validate intervention values
- Send intervention updates to server
- Update UI to reflect active interventions

---

## 8. Key Features

### 8.1 Real-Time Continuous Graphs:
- **Multi-parameter display**: 6 vital signs simultaneously
- **Smooth updates**: New data every 1 second (adjustable)
- **Historical view**: Scrolling window shows last 60-120 seconds
- **Zoom capability**: Allow users to zoom in/out on time axis

### 8.2 Interactive Intervention Panel:
- **Drug sliders**: Real-time adjustment of drug intensities (0.0 - 1.0)
- **Fluid control**: Adjust IV fluid rate (0-1000 mL/min)
- **Visual feedback**: Active interventions highlighted with pulsing glow
- **Debounced updates**: Prevent excessive server calls during slider drag

### 8.3 Patient Profile Management:
- **Initial setup form**: Enter patient demographics before starting simulation
- **Editable parameters**: Allow changing patient profile mid-simulation (with reset)
- **Preset scenarios**: Quick load templates (healthy, hypertensive, heart disease)

### 8.4 Simulation Controls:
- **Play/Pause**: Start/stop data streaming
- **Reset**: Restart simulation with current or new patient
- **Speed control**: Adjust simulation speed (0.5x, 1x, 2x, 5x)
- **Export data**: Download simulation data as CSV/JSON

### 8.5 Statistics Dashboard:
- **Cumulative metrics**: Total urine output, average vitals
- **Min/Max tracking**: Track extreme values during simulation
- **Event logging**: Record intervention changes with timestamps

---

## 9. Implementation Steps (Phased Approach)

### Phase 1: Backend Foundation (Day 1)
1. Create `frontend/` directory structure
2. Implement `server.py` with Flask + SocketIO
3. Test WebSocket connection with simple ping/pong
4. Integrate simulation generator (without interventions)
5. Test basic data streaming

### Phase 2: Frontend Structure (Day 1-2)
6. Create `index.html` with semantic structure
7. Implement `styles.css` with glassmorphism design
8. Create responsive grid layout
9. Add patient profile card (static)
10. Add simulation control buttons

### Phase 3: Chart Integration (Day 2)
11. Set up Chart.js library
12. Implement `charts.js` with 6 chart instances
13. Test charts with mock data
14. Add rolling window logic
15. Implement smooth animations

### Phase 4: WebSocket Integration (Day 2-3)
16. Implement `websocket.js` client
17. Connect frontend to backend
18. Display real-time data on charts
19. Add connection status indicator
20. Handle disconnection/reconnection

### Phase 5: Intervention Controls (Day 3)
21. Implement `controls.js`
22. Create drug sliders with labels
23. Create fluid rate control
24. Send interventions to backend
25. Update simulation based on interventions
26. Add visual feedback for active drugs

### Phase 6: Advanced Features (Day 4)
27. Patient profile input form
28. Preset patient scenarios
29. Simulation speed control
30. Data export functionality
31. Statistics calculations and display

### Phase 7: Polish & Optimization (Day 4-5)
32. Add micro-animations
33. Optimize chart performance
34. Mobile responsiveness testing
35. Cross-browser compatibility
36. Error handling and edge cases
37. Documentation and README

---

## 10. Technical Challenges & Solutions

### Challenge 1: Real-Time Performance
**Problem**: Updating 6 charts every second may cause lag
**Solution**: 
- Use Chart.js `update('none')` mode to skip animations for intermediate updates
- Implement requestAnimationFrame for smooth rendering
- Limit data points per chart (rolling window)
- Use Web Workers for data processing if needed

### Challenge 2: Synchronization
**Problem**: Frontend and backend simulation timing may drift
**Solution**:
- Use server timestamps as source of truth
- Implement client-side buffering
- Add interpolation for missed frames

### Challenge 3: Intervention Lag
**Problem**: Slider changes flood server with requests
**Solution**:
- Debounce slider input (300ms delay)
- Batch multiple changes before sending
- Show pending state until server confirms

### Challenge 4: Mobile Responsiveness
**Problem**: 6 charts on mobile may be cramped
**Solution**:
- Responsive grid (2 columns → 1 column on mobile)
- Collapsible sections
- Horizontal scrolling for chart area
- Touch-friendly controls (larger sliders)

---

## 11. Success Criteria

### Functional Requirements:
✅ Real-time display of 6 vital signs with continuously moving graphs
✅ Smooth animations with no visible lag (60 FPS)
✅ Interactive drug and fluid intervention controls
✅ Patient profile creation and management
✅ Simulation play/pause/reset functionality
✅ Historical data view (scrolling window)

### Visual Requirements:
✅ Modern, premium design with glassmorphism
✅ Dark theme with vibrant accent colors
✅ Smooth micro-animations on all interactions
✅ Mobile-responsive layout
✅ Professional typography and spacing

### Performance Requirements:
✅ Page load time < 2 seconds
✅ Chart updates at 1 Hz without frame drops
✅ WebSocket connection stable for 2+ hours
✅ Memory usage < 200 MB

---

## 12. Future Enhancements (Post-MVP)

1. **Multi-patient simulation**: Run multiple patients simultaneously
2. **Scenario recording**: Save and replay simulation scenarios
3. **Machine learning integration**: Connect to dosage prediction model
4. **Alerts system**: Trigger warnings for critical vital ranges
5. **Comparison mode**: Compare two different intervention strategies side-by-side
6. **3D heart visualization**: Animated 3D heart model responding to vitals
7. **Voice control**: "Increase norepinephrine to 0.5"
8. **Collaborative mode**: Multiple users can observe same simulation
9. **Historical analysis**: View past simulation sessions
10. **PDF report generation**: Generate clinical reports with graphs

---

## 13. Dependencies & Prerequisites

### Python (Backend):
- Python 3.9+
- Flask 3.0+
- Flask-SocketIO 5.3+
- Existing simulation modules (no changes required)

### Frontend Libraries (CDN):
- Chart.js 4.x
- Socket.IO Client 4.x
- Google Fonts (Inter)
- Font Awesome (icons) - optional

### Development Tools:
- Code editor (VS Code recommended)
- Modern browser (Chrome/Firefox)
- Python virtual environment

### No Build Tools Required:
- No npm/webpack/babel
- No compilation step
- Pure HTML/CSS/JS served directly

---

## 14. Estimated Timeline

| Phase | Tasks | Duration | Deliverable |
|-------|-------|----------|-------------|
| 1 | Backend setup | 4 hours | Working Flask server with WebSocket |
| 2 | Frontend structure | 6 hours | Static HTML/CSS dashboard |
| 3 | Charts | 6 hours | 6 working charts with mock data |
| 4 | WebSocket integration | 4 hours | Real-time data streaming |
| 5 | Interventions | 6 hours | Working drug/fluid controls |
| 6 | Advanced features | 8 hours | Full-featured dashboard |
| 7 | Polish | 6 hours | Production-ready application |
| **Total** | | **40 hours** | **Complete Frontend** |

---

## 15. Final Notes

### Design Philosophy:
- **User-centric**: Prioritize clarity and usability
- **Performance-first**: Optimize for smooth real-time updates
- **Visually stunning**: Create a premium, modern aesthetic
- **Maintainable**: Clean code structure for future enhancements

### Non-Goals (For This Phase):
- ❌ Authentication/user management
- ❌ Database integration
- ❌ ML model integration (future phase)
- ❌ Production deployment configuration
- ❌ Unit tests (focus on functional testing)

### Key Principle:
**"The simulation code is untouchable. The frontend is a read-only observer with intervention capabilities via the generator's send() method."**

---

## Summary

This plan outlines a **comprehensive, modern, real-time cardiovascular simulation dashboard** that:
1. Integrates seamlessly with existing simulation code
2. Displays 6 continuously moving vital sign graphs
3. Allows interactive drug and fluid interventions
4. Features a stunning glassmorphism dark theme
5. Maintains high performance with smooth animations
6. Requires no complex build tools
7. Can be built in ~40 hours across 7 phases

The architecture uses **Flask + SocketIO** for real-time bidirectional communication, **Chart.js** for beautiful graphs, and **vanilla JavaScript** for a lightweight, responsive UI. The result will be a production-quality dashboard suitable for demonstration, data generation, and future ML model integration.
