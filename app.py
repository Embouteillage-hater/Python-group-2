import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Framingham explorer", layout="wide")
st.title("Framingham: cardiovascular outcome explorer")
st.write("Choose an age range, an outcome and a group of participants in the sidebar. "
         "All numbers and charts below update automatically.")


@st.cache_data
def load_data():
    return pd.read_csv("cvd_clean.csv")


df = load_data()

# ---------- Sidebar: widgets (each one returns the value the user picks) ----------
st.sidebar.header("Choose your cohort")

age_min, age_max = int(df["AGE"].min()), int(df["AGE"].max())
age_range = st.sidebar.slider("Age range", age_min, age_max, (age_min, age_max))

outcome_names = {"CVD": "Cardiovascular disease (CVD)", "DEATH": "All-cause death (DEATH)"}
outcome = st.sidebar.selectbox("Outcome", ["CVD", "DEATH"], format_func=lambda x: outcome_names[x])

sex = st.sidebar.selectbox("Sex", ["All", "Male", "Female"])
bpmeds = st.sidebar.selectbox("Antihypertensive medication (BPMEDS)", ["All", "Taking", "Not taking"])

# ---------- Filter the data with the widget values ----------
data = df[df["AGE"].between(age_range[0], age_range[1])]

if sex == "Male":
    data = data[data["SEX"] == 1]
elif sex == "Female":
    data = data[data["SEX"] == 2]

if bpmeds == "Taking":
    data = data[data["BPMEDS"] == 1]
elif bpmeds == "Not taking":
    data = data[data["BPMEDS"] == 0]

# stop if the filters leave nothing to show
if len(data) == 0:
    st.warning("No exams match these filters. Try a wider selection.")
    st.stop()

# ---------- Summary numbers ----------
col1, col2, col3 = st.columns(3)
col1.metric("Exams", f"{len(data):,}")
col2.metric("Participants", f"{data['RANDID'].nunique():,}")
col3.metric("Event rate", f"{data[outcome].mean() * 100:.1f}%")

# ---------- Graph 1 and 2 next to each other ----------
left, right = st.columns(2)

with left:
    st.subheader("Age distribution by outcome")
    fig, ax = plt.subplots()
    ax.hist([data.loc[data[outcome] == 0, "AGE"], data.loc[data[outcome] == 1, "AGE"]],
            bins=range(age_range[0], age_range[1] + 2), stacked=True,
            color=["teal", "orange"], label=["No event", "Event"])
    ax.set_xlabel("Age (years)")
    ax.set_ylabel("Number of exams")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

with right:
    st.subheader("Event rate by antihypertensive medication")
    rate = data.groupby("BPMEDS")[outcome].mean() * 100
    rate.index = rate.index.map({0.0: "Not taking", 1.0: "Taking"})
    st.bar_chart(rate)
    st.caption("Event rate (%). People are treated because their blood pressure was already high, "
               "so a higher rate does not mean the medication causes the disease.")

# ---------- Graph 3: scatter plot, coloured by whether the event happened ----------
st.subheader("Age against a risk factor")
y_var = st.selectbox("Variable on the y-axis", ["SYSBP", "DIABP", "BMI", "TOTCHOL", "GLUCOSE", "HEARTRTE"])

plot_data = data.sample(min(len(data), 2000), random_state=1).copy()
plot_data["Event"] = plot_data[outcome].map({0: "No", 1: "Yes"})
st.scatter_chart(plot_data, x="AGE", y=y_var, color="Event")
st.caption("A random sample of at most 2,000 exams is shown to keep the chart fast.")

# ---------- Data table ----------
with st.expander("Show the first 100 selected exams"):
    st.dataframe(data.head(100))

st.caption("Data: Framingham Heart Study teaching dataset, after cleaning (prevalent disease removed, "
           "missing values imputed, outliers winsorized).")