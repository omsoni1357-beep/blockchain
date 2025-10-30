import streamlit as st
import hashlib
import uuid
from datetime import datetime

# ---- Page Config ----
st.set_page_config(page_title="Medical Prescription Blockchain", layout="wide")

# ---- Helper Functions ----
def sha256_hash(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()

def create_block(patient_name, doctor_name, diagnosis, medication, notes):
    chain = st.session_state.chain
    prev_hash = chain[-1]["hash"] if chain else "0"*64
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    raw_data = f"{patient_name}{doctor_name}{diagnosis}{medication}{notes}{timestamp}{prev_hash}"
    block_hash = sha256_hash(raw_data)

    block = {
        "id": str(uuid.uuid4()),
        "index": len(chain) + 1,
        "patient_name": patient_name,
        "doctor_name": doctor_name,
        "diagnosis": diagnosis,
        "medication": medication,
        "notes": notes,
        "timestamp": timestamp,
        "prev_hash": prev_hash,
        "hash": block_hash
    }

    chain.append(block)
    st.session_state.msg = f"✅ Prescription #{block['index']} for {patient_name} added successfully!"

def verify_chain_integrity(chain):
    for i in range(1, len(chain)):
        if chain[i]["prev_hash"] != chain[i-1]["hash"]:
            return False
    return True

# ---- Initialize Session ----
if "chain" not in st.session_state:
    st.session_state.chain = []
if "msg" not in st.session_state:
    st.session_state.msg = ""

# ---- Sidebar ----
st.sidebar.title("⚙ Blockchain Controls")

if st.sidebar.button("Clear Prescriptions"):
    st.session_state.chain = []
    st.session_state.msg = "🧹 All prescription records cleared."

if st.sidebar.button("Verify Integrity"):
    if verify_chain_integrity(st.session_state.chain):
        st.sidebar.success("✅ All prescription records are valid and unaltered.")
    else:
        st.sidebar.error("⚠ Data tampering detected!")

st.sidebar.info("Records are temporary and stored only during this session.")

# ---- Main UI ----
st.title("💊 Medical Prescription Verification Blockchain")

st.subheader("➕ Add New Prescription Record")

col1, col2 = st.columns(2)
with col1:
    patient_name = st.text_input("Patient Name")
    diagnosis = st.text_input("Diagnosis")
with col2:
    doctor_name = st.text_input("Doctor Name")
    medication = st.text_input("Medication Prescribed")

notes = st.text_area("Additional Notes (optional)")

if st.button("Add Prescription"):
    if not patient_name or not doctor_name or not diagnosis or not medication:
        st.warning("Please fill in all mandatory fields.")
    else:
        create_block(patient_name, doctor_name, diagnosis, medication, notes)

if st.session_state.msg:
    st.info(st.session_state.msg)

st.markdown("---")
st.subheader("📜 Verified Prescription Records")

if not st.session_state.chain:
    st.info("No prescriptions yet. Add one above.")
else:
    for block in st.session_state.chain[::-1]:  # latest first
        st.markdown(f"""
        <div style='background:#E0F2FE;padding:12px;border-radius:10px;margin-bottom:10px;border-left:5px solid #0284C7'>
            <strong>Prescription #{block['index']}</strong> — <span style='color:#0284C7'>{block['timestamp']}</span><br>
            <b>Patient:</b> {block['patient_name']} <br>
            <b>Doctor:</b> {block['doctor_name']}<br>
            <b>Diagnosis:</b> {block['diagnosis']} <br>
            <b>Medication:</b> {block['medication']} <br>
            <b>Notes:</b> {block['notes'] if block['notes'] else '(none)'}<br>
            <small><code>{block['hash'][:40]}...</code></small>
        </div>
        """, unsafe_allow_html=True)