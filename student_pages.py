
import streamlit as st
from datetime import date, datetime
from database import get_connection
from scholarship_pages import show_scholarships
from eligibility_pages import show_eligibility_check
from recommendation_pages import show_recommendations
from application_pages import show_application_tracking


# ==========================================
# CUSTOM DASHBOARD DESIGN
# ==========================================

def apply_dashboard_design():
    st.markdown("""
    <style>
    .stApp {
        background: #f7f5fc;
        color: #252344;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1250px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .dashboard-hero {
        background: linear-gradient(120deg, #191936 0%, #302b61 60%, #7661b9 100%);
        padding: 38px 42px;
        border-radius: 25px;
        color: white;
        margin-bottom: 28px;
        box-shadow: 0 12px 35px rgba(38, 32, 83, 0.16);
    }

    .dashboard-hero h1 {
        color: white;
        font-size: 35px;
        font-weight: 800;
        margin: 0 0 10px 0;
    }

    .dashboard-hero p {
        color: #e1dcf6;
        font-size: 16px;
        margin: 0;
    }

    .hero-tag {
        display: inline-block;
        background: rgba(255,255,255,0.13);
        color: #e5d9ff;
        padding: 8px 15px;
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 17px;
    }

    h2, h3 {
        color: #252344 !important;
        font-weight: 750 !important;
    }

    .metric-card {
        background: white;
        border: 1px solid #ebe6f7;
        border-radius: 18px;
        padding: 21px;
        min-height: 112px;
        box-shadow: 0 5px 18px rgba(44, 35, 90, 0.045);
    }

    .metric-label {
        color: #827b9f;
        font-size: 13px;
        margin-bottom: 9px;
    }

    .metric-value {
        color: #29254c;
        font-size: 25px;
        font-weight: 800;
    }

    .metric-icon {
        font-size: 23px;
        margin-bottom: 8px;
    }

    [data-testid="stForm"] {
        background: white;
        border: 1px solid #e9e4f4;
        border-radius: 18px;
        padding: 25px;
    }

    [data-testid="stTabs"] [role="tab"] {
        color: #6e668e;
        font-weight: 650;
        padding: 13px 20px;
    }

    [data-testid="stTabs"] [aria-selected="true"] {
        color: #7055b5 !important;
        border-bottom-color: #8065c5 !important;
    }

    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stSelectbox div[data-baseweb="select"] {
        border-radius: 10px;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        background: linear-gradient(110deg, #6f59b5, #9380d1);
        color: white;
        border: none;
        border-radius: 11px;
        padding: 10px 22px;
        font-weight: 700;
        min-height: 43px;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: #51418d;
        color: white;
        border: none;
    }

    .info-card {
        background: white;
        border: 1px solid #ebe6f7;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 12px;
        min-height: 85px;
    }

    .info-label {
        color: #8982a2;
        font-size: 12px;
        margin-bottom: 7px;
    }

    .info-value {
        color: #292548;
        font-size: 16px;
        font-weight: 700;
        overflow-wrap: anywhere;
    }

    .section-note {
        color: #817a9b;
        font-size: 14px;
        margin-top: -8px;
        margin-bottom: 20px;
    }

    .footer-text {
        text-align: center;
        color: #9992ad;
        font-size: 12px;
        padding-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)


# ==========================================
# DATABASE FUNCTIONS
# ==========================================

def get_student_profile(user_id):

    connection = get_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM student_profile WHERE user_id = %s",
            (user_id,)
        )

        return cursor.fetchone()

    except Exception as e:
        st.error(f"Unable to load student profile: {e}")
        return None

    finally:
        cursor.close()
        connection.close()


def get_academic_record(student_id):

    connection = get_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT * FROM academic_record
            WHERE student_id = %s
            ORDER BY academic_id DESC
            LIMIT 1
            """,
            (student_id,)
        )

        return cursor.fetchone()

    except Exception as e:
        st.error(f"Unable to load academic details: {e}")
        return None

    finally:
        cursor.close()
        connection.close()


def save_profile(
    user_id,
    full_name,
    dob,
    gender,
    category,
    annual_income,
    domicile_state
):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT student_id FROM student_profile WHERE user_id = %s",
            (user_id,)
        )

        existing = cursor.fetchone()

        if existing:

            cursor.execute(
                """
                UPDATE student_profile
                SET full_name = %s,
                    date_of_birth = %s,
                    gender = %s,
                    category = %s,
                    annual_income = %s,
                    domicile_state = %s
                WHERE user_id = %s
                """,
                (
                    full_name,
                    dob,
                    gender,
                    category,
                    annual_income,
                    domicile_state,
                    user_id
                )
            )

        else:

            cursor.execute(
                """
                INSERT INTO student_profile
                (
                    user_id,
                    full_name,
                    date_of_birth,
                    gender,
                    category,
                    annual_income,
                    domicile_state
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    full_name,
                    dob,
                    gender,
                    category,
                    annual_income,
                    domicile_state
                )
            )

        connection.commit()

        return True, "Personal information saved successfully!"

    except Exception as e:

        connection.rollback()

        return False, f"Error saving profile: {e}"

    finally:
        cursor.close()
        connection.close()


def save_academic(
    student_id,
    institution,
    course,
    year_of_study,
    marks,
    passing_year
):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT academic_id FROM academic_record
            WHERE student_id = %s
            ORDER BY academic_id DESC
            LIMIT 1
            """,
            (student_id,)
        )

        existing = cursor.fetchone()

        if existing:

            cursor.execute(
                """
                UPDATE academic_record
                SET institution = %s,
                    course = %s,
                    year_of_study = %s,
                    marks = %s,
                    passing_year = %s
                WHERE academic_id = %s
                """,
                (
                    institution,
                    course,
                    year_of_study,
                    marks,
                    passing_year,
                    existing[0]
                )
            )

        else:

            cursor.execute(
                """
                INSERT INTO academic_record
                (
                    student_id,
                    institution,
                    course,
                    year_of_study,
                    marks,
                    passing_year
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    student_id,
                    institution,
                    course,
                    year_of_study,
                    marks,
                    passing_year
                )
            )

        connection.commit()

        return True, "Academic details saved successfully!"

    except Exception as e:

        connection.rollback()

        return False, f"Error saving academic details: {e}"

    finally:
        cursor.close()
        connection.close()


# ==========================================
# SMALL DISPLAY HELPERS
# ==========================================

def show_info_card(label, value):

    st.markdown(
        f"""
        <div class="info-card">
            <div class="info-label">{label}</div>
            <div class="info-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_metric(icon, label, value):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# STUDENT DASHBOARD
# ==========================================

def show_dashboard():

    apply_dashboard_design()

    user = st.session_state.get("user", {})
    user_id = user.get("user_id")

    if not user_id:

        st.error("Your session has expired. Please log in again.")

        if st.button("Back to Login"):

            st.session_state["logged_in"] = False
            st.session_state.pop("user", None)
            st.query_params.clear()
            st.rerun()

        return

    # Load saved information
    profile = get_student_profile(user_id)

    student_id = profile["student_id"] if profile else None

    academic = (
        get_academic_record(student_id)
        if student_id is not None else None
    )

    # Header
    header_col1, header_col2 = st.columns([5, 1])

    with header_col1:

        st.markdown(
            """
            <div style="font-size:14px;color:#8178a1;font-weight:700;
            letter-spacing:2px;">SCHOLARSHIP FINDER</div>
            """,
            unsafe_allow_html=True
        )

    with header_col2:

        if st.button("Logout", use_container_width=True):

            st.session_state["logged_in"] = False
            st.session_state.pop("user", None)
            st.query_params.clear()
            st.rerun()

    student_name = (
        profile.get("full_name")
        if profile and profile.get("full_name")
        else user.get("email", "Student")
    )

    # Hero banner
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <div class="hero-tag">✦ YOUR FUTURE STARTS HERE</div>
            <h1>Welcome, {student_name}!</h1>
            <p>
                Your education matters. Manage your profile and discover
                scholarship opportunities that match your future goals.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Dashboard metrics
    profile_status = "Completed" if profile else "Pending"
    academic_status = "Completed" if academic else "Pending"

    col1, col2, col3 = st.columns(3)

    with col1:
        show_metric("👤", "PERSONAL PROFILE", profile_status)

    with col2:
        show_metric("📚", "ACADEMIC DETAILS", academic_status)

    with col3:
        show_metric("🎓", "YOUR ROLE", "Student")

    st.write("")

    st.markdown("## Your Dashboard")

    st.markdown(
        '<div class="section-note">Manage your information and keep your profile updated.</div>',
        unsafe_allow_html=True
    )

    # ======================================
    # NAVIGATION TABS
    # ======================================

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "👤  Personal Information",
        "📚  Academic Details",
        "📊  Profile Overview",
        "🎓  View Scholarships",
        "✅  Eligibility Check",
        "🤖  AI Recommendations",
        "📋  Application Tracking"
    ])

    # ======================================
    # PERSONAL INFORMATION
    # ======================================

    with tab1:

        st.subheader("Personal Information")

        st.markdown(
            '<div class="section-note">Tell us about yourself to help identify suitable scholarships.</div>',
            unsafe_allow_html=True
        )

        existing_dob = profile.get("date_of_birth") if profile else None

        if isinstance(existing_dob, datetime):
            existing_dob = existing_dob.date()

        if not isinstance(existing_dob, date):
            existing_dob = date(2000, 1, 1)

        with st.form("personal_profile_form"):

            full_name = st.text_input(
                "Full Name",
                value=profile.get("full_name", "") if profile else ""
            )

            dob = st.date_input(
                "Date of Birth",
                value=existing_dob,
                min_value=date(1950, 1, 1),
                max_value=date.today()
            )

            gender_options = ["Female", "Male", "Other"]

            current_gender = (
                profile.get("gender", "Female")
                if profile else "Female"
            )

            gender_index = (
                gender_options.index(current_gender)
                if current_gender in gender_options else 0
            )

            gender = st.selectbox(
                "Gender",
                gender_options,
                index=gender_index
            )

            category_options = [
                "General", "OBC", "SC", "ST", "EWS", "Other"
            ]

            current_category = (
                profile.get("category", "General")
                if profile else "General"
            )

            category_index = (
                category_options.index(current_category)
                if current_category in category_options else 0
            )

            category = st.selectbox(
                "Category",
                category_options,
                index=category_index
            )

            annual_income = st.number_input(
                "Annual Family Income (₹)",
                min_value=0.0,
                max_value=100000000.0,
                value=float(profile.get("annual_income") or 0)
                if profile else 0.0,
                step=10000.0
            )

            domicile_state = st.text_input(
                "Domicile State",
                value=profile.get("domicile_state", "Maharashtra")
                if profile else "Maharashtra"
            )

            submitted = st.form_submit_button(
                "Save Personal Information",
                use_container_width=True
            )

            if submitted:

                if not full_name.strip():

                    st.error("Please enter your full name.")

                elif not domicile_state.strip():

                    st.error("Please enter your domicile state.")

                else:

                    success, message = save_profile(
                        user_id,
                        full_name.strip(),
                        dob,
                        gender,
                        category,
                        annual_income,
                        domicile_state.strip()
                    )

                    if success:

                        st.success(message)
                        st.rerun()

                    else:
                        st.error(message)

    # ======================================
    # ACADEMIC DETAILS
    # ======================================

    with tab2:

        st.subheader("Academic Information")

        st.markdown(
            '<div class="section-note">Add your current educational details for scholarship eligibility checking.</div>',
            unsafe_allow_html=True
        )

        if not profile:

            st.warning(
                "Please save your Personal Information first."
            )

        else:

            with st.form("academic_details_form"):

                institution = st.text_input(
                    "Institution / College Name",
                    value=academic.get("institution", "")
                    if academic else ""
                )

                course = st.text_input(
                    "Course Name",
                    value=academic.get("course", "")
                    if academic else ""
                )

                year_of_study = st.number_input(
                    "Year of Study",
                    min_value=1,
                    max_value=10,
                    value=int(academic.get("year_of_study") or 1)
                    if academic else 1,
                    step=1
                )

                marks = st.number_input(
                    "Marks / Percentage",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(academic.get("marks") or 0)
                    if academic else 0.0,
                    step=0.1
                )

                passing_year = st.number_input(
                    "Passing Year",
                    min_value=2000,
                    max_value=2100,
                    value=int(academic.get("passing_year") or date.today().year)
                    if academic else date.today().year,
                    step=1
                )

                academic_submitted = st.form_submit_button(
                    "Save Academic Details",
                    use_container_width=True
                )

                if academic_submitted:

                    if not institution.strip():

                        st.error("Please enter your institution name.")

                    elif not course.strip():

                        st.error("Please enter your course name.")

                    else:

                        success, message = save_academic(
                            student_id,
                            institution.strip(),
                            course.strip(),
                            int(year_of_study),
                            marks,
                            int(passing_year)
                        )

                        if success:

                            st.success(message)
                            st.rerun()

                        else:
                            st.error(message)

    # ======================================
    # PROFILE OVERVIEW
    # ======================================

    with tab3:

        st.subheader("Your Profile Overview")

        st.markdown(
            '<div class="section-note">Review the information saved in your student profile.</div>',
            unsafe_allow_html=True
        )

        if not profile:

            st.info("Your personal profile is not completed yet.")

        else:

            st.markdown("### 👤 Personal Details")

            col1, col2 = st.columns(2)

            with col1:

                show_info_card(
                    "FULL NAME",
                    profile.get("full_name") or "Not added"
                )

                show_info_card(
                    "DATE OF BIRTH",
                    str(profile.get("date_of_birth") or "Not added")
                )

                show_info_card(
                    "GENDER",
                    profile.get("gender") or "Not added"
                )

            with col2:

                show_info_card(
                    "CATEGORY",
                    profile.get("category") or "Not added"
                )

                show_info_card(
                    "ANNUAL FAMILY INCOME",
                    f"₹{float(profile.get('annual_income') or 0):,.2f}"
                )

                show_info_card(
                    "DOMICILE STATE",
                    profile.get("domicile_state") or "Not added"
                )

            st.write("")

            st.markdown("### 📚 Academic Details")

            if academic:

                col3, col4 = st.columns(2)

                with col3:

                    show_info_card(
                        "INSTITUTION",
                        academic.get("institution") or "Not added"
                    )

                    show_info_card(
                        "COURSE",
                        academic.get("course") or "Not added"
                    )

                    show_info_card(
                        "YEAR OF STUDY",
                        academic.get("year_of_study") or "Not added"
                    )

                with col4:

                    show_info_card(
                        "MARKS / PERCENTAGE",
                        f"{float(academic.get('marks') or 0):.2f}%"
                    )

                    show_info_card(
                        "PASSING YEAR",
                        academic.get("passing_year") or "Not added"
                    )

            else:

                st.info("Academic details have not been added yet.")

    # ======================================
    # VIEW SCHOLARSHIPS
    # ======================================

    with tab4:

        show_scholarships()

    # ======================================
    # ELIGIBILITY CHECK
    # ======================================

    with tab5:

        show_eligibility_check(profile, academic)

    # ======================================
    # AI RECOMMENDATIONS
    # ======================================

    with tab6:

        show_recommendations(profile, academic)

    # ======================================
    # APPLICATION TRACKING
    # ======================================

    with tab7:

        show_application_tracking(profile)

    # ======================================
    # FOOTER
    # ======================================

    st.markdown(
        """
        <div class="footer-text">
            Scholarship Finder | AI-Based Scholarship Eligibility
            and Recommendation System
        </div>
        """,
        unsafe_allow_html=True
    )
