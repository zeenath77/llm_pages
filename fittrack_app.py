# pip install streamlit
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import ollama

convo = []

def stream_response(prompt):
    convo.append({'role': 'user', 'content': prompt})
    response = ''
    stream = ollama.chat(model='llama3.2', messages=convo, stream=True)
    for chunk in stream:
        response += chunk['message']['content']
        print(chunk['message']['content'], end='', flush=True)
    convo.append({'role': 'assistant', 'content': response})
    return response

# Streamlit UI
st.title("🏋️‍♀️ FitTrack: Daily Fitness Routine Generator")

st.header("Enter Your Fitness Details")

name = st.text_input("Your Name")
age = st.number_input("Age", min_value=10, max_value=80)
gender = st.selectbox("Gender", ["Male", "Female", "Other"])
fitness_level = st.selectbox("Fitness Level", ["Beginner", "Intermediate", "Advanced"])
goal = st.selectbox("Fitness Goal", ["Fat Loss", "Muscle Gain", "Flexibility", "General Fitness"])
available_time = st.slider("Daily Time Available (minutes)", 10, 120, 30)
equipment = st.multiselect("Available Equipment", ["Bodyweight", "Dumbbells", "Resistance Bands", "Full Gym Access"])

if st.button("Generate Plan"):
    # Collect user inputs into a dictionary
    user_profile = {
        "Name": name,
        "Age": age,
        "Gender": gender,
        "Fitness Level": fitness_level,
        "Goal": goal,
        "Daily Time (mins)": available_time,
        "Equipment": equipment
    }

    # Create prompt for LLM
    prompt = f"""
    User Profile:
    Name: {name}
    Age: {age}
    Gender: {gender}
    Fitness Level: {fitness_level}
    Goal: {goal}
    Available Time per Day: {available_time} minutes
    Equipment Available: {', '.join(equipment)}

    Based on the above profile, generate a detailed daily workout plan with warm-up, main workout, and cool-down.
    Also estimate approximate calories burned and suggest fitness tips.
    """

    response = stream_response(prompt=prompt)

    st.write("**🏋️ Workout Recommendation:**")
    st.write(response)

    # Create dummy data for chart visualization
    workout_data = {
        "Warm-up": 10,
        "Main Workout": available_time - 15 if available_time > 15 else available_time - 5,
        "Cool-down": 5
    }

    workout_df = pd.DataFrame(list(workout_data.items()), columns=["Workout Phase", "Minutes"])

    st.write("**🕒 Workout Time Distribution:**")
    fig1, ax1 = plt.subplots()
    ax1.pie(workout_df["Minutes"], labels=workout_df["Workout Phase"], autopct='%1.1f%%')
    st.pyplot(fig1)

    st.write("**🔥 Time Allocation Chart:**")
    fig2, ax2 = plt.subplots()
    ax2.bar(workout_df["Workout Phase"], workout_df["Minutes"], color='skyblue')
    ax2.set_ylabel("Minutes")
    ax2.set_title("Time vs Workout Intensity")
    st.pyplot(fig2)
