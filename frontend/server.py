"""
Backend WebSocket Server (Module 1)
Streams cardiovascular simulation data to frontend via Socket.IO
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import sys
import os
import threading
import time

# Add parent directory to path to import simulation modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'cardiovascular-simulation-secret-2024'

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global simulation state
simulation_state = {
    'running': False,
    'paused': False,
    'generator': None,
    'patient': None,
    'thread': None,
    'current_interventions': {}
}

def simulation_loop():
    """Background thread that runs the simulation and emits data"""
    print("[LOOP] Simulation loop started")
    
    while simulation_state['running']:
        if simulation_state['paused']:
            time.sleep(0.1)
            continue
            
        try:
            # Send current interventions to generator and get output
            # Request waveforms for visualization
            simulation_state['current_interventions']['get_waveforms'] = True
            output = simulation_state['generator'].send(simulation_state['current_interventions'])
            
            # Prepare data for frontend
            data = {
                'time': output.time,
                'hr': output.hr,
                'sbp': output.sbp,
                'dbp': output.dbp,
                'map': output.map,
                'co': output.co,
                'urine_output': output.urine_output,
                'blood_volume': output.blood_volume,
                'interventions': simulation_state['current_interventions'],
                # Waveform Data
                'ecg_time': output.ecg_waveform_time,
                'ecg_voltage': output.ecg_waveform_voltage,
                'art_time': output.arterial_waveform_time,
                'art_pressure': output.arterial_waveform_pressure
            }
            
            # Emit to all connected clients
            socketio.emit('vital_update', data)
            
            # Sleep for 1 second (real-time simulation)
            time.sleep(1.0)
            
        except StopIteration:
            print("[WARNING] Simulation generator stopped")
            simulation_state['running'] = False
            socketio.emit('simulation_stopped', {'message': 'Simulation completed'})
        except Exception as e:
            print(f"[ERROR] Error in simulation loop: {e}")
            simulation_state['running'] = False
            socketio.emit('error', {'message': str(e)})
    
    print("[STOP] Simulation loop ended")

@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

@app.route('/api/status')
def status():
    """API endpoint to check server status"""
    return jsonify({
        'status': 'online',
        'simulation_running': simulation_state['running'],
        'simulation_paused': simulation_state['paused']
    })

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"[CONNECT] Client connected: {threading.current_thread().name}")
    emit('connection_response', {
        'status': 'connected',
        'simulation_running': simulation_state['running']
    })

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"[DISCONNECT] Client disconnected")

@socketio.on('start_simulation')
def handle_start_simulation(data):
    """
    Start a new simulation with patient parameters
    Expected data format:
    {
        'age': 50,
        'gender': 'Male',
        'height': 175,
        'weight': 80,
        'history_high_bp': True,
        'history_heart_disease': False
    }
    """
    print(f"[START] Starting simulation with data: {data}")
    
    # Stop existing simulation if running
    if simulation_state['running']:
        simulation_state['running'] = False
        if simulation_state['thread']:
            simulation_state['thread'].join(timeout=2)
    
    try:
        # Create patient profile
        patient = PatientProfiler.create_profile(
            age=data.get('age', 50),
            gender=data.get('gender', 'Male'),
            height=data.get('height', 175),
            weight=data.get('weight', 80),
            history_high_bp=data.get('history_high_bp', False),
            history_heart_disease=data.get('history_heart_disease', False)
        )
        
        # Create simulation generator
        generator = create_simulation_generator(patient, dt=1.0)
        
        # Initialize generator (get first output)
        first_output = next(generator)
        
        # Store in state
        simulation_state['patient'] = patient
        simulation_state['generator'] = generator
        simulation_state['running'] = True
        simulation_state['paused'] = False
        simulation_state['current_interventions'] = {}
        
        # Send patient profile to client
        emit('simulation_started', {
            'patient': {
                'age': patient.age,
                'gender': patient.gender,
                'height': patient.height,
                'weight': patient.weight,
                'bsa': patient.bsa,
                'blood_volume': patient.blood_volume,
                'base_hr': patient.base_hr,
                'base_map': patient.base_map,
                'base_co': patient.base_co
            },
            'initial_vitals': {
                'time': first_output.time,
                'hr': first_output.hr,
                'sbp': first_output.sbp,
                'dbp': first_output.dbp,
                'map': first_output.map,
                'co': first_output.co,
                'urine_output': first_output.urine_output,
                'blood_volume': first_output.blood_volume
            }
        })
        
        # Start simulation thread
        simulation_state['thread'] = threading.Thread(target=simulation_loop, daemon=True)
        simulation_state['thread'].start()
        
        print("[OK] Simulation started successfully")
        
    except Exception as e:
        print(f"[ERROR] Error starting simulation: {e}")
        emit('error', {'message': f'Failed to start simulation: {str(e)}'})

@socketio.on('update_interventions')
def handle_update_interventions(data):
    """
    Update drug and fluid interventions
    Expected data format:
    {
        'drugs': {
            'norepinephrine': 0.5,
            'dobutamine': 0.0,
            'nitroglycerin': 0.0
        },
        'interventions': {
            'fluids': 100
        }
    }
    """
    if not simulation_state['running']:
        emit('error', {'message': 'Simulation not running'})
        return
    
    print(f"[INTERVENTION] Updating interventions: {data}")
    simulation_state['current_interventions'] = data
    emit('interventions_updated', {'status': 'success'})

@socketio.on('pause_simulation')
def handle_pause():
    """Pause the simulation"""
    if simulation_state['running']:
        simulation_state['paused'] = True
        print("[PAUSE] Simulation paused")
        emit('simulation_paused', {'status': 'paused'})

@socketio.on('resume_simulation')
def handle_resume():
    """Resume the simulation"""
    if simulation_state['running'] and simulation_state['paused']:
        simulation_state['paused'] = False
        print("[RESUME] Simulation resumed")
        emit('simulation_resumed', {'status': 'running'})

@socketio.on('stop_simulation')
def handle_stop():
    """Stop the simulation"""
    simulation_state['running'] = False
    simulation_state['paused'] = False
    print("[STOP] Simulation stopped by user")
    emit('simulation_stopped', {'message': 'Simulation stopped by user'})

if __name__ == '__main__':
    print("=" * 60)
    print("Cardiovascular Simulation Backend Server")
    print("=" * 60)
    print("Starting Flask + SocketIO server...")
    print("Server will be available at: http://localhost:5000")
    print("=" * 60)
    
    # Run server
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, use_reloader=False)

