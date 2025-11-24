from simulation.patient import PatientProfiler

def test_profile(name, age, gender, h, w, htn=False, heart=False):
    print(f"--- {name} ---")
    print(f"Inputs: {age}y {gender}, {h}cm, {w}kg, HTN={htn}, HeartDis={heart}")
    profile = PatientProfiler.create_profile(age, gender, h, w, htn, heart)
    print(f"BSA: {profile.bsa} m2")
    print(f"Blood Vol: {profile.blood_volume} L")
    print(f"Base CO: {profile.base_co} L/min")
    print(f"Base MAP: {profile.base_map} mmHg")
    print(f"Base SVR: {profile.base_svr} mmHg/L/min")
    print(f"Base HR: {profile.base_hr} bpm")
    print(f"Compliance: {profile.compliance}")
    print("")

if __name__ == "__main__":
    # Case 1: Standard Male
    test_profile("Standard Male", 30, "Male", 175, 75)

    # Case 2: Standard Female
    test_profile("Standard Female", 30, "Female", 165, 60)

    # Case 3: Hypertensive Older Male
    test_profile("HTN Male", 60, "Male", 170, 85, htn=True)

    # Case 4: Heart Failure Patient
    test_profile("HF Patient", 70, "Male", 170, 70, heart=True)

    # --- Stress Cases ---
    
    # Case 5: Morbid Obesity (BMI > 40)
    # 170cm, 140kg -> BMI ~48
    test_profile("Stress: Morbid Obesity", 45, "Male", 170, 140, htn=True)

    # Case 6: Very Elderly with multiple conditions
    test_profile("Stress: Very Elderly + Multi", 95, "Female", 155, 50, htn=True, heart=True)

    # Case 7: Young Adult, very tall (NBA player physique)
    test_profile("Stress: Very Tall", 22, "Male", 210, 100)

