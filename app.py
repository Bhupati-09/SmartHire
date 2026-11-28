import streamlit as st
from model import predict

st.set_page_config(page_title="SmartHire | Phase 1 Skeleton", page_icon="🎯", layout="centered")

st.title("🎯 SmartHire — Candidate Screening")
st.caption("Phase 1 Working Skeleton: End-to-End Prediction Pipeline")

with st.form("candidate_form"):
    st.subheader("Candidate Profile")
    years_exp = st.number_input("Years of Experience", min_value=0.0, max_value=40.0, value=2.5, step=0.5)
    education = st.selectbox("Highest Education", options=["Bachelors", "Masters", "PhD", "Other"])
    skills_text = st.text_area(
        "Skills / Resume Summary",
        placeholder="e.g., Proficient in Python, SQL, Streamlit, and Machine Learning...",
        height=120
    )

    submitted = st.form_submit_button("Evaluate Candidate")

if submitted:
    if not skills_text.strip():
        st.warning("Please enter at least a few skills or resume notes to run a prediction.")
    else:
        with st.spinner("Evaluating candidate profile..."):
            result = predict(
                skills_text=skills_text,
                years_exp=years_exp,
                education=education
            )

        st.divider()
        col1, col2 = st.columns(2)
        col1.metric("Screening Decision", result["decision"])
        col2.metric("Match Score", f"{result['match_score']}%")

        if result["matched_skills"]:
            st.write("**Matched Keywords:**", ", ".join(result["matched_skills"]))
        else:
            st.write("**Matched Keywords:** None detected")

        with st.expander("Pipeline Raw JSON Output"):
            st.json(result)