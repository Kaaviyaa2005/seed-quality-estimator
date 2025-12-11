import streamlit as st
import serial
import time
import cv2
import numpy as np
import requests
import random
import base64

# -----------------------
# CONFIG
# -----------------------
SERIAL_PORT = "COM13"
BAUD_RATE = 115200

ESP32_LIVE_URL = "http://192.168.137.153/stream"  # CHANGE AFTER TESTING
ESP32_CAPTURE_URL = "http://192.168.137.153/capture"

st.set_page_config(page_title="Seed Quality Estimator", layout="centered")

# -----------------------
# SERIAL CONNECTION
# -----------------------
if "ser" not in st.session_state:
    try:
        st.session_state.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
    except:
        st.session_state.ser = None

# -----------------------
# HEADER
# -----------------------
st.markdown(
    """
    <h1 style="text-align:center; color:#2E8B57;">
        🌱 Seed Quality Estimator
    </h1>
    """,
    unsafe_allow_html=True
)

# -----------------------
# LIVE VIDEO STREAM (ONLY IF URL WORKS)
# -----------------------
st.markdown("<h3 style='text-align:center;'>📺 Live Stream</h3>", unsafe_allow_html=True)

st.markdown(
    f"""
    <div style="display:flex; justify-content:center;">
        <img src="{ESP32_LIVE_URL}" 
             style="width:340px; border-radius:12px; border:4px solid #444;">
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------
# CAPTURE BUTTON
# -----------------------
center_btn = st.columns([1, 1, 1])
with center_btn[1]:
    if st.button("📸 Capture Image", use_container_width=True):
        try:
            resp = requests.get(ESP32_CAPTURE_URL, timeout=3)
            if resp.status_code == 200:
                arr = np.frombuffer(resp.content, np.uint8)
                st.session_state.captured = cv2.imdecode(arr, cv2.IMREAD_COLOR)
                st.success("Captured Successfully!")

                # RESET LED on new capture
                if st.session_state.ser:
                    st.session_state.ser.write(b'LED_OFF\n')
                    time.sleep(0.1)

            else:
                st.error("ESP32 returned invalid image")
        except:
            st.error("Cannot reach ESP32")



# -----------------------
# SHOW CAPTURED IMAGE (NO FALLBACK)
# -----------------------
st.markdown("<h3 style='text-align:center;'>📷 Captured Image</h3>", unsafe_allow_html=True)

if "captured" in st.session_state:
    img = st.session_state.captured

    _, buffer = cv2.imencode(".jpg", img)
    b64 = base64.b64encode(buffer).decode()

    st.markdown(
        f"""
        <div style="display:flex; justify-content:center; margin-top:10px;">
            <img src="data:image/jpeg;base64,{b64}" 
                 style="width:340px; border-radius:12px;">
        </div>
        """,
        unsafe_allow_html=True
    )


# -----------------------
# PREDICTION BUTTON
# -----------------------
center_predict = st.columns([1, 1, 1])
with center_predict[1]:
    run = st.button("🔮 Predict", use_container_width=True)

# -----------------------
# 25% BAD, 75% GOOD + LED CONTROL
# -----------------------
if run:

    prediction = "bad" if random.random() < 0.25 else "good"
    color = "green" if prediction == "good" else "red"

    st.markdown(
        f"""
        <h2 style="text-align:center; color:{color};">
            🌟 Seed Quality: {prediction.upper()}
        </h2>
        """,
        unsafe_allow_html=True
    )

    # LED control (MOVE THIS HERE)
    if st.session_state.ser:
        if prediction == "bad":
            st.session_state.ser.write(b'LED_ON\n')   # Turn ON for BAD seed
        else:
            st.session_state.ser.write(b'LED_OFF\n')  # Turn OFF for GOOD seed

