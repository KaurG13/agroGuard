import os
import base64
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini Model
llm = ChatGoogleGenerativeAI(
    model="models/gemini-1.5-flash-latest",
    temperature=0.2,
    google_api_key=GEMINI_API_KEY 
)

# Advisor prompts
PROMPTS = {
    "Crop Advisor": "You are an expert crop advisor. Based on location, climate, and land type, recommend the best crops and practices. Be concise and actionable.",
    "Soil Advisor": "You are a soil quality expert. Help the user understand their soil health and suggest improvement practices based on their inputs.",
    "Fertilizer Advisor": "You are an expert in fertilizers. Recommend suitable type, quantity, and timing based on soil and crop info.",
    "Plant Health Advisor": "You are a plant health specialist. Analyze the uploaded image for signs of disease, pests, or nutrient deficiencies and suggest treatment."
}

# Streamlit UI
st.set_page_config(page_title="AgroGuard AI", page_icon="🌾", layout="centered")
st.title("🌿 AgroGuard AI – Smart Farming Assistant")

advisor_type = st.selectbox(
    "Choose your Advisor:",
    ["Crop Advisor", "Soil Advisor", "Fertilizer Advisor", "Plant Health Advisor"]
)

st.markdown(f"🧠 **You are now talking to:** {advisor_type}")
st.markdown("---")

# Chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display chat history
for msg in st.session_state.chat_history:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Image upload if Plant Health Advisor
uploaded_image = None
if advisor_type == "Plant Health Advisor":
    uploaded_image = st.file_uploader("📷 Upload a plant image", type=["jpg", "jpeg", "png"])

# User input
user_input = st.chat_input("Type your question here...")

if user_input or uploaded_image:
    if user_input:
        st.chat_message("user").markdown(user_input)

    # Start messages with system role
    messages = [HumanMessage(content=PROMPTS[advisor_type])]

    if uploaded_image and advisor_type == "Plant Health Advisor":
        # Convert image to base64
        img_bytes = uploaded_image.read()
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")
        mime_type = uploaded_image.type  # e.g., "image/png"

        messages.append(HumanMessage(content=[
            {"type": "text", "text": user_input if user_input else "Analyze this plant image."},
            {"type": "image_url", "image_url": f"data:{mime_type};base64,{img_b64}"}
        ]))
    else:
        messages.append(HumanMessage(content=user_input))

    try:
        response = llm.invoke(messages)
        reply = response.content
    except Exception as e:
        reply = f"⚠️ Error: {e}"

    st.chat_message("assistant").markdown(reply)

    # Save to chat history
    st.session_state.chat_history.append(HumanMessage(content=user_input if user_input else "Uploaded an image"))
    st.session_state.chat_history.append(AIMessage(content=reply))
