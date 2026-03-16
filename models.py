from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    phone = db.Column(db.String(15))

    blood = db.Column(db.String(10))        # ✅ add
    disease = db.Column(db.String(100))    # ✅ add
    admission = db.Column(db.String(50))   # ✅ add
    status = db.Column(db.String(50))      # ✅ add


class Bed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50))  # ICU / General
    status = db.Column(db.String(50), default="Available")  # Available / Occupied

    
class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    patient_name = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    department = db.Column(db.String(100))
    date = db.Column(db.String(50))
    time = db.Column(db.String(50))
    status = db.Column(db.String(50))

class Doctor(db.Model):
    __tablename__ = "doctor"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialist = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    experience = db.Column(db.Integer)
    available = db.Column(db.Boolean, default=True)

class MedicineReminder(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100))
    medicine = db.Column(db.String(100))
    dosage = db.Column(db.String(50))
    date= db.Column(db.String(20))
    time = db.Column(db.String(20))
    status = db.Column(db.String(20), default="Pending")