import streamlit as st
import sqlite3
import pandas as pd
import pdfplumber
import docx
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load AI model
model = SentenceTransformer("all-MiniLM-L6-v2")


st.set_page_config(page_title="AI Internship Recommendation Engine", layout="wide")
st.image("assets/banner.png", use_container_width=True)

st.title("🤖 AI-based Internship Recommendation Engine")
st.write("Find the best internships based on your resume using AI.")


menu = st.sidebar.selectbox(
    "Select Panel",
    ["Home", "User Panel", "Recruiter Panel", "Admin Panel"]
)

conn = sqlite3.connect("internships.db")
cursor = conn.cursor()

# ---------------- HOME ----------------
if menu == "Home":
    st.header("🏠 Welcome")
    st.write("""
    ### AI-Based Internship Recommendation Engine

    This application helps students find the best internships
    based on their resume using Artificial Intelligence.

    ### Features
    ✅ Resume Upload (PDF, DOCX)

    ✅ AI-based Internship Recommendation

    ✅ Recruiter Panel

    ✅ Admin Panel

    ✅ Download Recommendations

    ### Developed By
    PM Internship Recommendation Team
    """)

# ==========================
# USER PANEL
# ==========================
elif menu == "User Panel":

    st.header("👨‍🎓 User Panel")

    st.write("Upload your resume and get AI-based internship recommendations.")

    uploaded_file = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx"]
    )

    if uploaded_file:

        resume_text = ""

        # Read PDF
        if uploaded_file.name.endswith(".pdf"):
            with pdfplumber.open(uploaded_file) as pdf:
                for page in pdf.pages:
                    txt = page.extract_text()
                    if txt:
                        resume_text += txt + "\n"

        # Read DOCX
        elif uploaded_file.name.endswith(".docx"):
            document = docx.Document(uploaded_file)
            for para in document.paragraphs:
                resume_text += para.text + "\n"

        st.subheader("Resume Preview")

        st.text_area(
            "",
            resume_text,
            height=250
        )

        if st.button("🔍 Find Best Internships"):

            conn = sqlite3.connect("internships.db")
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM internships")
            internships = cursor.fetchall()

            conn.close()

            if len(internships) == 0:
                st.warning("No internships available.")
            else:

                internship_text = []

                for row in internships:
                    internship_text.append(
                        row[1] + " " +
                        row[2] + " " +
                        row[3] + " " +
                        row[4] + " " +
                        row[5]
                    )

                documents = [resume_text] + internship_text

                embeddings = model.encode(documents)

                resume_embedding = embeddings[0]

                internship_embeddings = embeddings[1:]

                scores = cosine_similarity(
                    [resume_embedding],
                    internship_embeddings
                )[0]

                ranked = sorted(
                    zip(internships, scores),
                    key=lambda x: x[1],
                    reverse=True
                )

                st.success("Top Internship Recommendations")

                csv_data = []

                for internship, score in ranked:

                    st.markdown("---")

                    st.subheader(internship[1])

                    st.write("🏢 Company :", internship[2])

                    st.write("💼 Domain :", internship[3])

                    st.write("🛠 Skills :", internship[4])

                    st.write("📝 Description")

                    st.write(internship[5])

                    st.write("🔗 Apply Link")

                    st.write(internship[6])

                    st.progress(min(float(score), 1.0))

                    st.write(f"AI Match Score : {score:.2f}")

                    csv_data.append([
                        internship[1],
                        internship[2],
                        internship[3],
                        internship[4],
                        internship[5],
                        internship[6],
                        round(float(score), 2)
                    ])

                df = pd.DataFrame(
                    csv_data,
                    columns=[
                        "Title",
                        "Company",
                        "Domain",
                        "Skills",
                        "Description",
                        "Link",
                        "Score"
                    ]
                )

                csv = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "⬇ Download CSV",
                    csv,
                    "Internship_Recommendations.csv",
                    "text/csv"
                )

# ==========================
# RECRUITER PANEL
# ==========================
elif menu == "Recruiter Panel":

    st.header("🏢 Recruiter Panel")

    tab1, tab2 = st.tabs(["➕ Add Internship", "📋 View Internships"])

    # ---------- Add Internship ----------
    with tab1:

        st.subheader("Add New Internship")

        title = st.text_input("Internship Title")
        company = st.text_input("Company Name")
        domain = st.selectbox(
            "Domain",
            [
                "Software Development",
                "Artificial Intelligence",
                "Machine Learning",
                "Data Science",
                "Cyber Security",
                "Cloud Computing",
                "Electronics",
                "Embedded Systems",
                "IoT",
                "Networking",
                "Mechanical",
                "Civil",
                "Electrical",
                "Marketing",
                "Finance",
                "HR",
                "Business Analytics",
                "Government Internship",
                "Other"
            ]
        )

        skills = st.text_input("Required Skills")
        description = st.text_area("Internship Description")
        link = st.text_input("Application Link")
        rating = st.slider("Rating", 1.0, 5.0, 4.5)

        if st.button("Add Internship"):

            if title and company and skills:

                conn = sqlite3.connect("internships.db")
                cursor = conn.cursor()

                cursor.execute("""
                INSERT INTO internships
                (title, company, domain, skills, description, link, rating)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    company,
                    domain,
                    skills,
                    description,
                    link,
                    rating
                ))

                conn.commit()
                conn.close()

                st.success("✅ Internship Added Successfully!")

            else:
                st.warning("Please fill all required fields.")

    # ---------- View Internships ----------
    with tab2:

        conn = sqlite3.connect("internships.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT id,title,company,domain,rating
        FROM internships
        """)

        rows = cursor.fetchall()

        conn.close()

        if rows:

            df = pd.DataFrame(
                rows,
                columns=[
                    "ID",
                    "Title",
                    "Company",
                    "Domain",
                    "Rating"
                ]
            )

            st.dataframe(df, use_container_width=True)

            internship_id = st.number_input(
                "Enter Internship ID to Delete",
                min_value=1,
                step=1
            )

            if st.button("Delete Internship"):

                conn = sqlite3.connect("internships.db")
                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM internships WHERE id=?",
                    (internship_id,)
                )

                conn.commit()
                conn.close()

                st.success("Internship Deleted Successfully!")

                st.rerun()

        else:
            st.info("No internships available.")

# ==========================
# ADMIN PANEL
# ==========================
elif menu == "Admin Panel":

    st.header("👨‍💼 Admin Panel")

    password = st.text_input("Enter Admin Password", type="password")

    if password == "admin123":

        st.success("Welcome Admin!")

        conn = sqlite3.connect("internships.db")
        cursor = conn.cursor()

        # Dashboard
        cursor.execute("SELECT COUNT(*) FROM internships")
        total = cursor.fetchone()[0]

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Internships", total)

        with col2:
            st.metric("Admin Status", "Online")

        st.divider()

        # Search Internship
        st.subheader("🔍 Search Internship")

        keyword = st.text_input("Search by Title / Company / Domain")

        if keyword:

            cursor.execute("""
            SELECT id,title,company,domain,rating
            FROM internships
            WHERE title LIKE ?
            OR company LIKE ?
            OR domain LIKE ?
            """,
            (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%"
            ))

            result = cursor.fetchall()

            if result:

                df = pd.DataFrame(
                    result,
                    columns=[
                        "ID",
                        "Title",
                        "Company",
                        "Domain",
                        "Rating"
                    ]
                )

                st.dataframe(df, use_container_width=True)

            else:
                st.warning("No internship found.")

        st.divider()

        # View All Internships
        st.subheader("📋 All Internships")

        cursor.execute("""
        SELECT id,title,company,domain,rating
        FROM internships
        """)

        rows = cursor.fetchall()

        if rows:

            df = pd.DataFrame(
                rows,
                columns=[
                    "ID",
                    "Title",
                    "Company",
                    "Domain",
                    "Rating"
                ]
            )

            st.dataframe(df, use_container_width=True)

        st.divider()

        # Delete Internship
        st.subheader("🗑 Delete Internship")

        delete_id = st.number_input(
            "Enter Internship ID",
            min_value=1,
            step=1
        )

        if st.button("Delete"):

            cursor.execute(
                "DELETE FROM internships WHERE id=?",
                (delete_id,)
            )

            conn.commit()

            st.success("Internship Deleted Successfully!")

            st.rerun()

        conn.close()

    elif password != "":

        st.error("Incorrect Password")