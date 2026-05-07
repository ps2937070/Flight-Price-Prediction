import streamlit as st
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
import time
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# CONFIG
st.set_page_config(page_title="Flight Predictor", page_icon="✈️", layout="wide")

# SESSION
if "login" not in st.session_state:
    st.session_state.login = False

if "users" not in st.session_state:
    st.session_state.users = {"admin": "123"}

# STYLE
st.markdown("""
<style>

/* BACKGROUND */
.stApp {
background-image: url("https://t4.ftcdn.net/jpg/09/11/10/15/360_F_911101575_FGVrsvUeFfZhcnJ88LOM94IQE5MpCtyN.jpg");
background-size: cover;
background-position: center;
background-attachment: fixed;
color:white;
}

.stApp::before {
content:"";
position:fixed;
top:0; left:0;
width:100%; height:100%;
background: rgba(0,0,0,0.6);
z-index:-1;
}

/* REMOVE WHITE FLASH */
div[data-baseweb="select"] > div,
div[data-baseweb="select"] > div:hover,
div[data-baseweb="select"] > div:focus {
    background-color: rgba(0,0,0,0.6) !important;
    color: white !important;
    border: none !important;
    box-shadow: none !important;
}

div[role="listbox"] {
    background-color: #111 !important;
}

div[role="option"] {
    background-color: #111 !important;
    color: white !important;
}

div[role="option"]:hover {
    background-color: #222 !important;
}

input, textarea {
    background-color: rgba(0,0,0,0.6) !important;
    color: white !important;
}

input:focus {
    box-shadow: none !important;
}

/* RESULT BOX */
.result-box {
background: rgba(0,0,0,0.6);
padding:30px;
border-radius:20px;
text-align:center;
font-size:36px;
font-weight:bold;
color:#00E5FF;
}

/* ANIMATION */
.airplane {
font-size:70px;
animation: fly 6s linear infinite;
}

@keyframes fly {
0% {transform: translateX(-200px);}
100% {transform: translateX(1200px);}
}

</style>
""", unsafe_allow_html=True)

# LOGIN
def login_page():
    st.title("🔐 Login / Signup")

    choice = st.selectbox("Select", ["Login","Signup"])

    if choice == "Signup":
        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")
        agree = st.checkbox("Agree Privacy Policy")

        if st.button("Create Account"):
            if agree:
                st.session_state.users[user] = pwd
                st.session_state.login = True
                st.session_state.username = user
                st.rerun()
            else:
                st.warning("Accept Privacy Policy")

    if choice == "Login":
        user = st.text_input("Username")
        pwd = st.text_input("Password", type="password")

        if st.button("Login"):
            if user in st.session_state.users and st.session_state.users[user] == pwd:
                st.session_state.login = True
                st.session_state.username = user
                st.rerun()
            else:
                st.error("Invalid Credentials")

if not st.session_state.login:
    login_page()
    st.stop()

# SIDEBAR
st.sidebar.write(f"👋 Welcome {st.session_state.username}")
if st.sidebar.button("Logout"):
    st.session_state.login = False
    st.rerun()

# ANIMATION
st.markdown("<div class='airplane'>✈️</div>", unsafe_allow_html=True)

# LOAD MODEL
model = pickle.load(open("model.pkl","rb"))
columns = pickle.load(open("columns.pkl","rb"))

# TITLE
st.title("✈️ Flight Fare Prediction System")
st.divider()

# INPUT
col1, col2, col3 = st.columns(3)

with col1:
    airline = st.selectbox("Airline",["Select","SpiceJet","AirAsia","Vistara","GO_FIRST","Indigo","Air_India"])
with col2:
    source = st.selectbox("Source",["Select","Delhi","Mumbai","Bangalore","Kolkata","Hyderabad","Chennai"])
with col3:
    destination = st.selectbox("Destination",["Select","Delhi","Mumbai","Bangalore","Kolkata","Hyderabad","Chennai"])

col4, col5 = st.columns(2)

with col4:
    stops = st.selectbox("Stops",["Select","zero","one","two_or_more"])
with col5:
    flight_class = st.selectbox("Class",["Select","Economy","Business"])

# PDF
def create_pdf(data, price):
    file = "report.pdf"
    doc = SimpleDocTemplate(file)
    styles = getSampleStyleSheet()

    content = []
    content.append(Paragraph("Flight Fare Report", styles['Title']))
    content.append(Spacer(1,10))

    for k,v in data.items():
        content.append(Paragraph(f"{k}: {v}", styles['Normal']))

    content.append(Spacer(1,10))
    content.append(Paragraph(f"Predicted Price: ₹ {price}", styles['Heading2']))

    doc.build(content)
    return file

# PREDICT
if st.button("Predict Fare"):

    if "Select" in [airline, source, destination, stops, flight_class]:
        st.warning("⚠️ Fill all fields")
    else:
        with st.spinner("Calculating..."):
            time.sleep(1.5)

            input_data = {
                "airline": airline,
                "source_city": source,
                "destination_city": destination,
                "class": flight_class
            }

            df = pd.DataFrame([input_data])
            df = pd.get_dummies(df)
            df = df.reindex(columns=columns, fill_value=0)

            prediction = int(model.predict(df)[0])

        # RESULT
        st.markdown(f"<div class='result-box'>💰 ₹ {prediction}</div>", unsafe_allow_html=True)

        # 📊 COLORED BAR GRAPH
        st.subheader("📊 Insights")

        fig, ax = plt.subplots()

        bars = ax.bar(
            ["Low","Medium","High","Your"],
            [2000,4000,6000,prediction],
            color=["#00BFFF","#00FF7F","#FFD700","#FF4C4C"]
        )

        for bar in bars:
            y = bar.get_height()
            ax.text(bar.get_x()+bar.get_width()/2, y+100,
                    int(y), ha='center', color='white')

        fig.patch.set_alpha(0)
        ax.set_facecolor("none")
        ax.tick_params(colors="white")

        st.pyplot(fig)

        # 📊 HISTOGRAM
        fig, ax = plt.subplots()
        sns.histplot([2000,3000,4000,5000,6000], color="#00E5FF")

        fig.patch.set_alpha(0)
        ax.set_facecolor("none")
        ax.tick_params(colors="white")

        st.pyplot(fig)

        # 📈 LINE GRAPH
        fig, ax = plt.subplots()
        ax.plot([2000,3500,4500,5500,6500,7500,prediction],
                marker="o", color="#00E5FF")

        ax.scatter(6, prediction, color="red", s=100)

        fig.patch.set_alpha(0)
        ax.set_facecolor("none")
        ax.tick_params(colors="white")

        st.pyplot(fig)