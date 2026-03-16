from flask import Flask, render_template, request, redirect, url_for, jsonify
from config import Config
from models import db, Patient, Bed, Appointment, Doctor, MedicineReminder
from datetime import datetime
from googletrans import Translator

# ✅ NEW IMPORTS FOR X-RAY
import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Load models
image_type_model = load_model("models/image_type_model.h5")
brain_model = load_model("models/brain_tumor_model.h5")
skin_model = load_model("models/skin_model.h5")
model = load_model("models/chest_xray_model.h5")

type_classes = ["MRI","X-ray","skin"]
skin_classes = ["melanoma","ringworm","psoriasis","normal"]

# ==============================
# ✅ 1️⃣ CREATE APP
# ==============================

app = Flask(__name__)
app.config.from_object(Config)

# ==============================
# ✅ 3️⃣ DATABASE INIT
# ==============================

db.init_app(app)

with app.app_context():
    db.create_all()

# ==============================
# ✅ 4️⃣ ROUTES
# ==============================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    icu_beds = Bed.query.filter_by(type="ICU", status="Available").count()
    emergency_queue = Patient.query.filter_by(status="Critical").count()

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        total_appointments=total_appointments,
        icu_beds=icu_beds,
        emergency_queue=emergency_queue
    )

# ==============================
# ADD PATIENT
# ==============================
@app.route('/patient', methods=['GET', 'POST'])
def patient():

    if request.method == 'POST':
        new_patient = Patient(
            name=request.form['name'],
            age=request.form['age'],
            gender=request.form['gender'],
            phone=request.form['phone'],
            blood=request.form['blood'],
            disease=request.form['disease'],
            admission=request.form['admission'],
            status=request.form['status']
        )
        db.session.add(new_patient)
        db.session.commit()
        return redirect(url_for('patient'))

    # 🔍 Search & Filter
    search = request.args.get('search')
    status_filter = request.args.get('status')

    query = Patient.query

    if search:
        query = query.filter(Patient.phone.contains(search))

    if status_filter:
        query = query.filter(Patient.status == status_filter)

    patients = query.all()

    return render_template("patient.html", patients=patients)

@app.route('/delete_patient/<int:id>')
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    db.session.delete(patient)
    db.session.commit()
    return redirect(url_for('patient'))

@app.route("/edit_patient/<int:id>", methods=["GET", "POST"])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == "POST":
        patient.name = request.form.get("name")
        patient.age = request.form.get("age")
        patient.gender = request.form.get("gender")
        patient.phone = request.form.get("phone")
        patient.blood = request.form.get("blood")
        patient.disease = request.form.get("disease")
        patient.admission = request.form.get("admission")
        patient.status = request.form.get("status")

        db.session.commit()
        return redirect(url_for("patient"))

    return render_template("edit_patient.html", patient=patient)
# ==============================
# APPOINTMENTS
# ==============================
@app.route('/appointments', methods=['GET', 'POST'])
def appointments_page():

    if request.method == 'POST':
        new_appointment = Appointment(
            patient_name=request.form['patient_name'],
            doctor_name=request.form['doctor_name'],
            department=request.form['department'],
            date=request.form['date'],
            time=request.form['time'],
            status="Booked"
        )

        db.session.add(new_appointment)
        db.session.commit()

        return redirect(url_for('appointments_page'))

    appointments = Appointment.query.all()
    return render_template("appointment.html", appointments=appointments)

# ==============================
# DOCTOR MANAGEMENT
# ==============================

@app.route("/doctor", methods=["GET", "POST"])
def doctor():

    if request.method == "POST":
        new_doctor = Doctor(
            name=request.form.get("name"),
            specialist=request.form.get("specialist"),
            phone=request.form.get("phone"),
            experience=request.form.get("experience")
        )

        db.session.add(new_doctor)
        db.session.commit()

        return redirect(url_for("doctor"))

    doctors = Doctor.query.all()
    return render_template("doctor.html", doctors=doctors)


@app.route("/edit_doctor/<int:id>", methods=["GET", "POST"])
def edit_doctor(id):

    doctor = Doctor.query.get_or_404(id)

    if request.method == "POST":
        doctor.name = request.form.get("name")
        doctor.specialist = request.form.get("specialist")
        doctor.phone = request.form.get("phone")
        doctor.experience = request.form.get("experience")

        db.session.commit()
        return redirect(url_for("doctor"))

    return render_template("edit_doctor.html", doctor=doctor)


@app.route("/delete_doctor/<int:id>")
def delete_doctor(id):

    doctor = Doctor.query.get_or_404(id)
    db.session.delete(doctor)
    db.session.commit()

    return redirect(url_for("doctor"))

@app.route('/toggle_doctor/<int:id>')
def toggle_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    doctor.available = not doctor.available
    db.session.commit()
    return redirect(url_for('doctor'))   

@app.route("/medicine_reminder", methods=["GET", "POST"])
def medicine_reminder():
    if request.method == "POST":
        # Create a new reminder with a default status of 'Pending'
        reminder = MedicineReminder(
            patient_name=request.form["patient_name"],
            medicine=request.form["medicine"],
            dosage=request.form["dosage"],
            time=request.form["time"],
            date=request.form["date"],
            status="Pending"  # Ensure status is initialized
        )

        db.session.add(reminder)
        db.session.commit()
        return redirect(url_for("medicine_reminder"))

    # Sort reminders by date and time so the most urgent ones appear first
    reminders = MedicineReminder.query.order_by(MedicineReminder.date.asc(), MedicineReminder.time.asc()).all()

    return render_template("medicine.html", reminders=reminders)

 

# <-- FIXED
# PREDICTION PAGE (OPEN FORM)
# ==============================
@app.route('/prediction')
def prediction_page():
    return render_template("prediction.html")

@app.route("/chat")
def chat():
    return render_template("chat.html")

@app.route("/chat_predict", methods=["POST"])
def chat_predict():

    data = request.get_json()
    text = data.get("message", "").lower()

    translator = Translator()
    lang = request.args.get("lang", "en")

    # 🏥 Disease Knowledge Base
    disease_data = {
        "Viral Fever": {
            "symptoms": ["fever", "body pain", "chills"],
            "specialist": "General Physician",
            "medicines": ["Paracetamol", "Rest", "Fluids"]
        },
        "Common Cold": {
            "symptoms": ["cold", "sneezing", "runny nose"],
            "specialist": "General Physician",
            "medicines": ["Cetirizine", "Steam Inhalation"]
        },
        "Heart Disease": {
            "symptoms": ["chest pain", "breathlessness", "left arm pain"],
            "specialist": "Cardiologist",
            "medicines": ["Aspirin", "Atorvastatin"]
        },
        "Asthma": {
            "symptoms": ["breathing problem", "wheezing", "cough"],
            "specialist": "Pulmonologist",
            "medicines": ["Inhaler", "Montelukast"]
        },
        "Migraine": {
            "symptoms": ["headache", "nausea", "light sensitivity"],
            "specialist": "Neurologist",
            "medicines": ["Ibuprofen"]
        },
        "Diabetes": {
            "symptoms": ["high sugar", "frequent urination", "fatigue"],
            "specialist": "Endocrinologist",
            "medicines": ["Metformin"]
        },
        "Hypertension": {
            "symptoms": ["high bp", "dizziness", "head pressure"],
            "specialist": "Cardiologist",
            "medicines": ["Amlodipine"]
        },
        "Gastritis": {
            "symptoms": ["stomach pain", "acidity", "bloating"],
            "specialist": "Gastroenterologist",
            "medicines": ["Antacid", "Omeprazole"]
        },
        "Food Poisoning": {
            "symptoms": ["vomiting", "diarrhea", "nausea"],
            "specialist": "General Physician",
            "medicines": ["ORS", "Domperidone"]
        },
        "Arthritis": {
            "symptoms": ["joint pain", "swelling", "stiffness"],
            "specialist": "Orthopedist",
            "medicines": ["Pain Reliever"]
        },
        "Skin Allergy": {
            "symptoms": ["skin rash", "itching", "redness"],
            "specialist": "Dermatologist",
            "medicines": ["Antihistamine"]
        },
        "Kidney Stones": {
            "symptoms": ["kidney pain", "urine pain", "back pain"],
            "specialist": "Nephrologist",
            "medicines": ["Painkiller", "Hydration"]
        }
    }

    best_match = None
    max_matches = 0

    for disease, details in disease_data.items():
        match_count = 0

        for symptom in details["symptoms"]:
            if symptom in text:
                match_count += 1

        if match_count > max_matches:
            max_matches = match_count
            best_match = disease

    if best_match:
        details = disease_data[best_match]
        specialist = details["specialist"]
        medicines = details["medicines"]

        confidence = int((max_matches / len(details["symptoms"])) * 100)

        doctor = Doctor.query.filter_by(
            specialist=specialist,
            available=True
        ).first()

        doctor_name = doctor.name if doctor else "No Available Doctor"

        # ✅ TRANSLATION PART
        if lang != "en":
            best_match = translator.translate(best_match, dest=lang).text
            specialist = translator.translate(specialist, dest=lang).text
            doctor_name = translator.translate(doctor_name, dest=lang).text
            medicines = [translator.translate(med, dest=lang).text for med in medicines]

        return {
            "disease": best_match,
            "specialist": specialist,
            "doctor": doctor_name,
            "medicines": medicines,
            "confidence": confidence
        }

    # Default case
    default_response = {
        "disease": "General Checkup Required",
        "specialist": "General Physician",
        "doctor": "Consult Hospital",
        "medicines": ["Consult Doctor"],
        "confidence": 30
    }

    if lang != "en":
        default_response["disease"] = translator.translate(default_response["disease"], dest=lang).text
        default_response["specialist"] = translator.translate(default_response["specialist"], dest=lang).text
        default_response["doctor"] = translator.translate(default_response["doctor"], dest=lang).text
        default_response["medicines"] = [
            translator.translate(med, dest=lang).text
            for med in default_response["medicines"]
        ]

    return default_response

# Image preprocess
def preprocess(img_path):
    img = image.load_img(img_path, target_size=(224,224))
    img_array = image.img_to_array(img)
    img_array = img_array/255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array



@app.route("/predict-medical", methods=["POST"])
def predict():
    try:
        file = request.files["file"]
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        img = preprocess(filepath)

        # 1. Detect image type
        type_pred = image_type_model.predict(img)
        image_type = type_classes[np.argmax(type_pred)]

        # 2. Run specific model
        confidence = 0 # Default if not calculated
        
        if image_type == "MRI":
            pred_val = brain_model.predict(img)[0][0]
            result = "Brain Tumor Detected" if pred_val > 0.5 else "No Brain Tumor"
            confidence = int(pred_val * 100) if pred_val > 0.5 else int((1 - pred_val) * 100)

        elif image_type == "X-ray":
            pred_val = model.predict(img)[0][0]
            result = "Pneumonia Detected" if pred_val > 0.5 else "Normal X-ray"
            confidence = int(pred_val * 100) if pred_val > 0.5 else int((1 - pred_val) * 100)

        else: # Skin
            skin_pred = skin_model.predict(img)
            idx = np.argmax(skin_pred)
            result = skin_classes[idx]
            confidence = int(np.max(skin_pred) * 100)

        # ✅ MATCHING THE FRONTEND KEYS
        return jsonify({
            "disease": result,      # Changed from "prediction" to "disease"
            "confidence": confidence, # Added confidence key
            "image_type": image_type
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)})


if __name__ == '__main__':
    app.run(debug=True) 