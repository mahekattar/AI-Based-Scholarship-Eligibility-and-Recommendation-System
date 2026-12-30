
import streamlit as st
import pandas as pd
from datetime import date
from database import get_connection
from auth import create_admin_user
from eligibility_admin import show_eligibility_rules_management


# =====================================================
# CREATE NEW ADMIN ACCOUNT
# =====================================================

def show_create_admin():

    st.subheader("👤 Create New Admin Account")

    st.write(
        "Register another administrator for Scholarship Finder."
    )

    with st.form("create_admin_form"):

        email = st.text_input("Admin Email Address")

        password = st.text_input(
            "Create Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Create Admin Account",
            use_container_width=True
        )

        if submitted:

            if not email.strip() or not password or not confirm_password:
                st.error("Please fill in all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error(
                    "Password must contain at least 8 characters."
                )

            else:

                admin_user_id = st.session_state["user"]["user_id"]

                success, message = create_admin_user(
                    admin_user_id,
                    email.strip().lower(),
                    password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)


# =====================================================
# ADD NEW SCHOLARSHIP
# =====================================================

def add_scholarship(
    scheme_name,
    provider_type,
    description,
    award_amount,
    deadline,
    official_url,
    is_active
):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
            INSERT INTO scholarship
            (
                scheme_name,
                provider_type,
                description,
                award_amount,
                deadline,
                official_url,
                is_active
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                scheme_name,
                provider_type,
                description,
                award_amount,
                deadline,
                official_url,
                is_active
            )
        )

        conn.commit()

        return True, "Scholarship added successfully!"

    except Exception as e:

        conn.rollback()

        return False, str(e)

    finally:

        cursor.close()
        conn.close()


# =====================================================
# SHOW ADD NEW SCHOLARSHIP FORM
# =====================================================

def show_add_scholarship():

    st.title("🎓 Scholarship Management")

    st.write(
        "Add a new scholarship to the Scholarship Finder system."
    )

    with st.form("add_scholarship_form"):

        st.subheader("➕ Add New Scholarship")

        scheme_name = st.text_input(
            "Scholarship Name",
            placeholder="Enter scholarship name"
        )

        provider_type = st.selectbox(
            "Provider Type",
            ["Maharashtra", "Central"]
        )

        description = st.text_area(
            "Scholarship Description",
            placeholder="Enter scholarship details"
        )

        col1, col2 = st.columns(2)

        with col1:

            award_amount = st.number_input(
                "Award Amount (₹)",
                min_value=0.0,
                step=500.0
            )

        with col2:

            deadline = st.date_input(
                "Application Deadline",
                value=date.today()
            )

        official_url = st.text_input(
            "Official Website URL",
            placeholder="https://example.gov.in"
        )

        is_active = st.checkbox(
            "Activate Scholarship",
            value=True
        )

        submitted = st.form_submit_button(
            "➕ Add Scholarship",
            use_container_width=True
        )

        if submitted:

            if not scheme_name.strip():

                st.error("Please enter the scholarship name.")

            elif not description.strip():

                st.error("Please enter the scholarship description.")

            elif award_amount <= 0:

                st.error("Award amount must be greater than zero.")

            elif not official_url.startswith(("http://", "https://")):

                st.error(
                    "Please enter a valid URL starting with http:// or https://."
                )

            else:

                success, message = add_scholarship(
                    scheme_name.strip(),
                    provider_type,
                    description.strip(),
                    award_amount,
                    deadline,
                    official_url.strip(),
                    is_active
                )

                if success:
                    st.success(message)
                else:
                    st.error(
                        f"Unable to add scholarship: {message}"
                    )


# =====================================================
# GET ALL STUDENT APPLICATIONS
# =====================================================

def get_all_applications():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        query = """
            SELECT
                a.application_id,
                a.application_reference,
                a.applied_on,
                a.current_status,
                s.scheme_name,
                u.email
            FROM application a
            JOIN scholarship s
                ON a.scholarship_id = s.scholarship_id
            JOIN student_profile sp
                ON a.student_id = sp.student_id
            JOIN users u
                ON sp.user_id = u.user_id
            ORDER BY a.application_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# =====================================================
# GET APPLICATION STATUS HISTORY
# =====================================================

def get_application_history(application_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        query = """
            SELECT
                h.history_id,
                h.application_id,
                h.status,
                h.remarks,
                h.updated_at,
                u.email AS admin_email
            FROM application_status_history h
            JOIN users u
                ON h.updated_by = u.user_id
            WHERE h.application_id = %s
            ORDER BY h.updated_at DESC, h.history_id DESC
        """

        cursor.execute(query, (application_id,))

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# =====================================================
# UPDATE APPLICATION STATUS
# =====================================================

def update_application_status(
    application_id,
    status,
    remarks,
    admin_user_id
):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT current_status
            FROM application
            WHERE application_id = %s
            FOR UPDATE
            """,
            (application_id,)
        )

        application = cursor.fetchone()

        if not application:

            conn.rollback()

            return False, "Application not found."

        old_status = application["current_status"]

        if old_status == status:

            conn.rollback()

            return False, (
                "The application already has this status. "
                "No changes were made."
            )

        cursor.execute(
            """
            UPDATE application
            SET current_status = %s
            WHERE application_id = %s
            """,
            (status, application_id)
        )

        cursor.execute(
            """
            INSERT INTO application_status_history
            (application_id, updated_by, status, remarks)
            VALUES (%s, %s, %s, %s)
            """,
            (
                application_id,
                admin_user_id,
                status,
                remarks
            )
        )

        conn.commit()

        return True, "Application status updated successfully!"

    except Exception:

        conn.rollback()

        raise

    finally:

        cursor.close()
        conn.close()


# =====================================================
# ADMIN DASHBOARD OVERVIEW
# =====================================================

def show_admin_overview(applications):

    st.subheader("📊 Dashboard Overview")

    statuses = [
        "Submitted",
        "Under Review",
        "Approved",
        "Rejected"
    ]

    status_counts = {
        status: sum(
            1 for app in applications
            if app["current_status"] == status
        )
        for status in statuses
    }

    total = len(applications)

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Applications", total)

    with col2:
        st.metric("Submitted", status_counts["Submitted"])

    with col3:
        st.metric("Under Review", status_counts["Under Review"])

    with col4:
        st.metric("Approved", status_counts["Approved"])

    with col5:
        st.metric("Rejected", status_counts["Rejected"])

    st.divider()

    st.subheader("📈 Application Status Analysis")

    chart_data = pd.DataFrame({
        "Status": statuses,
        "Applications": [
            status_counts[status]
            for status in statuses
        ]
    })

    st.bar_chart(
        chart_data,
        x="Status",
        y="Applications",
        color="#927DD7"
    )

    st.divider()


# =====================================================
# APPLICATION HISTORY VIEWER
# =====================================================

def show_application_history(application_id):

    st.markdown("### 🕒 Application Status History")

    try:

        history = get_application_history(application_id)

        if not history:

            st.info(
                "No status history available for this application."
            )

            return

        for record in history:

            with st.container(border=True):

                st.write(
                    "**Status:**",
                    record["status"]
                )

                st.write(
                    "**Updated By:**",
                    record["admin_email"]
                )

                st.write(
                    "**Remarks:**",
                    record["remarks"] or "No remarks provided."
                )

                st.caption(
                    f"Updated On: {record['updated_at']}"
                )

    except Exception as e:

        st.error(
            f"Unable to load application history: {e}"
        )


# =====================================================
# ADMIN APPLICATION MANAGEMENT
# =====================================================

def show_admin_applications():

    st.title("🛡️ Admin Dashboard")

    # -------------------------------------------------
    # CREATE NEW ADMIN
    # -------------------------------------------------

    with st.expander("👤 Create New Admin Account"):

        show_create_admin()

    st.divider()

    # -------------------------------------------------
    # ADD NEW SCHOLARSHIP
    # -------------------------------------------------

    with st.expander("🎓 Add New Scholarship"):

        show_add_scholarship()

    st.divider()

    # -------------------------------------------------
    # MANAGE ELIGIBILITY RULES
    # -------------------------------------------------

    with st.expander("⚙️ Manage Eligibility Rules"):

        show_eligibility_rules_management()

    st.divider()

    # -------------------------------------------------
    # APPLICATION MANAGEMENT
    # -------------------------------------------------

    st.title("📋 Application Status Management")

    st.write(
        "View student applications and manage their application status."
    )

    try:

        applications = get_all_applications()

    except Exception as e:

        st.error(f"Unable to load applications: {e}")

        return

    show_admin_overview(applications)

    if not applications:

        st.info(
            "No student applications have been submitted yet."
        )

        return

    st.subheader("📑 All Student Applications")

    for app in applications:

        application_id = app["application_id"]

        with st.expander(
            f"Application #{application_id} - {app['scheme_name']}"
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Student Email:**")
                st.write(app["email"])

                st.write("**Reference Number:**")
                st.write(app["application_reference"])

            with col2:

                st.write("**Scholarship:**")
                st.write(app["scheme_name"])

                st.write("**Applied On:**")
                st.write(app["applied_on"])

            st.write("**Current Status:**")

            st.info(app["current_status"])

            statuses = [
                "Submitted",
                "Under Review",
                "Approved",
                "Rejected"
            ]

            current_status = app["current_status"]

            default_index = (
                statuses.index(current_status)
                if current_status in statuses
                else 0
            )

            new_status = st.selectbox(
                "Select New Status",
                statuses,
                index=default_index,
                key=f"status_{application_id}"
            )

            remarks = st.text_area(
                "Admin Remarks",
                placeholder="Enter remarks about this application...",
                key=f"remarks_{application_id}"
            )

            if st.button(
                "Update Status",
                key=f"update_{application_id}",
                use_container_width=True
            ):

                try:

                    admin_user_id = st.session_state["user"]["user_id"]

                    success, message = update_application_status(
                        application_id,
                        new_status,
                        remarks,
                        admin_user_id
                    )

                    if success:

                        st.success(message)

                        st.rerun()

                    else:

                        st.warning(message)

                except Exception as e:

                    st.error(
                        f"Error updating status: {e}"
                    )

            st.divider()

            show_application_history(application_id)

