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
st.title("🥗 NutriMate: Personalized Diet Planner")

st.header("Enter Your Health Information")

name = st.text_input("Your Name")
age = st.number_input("Age", min_value=10, max_value=90)
gender = st.selectbox("Gender", ["Male", "Female", "Other"])
weight = st.number_input("Weight (kg)", min_value=30)
height = st.number_input("Height (cm)", min_value=100)
goal = st.selectbox("Health Goal", ["Weight Loss", "Muscle Gain", "Maintenance"])
diet_type = st.selectbox("Diet Type", ["Veg", "Non-Veg", "Vegan", "Keto"])
allergies = st.text_input("Allergies (comma-separated if any)")

if st.button("Generate Diet Plan"):
    # Collect inputs
    user_profile = {
        "Name": name,
        "Age": age,
        "Gender": gender,
        "Weight (kg)": weight,
        "Height (cm)": height,
        "Goal": goal,
        "Diet Type": diet_type,
        "Allergies": allergies
    }

    # Create prompt for LLM
    prompt = f"""
    User Profile:
    Name: {name}
    Age: {age}
    Gender: {gender}
    Weight: {weight} kg
    Height: {height} cm
    Goal: {goal}
    Diet Preference: {diet_type}
    Allergies: {allergies}

    Generate a personalized daily diet chart (Breakfast, Lunch, Dinner, Snacks) with calorie breakdown and nutritional values.
    Give advice on hydration and portion size.
    """

    response = stream_response(prompt=prompt)

    st.write("**🥗 Diet Recommendation:**")
    st.write(response)

    # Dummy visualization: Macronutrients
    macro_data = {
        "Protein": 25,
        "Carbs": 50,
        "Fats": 25
    }
    macro_df = pd.DataFrame(list(macro_data.items()), columns=["Macro", "Percentage"])

    st.write("**🍽 Macronutrient Breakdown:**")
    fig1, ax1 = plt.subplots()
    ax1.pie(macro_df["Percentage"], labels=macro_df["Macro"], autopct='%1.1f%%')
    st.pyplot(fig1)

    st.write("**📊 Nutrient Distribution:**")
    fig2, ax2 = plt.subplots()
    ax2.bar(macro_df["Macro"], macro_df["Percentage"], color="lightgreen")
    ax2.set_ylabel("Percentage (%)")
    st.pyplot(fig2)
