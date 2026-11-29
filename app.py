
import streamlit as st

from src.predict import predict_candidate


st.set_page_config(
    page_title="SmartHire",
    page_icon="🎯",
    layout="wide"
)


st.title("🎯 SmartHire")
st.subheader("AI-Powered Resume and Job Description Matching")

st.write(
    "Analyze how well a candidate's resume matches "
    "a job description using machine learning."
)

st.divider()


# Input section

left, right = st.columns(2)

with left:
    st.subheader("📄 Candidate Resume")

    resume_text = st.text_area(
        "Paste the resume text",
        height=350,
        placeholder="Paste candidate resume here..."
    )

with right:
    st.subheader("💼 Job Description")

    jd_text = st.text_area(
        "Paste the job description",
        height=350,
        placeholder="Paste job description here..."
    )


st.divider()


# Prediction section

if st.button("Analyze Candidate", type="primary", use_container_width=True):

    if not resume_text.strip() or not jd_text.strip():
        st.warning("Please provide both resume and job description.")

    else:
        with st.spinner("Analyzing candidate..."):

            try:
                result = predict_candidate(
                    resume_text,
                    jd_text
                )

                st.success("Analysis completed!")

                st.divider()

                # Main result

                st.header("Candidate Evaluation")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Match Score",
                    f"{result['score']}/100"
                )

                col2.metric(
                    "Suitability",
                    result["suitability"]
                )

                col3.metric(
                    "Model Probability",
                    f"{result['top_class_probability'] * 100:.2f}%"
                )

                st.divider()

                # Probability breakdown

                st.subheader("Prediction Probability")

                probabilities = result["probabilities"]

                st.write(
                    f"Good Match: "
                    f"{probabilities['good_match'] * 100:.2f}%"
                )

                st.progress(probabilities["good_match"])

                st.write(
                    f"Potential Match: "
                    f"{probabilities['potential_match'] * 100:.2f}%"
                )

                st.progress(probabilities["potential_match"])

                st.write(
                    f"Poor Match: "
                    f"{probabilities['poor_match'] * 100:.2f}%"
                )

                st.progress(probabilities["poor_match"])

                st.divider()

                # Skills analysis

                st.header("Skills Analysis")

                skill_col1, skill_col2 = st.columns(2)

                with skill_col1:
                    st.subheader("✅ Demonstrated Skills")

                    if result["matched_skills"]:
                        st.write(", ".join(result["matched_skills"]))
                    else:
                        st.write("No demonstrated skills found.")

                    st.subheader("📝 Mentioned Skills")

                    if result["mentioned_skills"]:
                        st.write(", ".join(result["mentioned_skills"]))
                    else:
                        st.write("No additional mentioned skills.")

                with skill_col2:
                    st.subheader("❌ Missing Mandatory Requirements")

                    if result["missing_mandatory"]:
                        st.write(", ".join(map(str, result["missing_mandatory"])))
                    else:
                        st.write("No missing mandatory requirements.")

                    st.subheader("⚠️ Contradicted Requirements")

                    if result["contradicted"]:
                        st.write(", ".join(map(str, result["contradicted"])))
                    else:
                        st.write("No contradicted requirements.")

                st.divider()

                # Experience and education

                st.header("Experience & Education")

                exp_col, degree_col = st.columns(2)

                exp_col.metric(
                    "Resume Experience",
                    f"{result['experience_years']} years"
                    if result["experience_years"] is not None
                    else "Not specified"
                )

                exp_col.write(
                    f"Assessment: {result['experience_assessment']}"
                )

                degree_col.metric(
                    "Degree Level",
                    str(result["degree_level"])
                    if result["degree_level"] is not None
                    else "Not specified"
                )

                degree_col.write(
                    f"Assessment: {result['degree_assessment']}"
                )

                st.divider()

                # Detailed requirement analysis

                st.header("Detailed Requirement Analysis")

                st.dataframe(
                    result["requirements"],
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "SmartHire provides decision support, not an "
                    "automated hiring decision. Results should be "
                    "reviewed by a human recruiter."
                )

            except Exception as error:
                st.error(f"An error occurred: {error}")
