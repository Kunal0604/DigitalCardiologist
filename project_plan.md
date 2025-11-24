# Cardiologist Dosage Suggestion System

## Project Overview
We aim to build a system that suggests specific medicine dosages for heart patients based on their vitals. The system includes a simulation engine to generate synthetic data, a machine learning model trained on this data, and frontends for both simulation control and clinical dosage suggestions.

## Architecture
The system is divided into 5 independent modules:

### 1. Data Generation & Simulation Module (`/simulation`)
- **Purpose**: Generate synthetic patient data and simulate drug responses using a physiological model.
- **Key Features**:
    - **Patient Profiler**: Generates baseline physiological state (BSA, CO, SVR) from demographics and history.
    - **Hemodynamic Physics Engine**: Calculates instantaneous pressure and flow based on resistance and compliance.
    - **Drug & Intervention Interface**: Translates drug concentrations into physiological multipliers (e.g., radius change, contractility boost).
    - **Generator Factory**: A Python generator that yields real-time hemodynamic data (HR, BP, MAP) step-by-step.

### 2. Machine Learning Model Module (`/ml_model`)
- **Purpose**: Predict optimal dosage based on patient state.
- **Key Features**:
    - Data preprocessing.
    - Model training (Regression/Classification).
    - Dosage prediction inference.

### 3. Backend API Module (`/backend`)
- **Purpose**: Serve the ML model and simulation engine to the frontends.
- **Key Features**:
    - FastAPI/Flask server.
    - Endpoints for `predict_dosage` and `run_simulation`.

### 4. Simulation Frontend Module (`/frontend-simulation`)
- **Purpose**: Dashboard to visualize the simulation process and data generation.
- **Key Features**:
    - Real-time vital signs visualization.
    - Simulation control parameters.

### 5. Dosage Suggestion Frontend Module (`/frontend-dosage`)
- **Purpose**: Clinician-facing interface for dosage recommendations.
- **Key Features**:
    - Patient vitals input form.
    - AI-driven dosage suggestions.

## Development Strategy
We will build these modules independently and integrate them sequentially.
