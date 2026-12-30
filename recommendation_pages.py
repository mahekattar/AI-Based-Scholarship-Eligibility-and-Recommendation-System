
import streamlit as st
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database import get_connection


def get_eligible_scholarships(student_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            ec.check_id,
            s.scholarship_id,
            s.scheme_name,
            s.description,
            s.provider_type,
            s.award_amount,
            s.deadline,
            s.official_url

        FROM eligibility_check ec

        JOIN scholarship s
            ON ec.scholarship_id = s.scholarship_id

        JOIN (
            SELECT scholarship_id, MAX(check_id) AS latest_check
            FROM eligibility_check
            WHERE student_id = %s
            GROUP BY scholarship_id
        ) latest
            ON ec.check_id = latest.latest_check

        WHERE ec.student_id = %s
        AND ec.is_eligible = 1
        AND s.is_active = 1
    """

    cursor.execute(query, (student_id, student_id))
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results


def calculate_recommendation_scores(profile, academic, scholarships):

    student_text = " ".join([
        str(profile.get("category", "")),
        str(profile.get("domicile_state", "")),
        str(academic.get("course", "")),
        str(academic.get("institution", "")),
        str(academic.get("marks", ""))
    ])

    scholarship_texts = [
        str(s.get("scheme_name", "")) + " " +
        str(s.get("description", "")) + " " +
        str(s.get("provider_type", ""))
        for s in scholarships
    ]

    documents = [student_text] + scholarship_texts

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    tfidf_matrix = vectorizer.fit_transform(documents)

    similarities = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:]
    )[0]

    scores = (similarities * 100).round(2)

    return scores


def save_recommendations(scholarships, scores):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        for rank, (scholarship, score) in enumerate(
            sorted(
                zip(scholarships, scores),
                key=lambda item: item[1],
                reverse=True
            ),
            start=1
        ):

            cursor.execute(
                """
                INSERT INTO recommendation
                (check_id, match_score, `rank`)
                VALUES (%s, %s, %s)
                """,
                (
                    scholarship["check_id"],
                    float(score),
                    rank
                )
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def show_recommendations(profile, academic):

    st.title("🤖 AI Scholarship Recommendations")

    st.write(
        "Discover scholarships ranked according to their "
        "relevance to your student profile."
    )

    if not profile or not academic:

        st.warning(
            "Please complete your Personal Information "
            "and Academic Details first."
        )
        return

    student_id = profile["student_id"]

    if st.button(
        "Generate AI Recommendations",
        use_container_width=True
    ):

        try:

            scholarships = get_eligible_scholarships(student_id)

            if not scholarships:

                st.warning(
                    "No eligible scholarships found. "
                    "Please complete Eligibility Check first."
                )
                return

            scores = calculate_recommendation_scores(
                profile,
                academic,
                scholarships
            )

            ranked = sorted(
                zip(scholarships, scores),
                key=lambda item: item[1],
                reverse=True
            )

            save_recommendations(scholarships, scores)

            st.success("Recommendations generated successfully!")

            st.subheader("Your Recommended Scholarships")

            for rank, (scholarship, score) in enumerate(
                ranked, start=1
            ):

                with st.container(border=True):

                    st.markdown(
                        f"### {rank}. {scholarship['scheme_name']}"
                    )

                    st.write(
                        f"**Provider:** {scholarship['provider_type']}"
                    )

                    st.write(
                        f"**Award Amount:** ₹{scholarship['award_amount']}"
                    )

                    st.write(
                        f"**AI Relevance Score:** {score:.2f}/100"
                    )

                    st.progress(
                        min(max(float(score) / 100, 0.0), 1.0)
                    )

                    st.caption(
                        "This score indicates text similarity and "
                        "relevance, not the probability of receiving "
                        "the scholarship."
                    )

                    if scholarship.get("deadline"):
                        st.write(
                            f"**Deadline:** {scholarship['deadline']}"
                        )

                    if scholarship.get("official_url"):
                        st.markdown(
                            f"[Visit Official Scholarship Portal]"
                            f"({scholarship['official_url']})"
                        )

        except Exception as e:

            st.error(f"Recommendation error: {e}")
