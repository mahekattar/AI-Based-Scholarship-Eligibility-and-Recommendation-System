import streamlit as st
from datetime import date
from database import get_connection


def get_scholarships():
    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT scholarship_id, scheme_name, provider_type,
               description, award_amount, deadline, official_url
        FROM scholarship
        WHERE is_active = 1
        ORDER BY provider_type, scheme_name
    """)

    scholarships = cursor.fetchall()

    cursor.close()
    conn.close()

    return scholarships


def show_scholarships():

    st.title("Explore Scholarships")
    st.write("Discover scholarship opportunities for your education.")

    scholarships = get_scholarships()

    if not scholarships:
        st.info("No active scholarships are currently available.")
        return

    st.success(f"{len(scholarships)} scholarships available")

    provider = st.selectbox(
        "Filter by Scholarship Type",
        ["All", "Maharashtra", "Central"]
    )

    if provider != "All":
        scholarships = [
            s for s in scholarships
            if s["provider_type"] == provider
        ]

    if not scholarships:
        st.warning("No scholarships found in this category.")
        return

    for scholarship in scholarships:

        with st.container(border=True):

            st.subheader(scholarship["scheme_name"])

            st.caption(
                f'{scholarship["provider_type"]} Government Scholarship'
            )

            st.write(
                scholarship["description"] or "No description available."
            )

            col1, col2 = st.columns(2)

            amount = scholarship["award_amount"]
            deadline = scholarship["deadline"]

            col1.write(
                f"**Award Amount:** ₹{amount:,.2f}"
                if amount is not None else "**Award Amount:** Not specified"
            )

            col2.write(
                f"**Deadline:** {deadline}"
                if deadline else "**Deadline:** Not specified"
            )

            if scholarship["official_url"]:
                st.link_button(
                    "Visit Official Website",
                    scholarship["official_url"]
                )
