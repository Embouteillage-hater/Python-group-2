import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
st.title("Framingham: cardiovascular outcome explorer")

# Real data instead of the dummy data
df = pd.read_csv("cvd_clean.csv")

# Widgets: each one returns the value the user picks
age_min, age_max = int(df["AGE"].min()), int(df["AGE"].max())
age_range = st.slider("Age range", age_min, age_max, (age_min, age_max))
outcome = st.selectbox("Outcome", ["DEATH", "CVD", "ANYCHD"])

# Filter the data with the widget values
data = df[df["AGE"].between(age_range[0], age_range[1])]
st.write(f"{len(data)} exams selected | event rate: {data[outcome].mean() * 100:.1f}%")

# Graph 1: histogram (matplotlib)
fig, ax = plt.subplots()
ax.hist([data.loc[data[outcome] == 0, "AGE"], data.loc[data[outcome] == 1, "AGE"]],
        bins=range(age_range[0], age_range[1] + 2), stacked=True,
        color=["teal", "orange"], label=["No event", "Event"])
ax.set_xlabel("Age (years)")
ax.set_ylabel("Number of exams")
ax.legend()
st.pyplot(fig)
plt.close(fig)

# Graph 2: scatter plot (built into Streamlit), coloured by whether the event happened
plot_data = data.sample(min(len(data), 2000), random_state=1).copy()
plot_data["Event"] = plot_data[outcome].map({0: "No", 1: "Yes"})
st.scatter_chart(plot_data, x="AGE", y="SYSBP", color="Event")