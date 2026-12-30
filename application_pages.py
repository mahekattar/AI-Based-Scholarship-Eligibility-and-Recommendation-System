
import streamlit as st
from database import get_connection
from datetime import date


# ==========================================
# GET STUDENT APPLICATIONS
# ==========================================

def get_student_applications(student_id):

    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT
                a.application_id,
                s.scheme_name,
                a.application_reference,
                a.applied_on,
                a.current_status
            FROM application a
            JOIN scholarship s
                ON a.scholarship_id = s.scholarship_id
            WHERE a.student_id = %s
            ORDER BY a.application_id DESC
        """

        cursor.execute(query, (student_id,))
        return cursor.fetchall()

    except Exception as e:
        st.error(f"Unable to load applications: {e}")
        return []

    finally:
        cursor.close()
        conn.close()


# ==========================================
# GET ELIGIBLE SCHOLARSHIPS
# ==========================================

def get_eligible_scholarships(student_id):

    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT DISTINCT
                s.scholarship_id,
                s.scheme_name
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
            ORDER BY s.scheme_name
        """

        cursor.execute(query, (student_id, student_id))
        return cursor.fetchall()

    except Exception as e:
        st.error(f"Unable to load scholarships: {e}")
        return []

    finally:
        cursor.close()
        conn.close()


# ==========================================
# SAVE APPLICATION
# ==========================================

def save_application(student_id, scholarship_id, reference, applied_on):

    conn = get_connection()

    if conn is None:
        return False, "Database connection failed."

    cursor = conn.cursor()

    try:

        # Check for an existing application
        cursor.execute(
            """
            SELECT application_id
            FROM application
            WHERE student_id = %s
              AND scholarship_id = %s
            """,
            (student_id, scholarship_id)
        )

        existing = cursor.fetchone()

        if existing:
            return False, (
                "You have already recorded an application "
                "for this scholarship."
            )

        # Insert new application
        query = """
            INSERT INTO application
            (
                student_id,
                scholarship_id,
                application_reference,
                applied_on,
                current_status
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                student_id,
                scholarship_id,
                reference,
                applied_on,
                "Submitted"
            )
        )

        conn.commit()

        return True, "Application recorded successfully!"

    except Exception as e:

        conn.rollback()

        # Handle duplicate database entries safely
        if getattr(e, "errno", None) == 1062:
            return False, (
                "You have already recorded an application "
                "for this scholarship."
            )

        return False, f"Error saving application: {e}"

    finally:
        cursor.close()
        conn.close()


# ==========================================
# APPLICATION TRACKING PAGE
# ==========================================

def show_application_tracking(profile):

    st.title("📋 Application Tracking")

    st.write(
        "Record and monitor your scholarship applications "
        "in one place."
    )

    if not profile:

        st.warning(
            "Please complete your Personal Information first."
        )
        return

    student_id = profile["student_id"]

    st.divider()

    # ======================================
    # RECORD NEW APPLICATION
    # ======================================

    st.subheader("➕ Record a Scholarship Application")

    scholarships = get_eligible_scholarships(student_id)

    if not scholarships:

        st.info(
            "No eligible scholarships found. "
            "Complete Eligibility Check first."
        )

    else:

        scholarship_options = {
            item["scheme_name"]: item["scholarship_id"]
            for item in scholarships
        }

        with st.form("application_form"):

            selected_scholarship = st.selectbox(
                "Select Scholarship",
                list(scholarship_options.keys())
            )

            reference = st.text_input(
                "Application Reference Number",
                placeholder="Enter your application ID"
            )

            applied_on = st.date_input(
                "Date of Application",
                value=date.today(),
                max_value=date.today()
            )

            submitted = st.form_submit_button(
                "Save Application",
                use_container_width=True
            )

            if submitted:

                if not reference.strip():

                    st.error(
                        "Please enter your application reference number."
                    )

                else:

                    scholarship_id = scholarship_options[
                        selected_scholarship
                    ]

                    success, message = save_application(
                        student_id,
                        scholarship_id,
                        reference.strip(),
                        applied_on
                    )

                    if success:

                        st.success(message)
                        st.rerun()

                    else:

                        if "already recorded" in message:

                            st.warning(message)

                        else:

                            st.error(message)

    # ======================================
    # DISPLAY APPLICATION HISTORY
    # ======================================

    st.divider()

    st.subheader("📑 My Applications")

    applications = get_student_applications(student_id)

    if not applications:

        st.info(
            "You have not recorded any applications yet."
        )

    else:

        st.metric(
            "Total Applications",
            len(applications)
        )

        for app in applications:

            with st.container(border=True):

                st.markdown(
                    f"### 🎓 {app['scheme_name']}"
                )

                st.write(
                    f"**Reference Number:** "
                    f"{app['application_reference']}"
                )

                st.write(
                    f"**Applied On:** {app['applied_on']}"
                )

                st.write(
                    f"**Current Status:** {app['current_status']}"
                )

