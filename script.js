/* ============================= */
/* GLOBAL HELPER */
/* ============================= */

async function apiRequest(url, method = "GET", data = null) {
    try {
        const options = {
            method: method,
            headers: { "Content-Type": "application/json" }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(url, options);
        return await response.json();

    } catch (error) {
        console.error("API Error:", error);
        alert("Server connection error.");
    }
}


/* ============================= */
/* PATIENT MANAGEMENT */
/* ============================= */

async function addPatient() {

    const patientData = {
        name: document.getElementById("patientName").value.trim(),
        age: document.getElementById("patientAge").value.trim(),
        gender: document.getElementById("patientGender").value,
        phone: document.getElementById("patientPhone").value.trim(),
        blood: document.getElementById("patientBlood").value.trim(),
        disease: document.getElementById("patientDisease").value.trim(),
        address: document.getElementById("patientAddress").value.trim(),
        admission_date: document.getElementById("admissionDate").value,
        status: "Admitted"
    };

    if (!patientData.name || !patientData.age) {
        alert("Please fill required fields.");
        return;
    }

    const data = await apiRequest("/add_patient", "POST", patientData);

    if (data && data.message) {
        alert(data.message);
        document.querySelectorAll("#patientForm input").forEach(i => i.value = "");
        loadPatients();
    }
}

async function loadPatients() {

    const data = await apiRequest("/get_patients");

    const table = document.getElementById("patientTableBody");
    if (!table || !data) return;

    table.innerHTML = "";

    data.forEach(p => {
        table.innerHTML += `
            <tr>
                <td>${p.name}</td>
                <td>${p.age}</td>
                <td>${p.gender}</td>
                <td>${p.phone}</td>
                <td>${p.blood}</td>
                <td>${p.disease}</td>
                <td>${p.admission_date}</td>
                <td>
                    <span class="status-badge confirmed">
                        ${p.status}
                    </span>
                </td>
            </tr>
        `;
    });
}

/* ============================= */
/* APPOINTMENT MANAGEMENT */
/* ============================= */

async function bookAppointment() {

    const name = document.getElementById("appointName").value.trim();
    const date = document.getElementById("appointDate").value;
    const time = document.getElementById("appointTime").value;

    if (!name || !date || !time) {
        alert("Please fill all appointment details.");
        return;
    }

    const data = await apiRequest("/book_appointment", "POST", {
        name, date, time
    });

    if (data && data.message) {
        alert(data.message);

        document.getElementById("appointName").value = "";
        document.getElementById("appointDate").value = "";
        document.getElementById("appointTime").value = "";

        loadAppointments();
    }
}

async function loadAppointments() {

    const data = await apiRequest("/get_appointments");

    const table = document.getElementById("appointmentTableBody");
    if (!table || !data) return;

    table.innerHTML = "";

    data.forEach(app => {
        table.innerHTML += `
            <tr>
                <td>${app.name}</td>
                <td>${app.date}</td>
                <td>${app.time}</td>
                <td>
                    <span class="status-badge confirmed">
                        Confirmed
                    </span>
                </td>
            </tr>
        `;
    });
}

/* ============================= */
/* AUTO LOAD DATA */
/* ============================= */

document.addEventListener("DOMContentLoaded", () => {
    loadPatients();
    loadAppointments();
});

 document.getElementById("medicalUpload").addEventListener("change", function(){

let file = this.files[0]

let formData = new FormData()
formData.append("file", file)

fetch("/predict-medical", {
    method: "POST",
    body: formData
})
.then(res => res.json())
.then(data => {

let chatBox = document.getElementById("chat-box")

chatBox.innerHTML += `
<div class="chat-message ai-message">
AI Assistant:<br>
Disease: ${data.disease}<br>
Confidence: ${data.confidence}%
</div>
`

})

})
// 1. Request Permission immediately
if (Notification.permission !== "granted" && Notification.permission !== "denied") {
    Notification.requestPermission();
}

function checkReminders() {
    let now = new Date();
    
    // Correctly format date to match YYYY-MM-DD
    let year = now.getFullYear();
    let month = (now.getMonth() + 1).toString().padStart(2, '0');
    let day = now.getDate().toString().padStart(2, '0');
    let today = `${year}-${month}-${day}`;

    // Format time to HH:MM (24-hour format)
    let currentTime = now.getHours().toString().padStart(2, "0") + ":" + 
                      now.getMinutes().toString().padStart(2, "0");

    console.log(`Checking reminders for: ${today} ${currentTime}`); // Debugging line

    document.querySelectorAll("#reminderTable tbody tr").forEach(row => {
        // Use class selectors we added in the UI update
        const timeCell = row.querySelector(".med-time").innerText.trim();
        const dateCell = row.querySelector(".med-date").innerText.trim();
        const patient = row.children[0].innerText.trim();
        const medicine = row.children[1].innerText.trim();

        // Standardize time for comparison (removes any extra spaces)
        if (dateCell === today && timeCell === currentTime) {
            
            // Priority 1: Desktop Notification
            if (Notification.permission === "granted") {
                new Notification("🚨 Medicine Alert!", {
                    body: `Time for ${patient} to take ${medicine}`,
                    requireInteraction: true // Keeps the notification visible until clicked
                });
            }
            
            // Priority 2: Browser Alert
            alert(`💊 REMINDER: ${patient} needs to take ${medicine} now!`);
        }
    });
}

// Run every 30 seconds to ensure we don't miss the "minute" window
setInterval(checkReminders, 30000);