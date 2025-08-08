import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import ollama

# Streamlit page setup
st.set_page_config(page_title="FinPlanBot", layout="centered")

# ------------------------------
# Session Variables Initialization
# ------------------------------
if "step" not in st.session_state:
    st.session_state.step = 1
if "expense_data" not in st.session_state:
    st.session_state.expense_data = pd.DataFrame(columns=["Date", "Category", "Sub-Category", "Amount", "Description"])
if "goals" not in st.session_state:
    st.session_state.goals = []

def go_to_next_step():
    st.session_state.step += 1

# ------------------------------
# Step 1: Welcome Page
# ------------------------------
if st.session_state.step == 1:
    st.title("💰 Welcome to FinPlanBot!")
    st.markdown("Your Smart Personal Finance Assistant")
    st.image("https://cdn-icons-png.flaticon.com/512/684/684908.png", width=120)

    st.subheader("👤 Tell us about yourself")
    st.session_state.name = st.text_input("Enter your Name")
    st.session_state.age = st.number_input("Age", min_value=10, max_value=100)
    st.session_state.email = st.text_input("Email (optional)")

    if st.button("Start Budgeting"):
        if st.session_state.name:
            go_to_next_step()
        else:
            st.warning("Please enter your name to continue.")

# ------------------------------
# Step 2: Budget Input Page
# ------------------------------
elif st.session_state.step == 2:
    st.title("💵 Let's Setup Your Budget")

    st.session_state.income = st.number_input("Monthly Income (₹)", min_value=0)
    st.session_state.categories = st.multiselect(
        "Preferred Expense Categories",
        ["Food", "Rent", "Transport", "Utilities", "Entertainment", "Education", "Others"],
        default=["Food", "Rent", "Transport"]
    )

    if st.button("Go to FinPlanBot"):
        if st.session_state.income > 0:
            go_to_next_step()
        else:
            st.warning("Please enter your monthly income.")

# ------------------------------
# Step 3: FinPlanBot Dashboard
# ------------------------------
elif st.session_state.step == 3:
    st.title(f"👋 Welcome, {st.session_state.name}")
    st.header("🤖 FinPlanBot Dashboard")

    convo = []

    def stream_response(prompt):
        convo.append({'role': 'user', 'content': prompt})
        response = ''
        stream = ollama.chat(model='llama3.2', messages=convo, stream=True)
        for chunk in stream:
            response += chunk['message']['content']
        convo.append({'role': 'assistant', 'content': response})
        return response

    # ------------------------------
    # 💸 Expense Tracker Agent (Improved)
    # ------------------------------
    st.subheader("💸 Expense Tracker Agent")
    st.markdown("Log your daily spending with categories like groceries, rent, utilities, etc.")

    # Category-Subcategory Map
    category_subtypes = {
        "Food": ["Groceries", "Dining Out", "Snacks"],
        "Rent": ["House Rent", "PG/Hostel", "Loan EMI"],
        "Transport": ["Fuel", "Public Transport", "Taxi"],
        "Utilities": ["Electricity", "Water Bill", "Internet", "Mobile Recharge"],
        "Entertainment": ["Streaming", "Movies", "Games"],
        "Education": ["Tuition", "Books", "Online Courses"],
        "Others": ["Medical", "Shopping", "Donations"]
    }

    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Date")
            category = st.selectbox("Category", list(category_subtypes.keys()))
        with col2:
            subtype = st.selectbox("Sub-Category", category_subtypes.get(category, []))

        amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
        description = st.text_input("Optional Description", placeholder="e.g., Paid via UPI")

        if st.form_submit_button("Log Expense"):
            new_row = pd.DataFrame([[date, category, subtype, amount, description]],
                                   columns=["Date", "Category", "Sub-Category", "Amount", "Description"])
            st.session_state.expense_data = pd.concat([st.session_state.expense_data, new_row], ignore_index=True)
            st.success(f"Expense of ₹{amount:.2f} under {subtype} logged!")
            st.info("📊 Want me to generate a budget based on your expenses?")

    # Recent expenses
    if not st.session_state.expense_data.empty:
        st.markdown("**🕒 Recent Expenses**")
        st.dataframe(st.session_state.expense_data.tail(5), use_container_width=True)

    # ------------------------------
    # 📊 Budget Generator Agent
    # ------------------------------
    if st.button("📊 Generate Budget"):
        prompt = f"""
        You are a Budget Generator Agent.
        User: {st.session_state.name}
        Monthly Income: ₹{st.session_state.income}
        Expenses: {st.session_state.expense_data.to_dict(orient='records')}

        Task: Create a weekly and monthly budget based on the user's income and expenses.
        Give savings tips and end with: "🎯 Would you like to set a savings goal now?"
        """
        st.subheader("📊 Budget Recommendation")
        st.write(stream_response(prompt))

    # ------------------------------
    # 🎯 Goal Planner Agent
    # ------------------------------
    st.subheader("🎯 Goal Planner Agent")
    with st.form("goal_form"):
        goal_name = st.text_input("Goal Name (e.g., Vacation, Emergency Fund)")
        target = st.number_input("Target Amount", min_value=100.0)
        months = st.slider("Timeline (months)", 1, 24, 6)
        if st.form_submit_button("Set Goal"):
            st.session_state.goals.append({"Goal": goal_name, "Amount": target, "Months": months})
            st.success(f"Goal '{goal_name}' set for ₹{target} in {months} months.")
            st.info("📈 Would you like to see your financial report?")

    # ------------------------------
    # 🧾 Report Generator Agent
    # ------------------------------
    if st.button("🧾 Generate Report"):
        st.subheader("🧾 Expense Summary Report")
        if st.session_state.expense_data.empty:
            st.warning("No expenses to report.")
        else:
            df = st.session_state.expense_data
            summary = df.groupby("Sub-Category")["Amount"].sum().reset_index()
            st.dataframe(summary)

            fig1, ax1 = plt.subplots()
            ax1.pie(summary["Amount"], labels=summary["Sub-Category"], autopct='%1.1f%%', startangle=90)
            ax1.set_title("Expense Breakdown")
            st.pyplot(fig1)

            fig2, ax2 = plt.subplots()
            ax2.bar(summary["Sub-Category"], summary["Amount"], color="skyblue")
            ax2.set_title("₹ Spent by Sub-Category")
            ax2.set_ylabel("Amount (₹)")
            st.pyplot(fig2)

# Footer
st.markdown("---")
st.caption("Made with ❤️ using Streamlit + Ollama + LLaMA3")
