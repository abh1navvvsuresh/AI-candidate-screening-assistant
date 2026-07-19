import streamlit as st
import pandas as pd
import os

from utils.pdf_reader import PDFReader
from utils.report_generator import ReportGenerator
from agents.parser_agent import ParserAgent
from agents.scoring_agent import ScoringAgent
from utils.logger import ActivityLogger

# -----------------------------------
# Page Configuration
# -----------------------------------

st.set_page_config(
    page_title="AI Candidate Screening Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Candidate Screening Assistant")

st.markdown(
    """
Upload a resume and paste a job description to evaluate candidates using a locally running Llama 3.1 model through Ollama.

### Features
- 📄 Resume Parsing
- 🧠 AI Candidate Evaluation
- 📊 Candidate Scoring
- 👤 Human Review
- 📑 PDF Report Generation
- 📜 Activity Logging
"""
)

# -----------------------------------
# Inputs
# -----------------------------------

resume = st.file_uploader(
    "📄 Upload Resume (PDF)",
    type=["pdf"]
)

job_description = st.text_area(
    "📝 Paste Job Description",
    height=250,
    placeholder="Paste the Job Description here..."
)

# -----------------------------------
# Resume Processing
# -----------------------------------

if resume is not None:

    st.success("✅ Resume uploaded successfully!")

    ActivityLogger.log(
        "Resume Uploaded",
        "Success"
    )

    try:

        resume_text = PDFReader.extract_text(resume)

        ActivityLogger.log(
            "PDF Parsed",
            "Success"
        )

        st.success("✅ PDF extracted successfully!")

        st.write(
            f"**Characters Extracted:** {len(resume_text)}"
        )

        with st.expander(
            "📄 Resume Preview",
            expanded=False
        ):

            st.text_area(
                "",
                resume_text,
                height=300
            )

        # -----------------------------------
        # Parse Resume
        # -----------------------------------

        if st.button(
            "🚀 Parse Resume",
            use_container_width=True
        ):

            if len(resume_text.strip()) == 0:

                st.error(
                    "No text could be extracted from the PDF."
                )

                st.stop()

            with st.spinner(
                "Analyzing resume using Llama 3.1..."
            ):

                parser = ParserAgent()

                parsed_resume = parser.parse_resume(
                    resume_text
                )

            ActivityLogger.log(
                "Resume Parsed",
                "Success"
            )

            st.success(
                "✅ Resume Parsed Successfully"
            )

            st.divider()

            st.header("👤 Candidate Information")

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Name:**",
                    parsed_resume.get(
                        "name",
                        "N/A"
                    )
                )

                st.write(
                    "**Email:**",
                    parsed_resume.get(
                        "email",
                        "N/A"
                    )
                )

            with col2:

                st.write(
                    "**Phone:**",
                    parsed_resume.get(
                        "phone",
                        "N/A"
                    )
                )

            st.subheader("🛠 Skills")

            skills = parsed_resume.get(
                "skills",
                []
            )

            if skills:
                for skill in skills:
                    st.success(skill)
            else:
                st.info("No skills detected.")

            st.subheader("🎓 Education")

            education = parsed_resume.get(
                "education",
                []
            )

            if education:
                for edu in education:
                    st.write("•", edu)
            else:
                st.info("No education information found.")

            st.subheader("💼 Experience")

            experience = parsed_resume.get(
                "experience",
                []
            )

            if experience:
                for exp in experience:
                    st.write("•", exp)
            else:
                st.info("No experience information found.")

            st.subheader("📁 Projects")

            projects = parsed_resume.get(
                "projects",
                []
            )

            if projects:
                for project in projects:
                    st.write("•", project)
            else:
                st.info("No projects found.")

            st.subheader("📜 Certifications")

            certifications = parsed_resume.get(
                "certifications",
                []
            )

            if certifications:
                for cert in certifications:
                    st.write("•", cert)
            else:
                st.info("No certifications found.")

            with st.expander(
                "Show Raw JSON"
            ):
                st.json(parsed_resume)

            # -----------------------------------
            # Candidate Scoring
            # -----------------------------------

            if job_description.strip() == "":

                st.warning(
                    "Please paste a Job Description to generate a candidate score."
                )

            else:

                with st.spinner(
                    "Scoring candidate against Job Description..."
                ):

                    scorer = ScoringAgent()

                    score = scorer.score_candidate(
                        parsed_resume,
                        job_description
                    )

                ActivityLogger.log(
                    "Candidate Scored",
                    "Success"
                )

                st.divider()

                st.header("📊 Candidate Evaluation")

                if "overall_score" in score:

                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric(
                            "Overall Score",
                            f"{score['overall_score']}%"
                        )

                    with col2:
                        st.metric(
                            "Skill Match",
                            f"{score['skill_match']}%"
                        )

                    with col3:
                        st.metric(
                            "Experience",
                            f"{score['experience_match']}%"
                        )

                    with col4:
                        st.metric(
                            "Education",
                            f"{score['education_match']}%"
                        )

                    st.progress(
                        score["overall_score"] / 100
                    )

                    st.subheader("✅ Matching Skills")

                    if score.get("matching_skills"):
                        for skill in score["matching_skills"]:
                            st.success(skill)
                    else:
                        st.info("No matching skills identified.")

                    st.subheader("❌ Missing Skills")

                    if score.get("missing_skills"):
                        for skill in score["missing_skills"]:
                            st.error(skill)
                    else:
                        st.success("No missing skills detected.")

                    st.subheader("💪 Strengths")

                    if score.get("strengths"):
                        if isinstance(score["strengths"], list):
                            for strength in score["strengths"]:
                                st.success(strength)
                        else:
                            st.write(score["strengths"])
                    else:
                        st.info("No strengths provided.")

                    st.subheader("⚠️ Weaknesses")

                    if score.get("weaknesses"):
                        if isinstance(score["weaknesses"], list):
                            for weakness in score["weaknesses"]:
                                st.warning(weakness)
                        else:
                            st.write(score["weaknesses"])
                    else:
                        st.info("No weaknesses provided.")

                    st.subheader("🎯 Recommendation")

                    recommendation = score.get(
                        "recommendation",
                        "Reject"
                    ).lower()

                    if recommendation == "hire":
                        st.success("🟢 HIRE")

                    elif recommendation == "consider":
                        st.warning("🟡 CONSIDER")

                    else:
                        st.error("🔴 REJECT")

                    st.info(
                        score.get(
                            "reason",
                            "No reason generated."
                        )
                    )

                    # -----------------------------------
                    # Generate PDF Report
                    # -----------------------------------

                    report_path = ReportGenerator.generate(
                        parsed_resume,
                        score
                    )

                    with open(report_path, "rb") as pdf:

                        st.download_button(
                            label="📄 Download Candidate Report",
                            data=pdf,
                            file_name="candidate_report.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )

                else:

                    st.subheader("Model Output")

                    st.json(score)

                # -----------------------------------
                # Human Review
                # -----------------------------------

                st.divider()

                st.header("👤 Human Review")

                col1, col2 = st.columns(2)

                with col1:

                    review_status = st.selectbox(
                        "Recruiter Decision",
                        [
                            "Pending",
                            "Approve",
                            "Reject"
                        ]
                    )

                with col2:

                    reviewer = st.text_input(
                        "Reviewer Name"
                    )

                review_notes = st.text_area(
                    "Recruiter Notes",
                    height=120
                )

                if st.button(
                    "💾 Save Review",
                    use_container_width=True
                ):

                    ActivityLogger.log(
                        f"Human Review ({reviewer}) - {review_status}",
                        "Completed"
                    )

                    st.success(
                        "✅ Review Saved Successfully"
                    )

                    st.write("### Review Summary")

                    st.write(
                        "**Reviewer:**",
                        reviewer if reviewer else "N/A"
                    )

                    st.write(
                        "**Decision:**",
                        review_status
                    )

                    st.write(
                        "**Notes:**",
                        review_notes if review_notes else "No notes provided."
                    )

    except Exception as e:

        st.error(
            f"❌ Error while processing the resume:\n\n{e}"
        )

# -----------------------------------
# Activity Log
# -----------------------------------

st.divider()

st.header("📜 Activity Log")

if os.path.exists("logs/activity_log.csv"):

    df = pd.read_csv(
        "logs/activity_log.csv"
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No activity has been logged yet."
    )

# -----------------------------------
# Footer
# -----------------------------------

st.markdown("---")

st.caption(
    "🤖 AI Candidate Screening Assistant"
)

st.caption(
    "Developed by Abhinav Suresh"
)

st.caption(
    "Powered by Ollama + Llama 3.1"
)