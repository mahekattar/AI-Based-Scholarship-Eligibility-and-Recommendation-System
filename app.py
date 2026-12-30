
import streamlit as st
from auth_pages import show_auth_page
from student_pages import show_dashboard
from admin_pages import show_admin_applications


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Scholarship Finder",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =====================================================
# SESSION MANAGEMENT
# =====================================================

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False


# =====================================================
# ROLE-BASED DASHBOARD
# =====================================================

def show_user_dashboard():

    user = st.session_state.get("user", {})
    role = str(user.get("role", "")).lower()

    if role == "admin":

        st.title("🎓 Admin Dashboard")
        st.write("Welcome to Scholarship Finder Admin Panel.")

        st.divider()

        if st.button("Logout"):

            st.session_state["logged_in"] = False
            st.session_state.pop("user", None)

            st.query_params.clear()
            st.rerun()

        show_admin_applications()

    elif role == "student":

        show_dashboard()

    else:

        st.error("User role not found. Please log in again.")

        if st.button("Back to Login"):

            st.session_state["logged_in"] = False
            st.session_state.pop("user", None)

            st.query_params.clear()
            st.query_params["page"] = "auth"
            st.query_params["mode"] = "login"

            st.rerun()


# =====================================================
# AUTHENTICATION AND DASHBOARD ROUTING
# =====================================================

if st.query_params.get("page") == "auth":

    if st.session_state["logged_in"]:
        show_user_dashboard()

    else:
        show_auth_page()

    st.stop()


# =====================================================
# SHOW DASHBOARD IF USER IS LOGGED IN
# =====================================================

if st.session_state["logged_in"]:

    show_user_dashboard()
    st.stop()


# =====================================================
# HOMEPAGE NAVIGATION STYLING
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #F7F6FC;
}

div[data-testid="stButton"] button {
    background-color: white;
    color: #51427F;
    border: 1px solid #DCD5F0;
    border-radius: 12px;
    height: 48px;
    font-weight: 700;
}

div[data-testid="stButton"] button:hover {
    background-color: #8C75D1;
    color: white;
    border-color: #8C75D1;
}

div[data-testid="stHorizontalBlock"] {
    align-items: center;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HOMEPAGE NAVIGATION BUTTONS
# =====================================================

col1, col2, col3 = st.columns([7, 1, 1])


# SCHOLARSHIP FINDER HEADING
# Using native Streamlit components to avoid raw HTML.

with col1:

    st.title("🎓 Scholarship Finder")
    st.caption("Discover opportunities. Shape your future.")


# LOGIN BUTTON

with col2:

    if st.button("Login", use_container_width=True):

        st.query_params["page"] = "auth"
        st.query_params["mode"] = "login"

        st.rerun()


# REGISTER BUTTON

with col3:

    if st.button("Register", use_container_width=True):

        st.query_params["page"] = "auth"
        st.query_params["mode"] = "register"

        st.rerun()


# =====================================================
# HOMEPAGE CONTENT
# =====================================================

st.components.v1.html("""
<!DOCTYPE html>
<html>
<head>

<meta charset="UTF-8">

<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    background: #F7F6FC;
    color: #252442;
    font-family: 'DM Sans', sans-serif;
}

.page {
    max-width: 1250px;
    margin: auto;
    padding: 10px 25px 35px;
}


/* HERO SECTION */

.hero {
    display: grid;
    grid-template-columns: 1.05fr .95fr;
    align-items: center;
    gap: 35px;
    min-height: 430px;
    padding: 48px;
    border-radius: 28px;
    overflow: hidden;

    background: linear-gradient(
        120deg,
        #171A38 0%,
        #302E61 60%,
        #554581 100%
    );

    box-shadow: 0 18px 45px rgba(35,29,77,.16);
}

.hero-content {
    position: relative;
}

.eyebrow {
    display: inline-block;
    color: #D5C9FF;
    background: rgba(255,255,255,.09);
    border: 1px solid rgba(255,255,255,.15);
    border-radius: 30px;
    padding: 9px 16px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 24px;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 46px;
    line-height: 1.2;
    color: white;
    margin-bottom: 20px;
}

.hero h1 span {
    color: #C8B8FF;
}

.hero p {
    color: #E0DDF2;
    font-size: 15px;
    line-height: 1.9;
    max-width: 490px;
}

.hero-note {
    color: #D1C4FF;
    font-size: 12px;
    font-weight: 600;
    margin-top: 24px;
}


/* IMAGE */

.hero-image-wrap {
    position: relative;
    width: 100%;
}

.hero-image {
    display: block;
    width: 100%;
    height: 320px;
    object-fit: cover;
    object-position: center;
    border: none;
    border-radius: 22px;
    box-shadow: 0 18px 40px rgba(0,0,0,.20);
}

.floating-card {
    position: absolute;
    left: -18px;
    bottom: 18px;
    background: white;
    padding: 16px 20px;
    border-radius: 15px;
    box-shadow: 0 10px 30px rgba(0,0,0,.18);
    color: #29264C;
    font-size: 12px;
    font-weight: 800;
}

.floating-card small {
    display: block;
    color: #8D7BD1;
    font-size: 11px;
    font-weight: 500;
    margin-top: 5px;
}


/* SECTIONS */

.section {
    margin-top: 48px;
    margin-bottom: 22px;
}

.section-label {
    color: #927DD7;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.5px;
}

.section h2 {
    color: #242344;
    font-size: 28px;
    font-weight: 800;
    margin-top: 8px;
}

.section p {
    color: #85829B;
    font-size: 14px;
    margin-top: 8px;
}


/* STATISTICS */

.stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}

.stat-card {
    background: white;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #EBE7F7;
    box-shadow: 0 7px 22px rgba(40,35,90,.04);
}

.stat-icon {
    font-size: 25px;
    margin-bottom: 12px;
}

.stat-number {
    color: #6653A7;
    font-size: 27px;
    font-weight: 800;
}

.stat-title {
    color: #77758D;
    font-size: 13px;
    margin-top: 5px;
}


/* FEATURES */

.features {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
}

.feature-card {
    background: white;
    border: 1px solid #EBE7F7;
    padding: 27px 24px;
    border-radius: 20px;
    min-height: 205px;
    box-shadow: 0 8px 25px rgba(40,35,90,.045);
    transition: .3s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 30px rgba(40,35,90,.10);
}

.feature-icon {
    background: #F0ECFF;
    width: 53px;
    height: 53px;
    border-radius: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    margin-bottom: 18px;
}

.feature-card h3 {
    color: #29264C;
    font-size: 18px;
    margin-bottom: 10px;
}

.feature-card p {
    color: #85829B;
    font-size: 13px;
    line-height: 1.8;
}


/* STEPS */

.steps {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
}

.step-card {
    background: white;
    border: 1px solid #EBE7F7;
    border-radius: 18px;
    padding: 23px 18px;
    min-height: 145px;
}

.step-number {
    color: #927DD7;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1px;
}

.step-card h4 {
    color: #29264C;
    font-size: 16px;
    margin-top: 13px;
    margin-bottom: 8px;
}

.step-card p {
    color: #85829B;
    font-size: 12px;
    line-height: 1.7;
}


/* CTA */

.cta {
    background: linear-gradient(110deg, #222344, #5B4A91);
    border-radius: 23px;
    padding: 42px 25px;
    margin-top: 48px;
    text-align: center;
}

.cta h2 {
    color: white;
    font-size: 26px;
}

.cta p {
    color: #DED9F3;
    font-size: 14px;
    line-height: 1.8;
    margin-top: 12px;
}


/* FOOTER */

.footer {
    text-align: center;
    padding: 35px 10px 10px;
    color: #9692AA;
    font-size: 12px;
    line-height: 2;
}

.footer strong {
    color: #62529B;
}


/* RESPONSIVE */

@media(max-width: 750px) {

    .page {
        padding: 10px 15px;
    }

    .hero {
        grid-template-columns: 1fr;
        padding: 30px 24px;
    }

    .hero h1 {
        font-size: 35px;
    }

    .hero-image {
        height: 240px;
    }

    .floating-card {
        left: 10px;
    }

    .stats, .features {
        grid-template-columns: 1fr;
    }

    .steps {
        grid-template-columns: repeat(2, 1fr);
    }

}

</style>
</head>

<body>

<div class="page">

    <!-- HERO SECTION -->

    <section class="hero">

        <div class="hero-content">

            <div class="eyebrow">
                ✦ YOUR FUTURE STARTS HERE
            </div>

            <h1>
                Discover the Right<br>
                <span>Scholarship.</span><br>
                Build Your Future.
            </h1>

            <p>
                Explore Maharashtra and Central Government scholarships.
                Find opportunities that match your academic profile,
                eligibility and educational goals.
            </p>

            <div class="hero-note">
                ✧ Smarter scholarship discovery starts here
            </div>

        </div>

        <div class="hero-image-wrap">

            <img
                class="hero-image"
                src="https://images.unsplash.com/photo-1523580494863-6f3031224c94?auto=format&fit=crop&w=1000&q=85"
                alt="University students"
            >

            <div class="floating-card">
                🎓 Your Education Matters
                <small>Discover your opportunities</small>
            </div>

        </div>

    </section>


    <!-- STATISTICS -->

    <div class="section">

        <div class="section-label">AT A GLANCE</div>

        <h2>Your scholarship journey, simplified</h2>

        <p>
            Everything you need to discover suitable scholarship opportunities.
        </p>

    </div>

    <div class="stats">

        <div class="stat-card">
            <div class="stat-icon">🎯</div>
            <div class="stat-number">01</div>
            <div class="stat-title">Eligibility Analysis</div>
        </div>

        <div class="stat-card">
            <div class="stat-icon">✨</div>
            <div class="stat-number">02</div>
            <div class="stat-title">Smart Recommendations</div>
        </div>

        <div class="stat-card">
            <div class="stat-icon">📋</div>
            <div class="stat-number">03</div>
            <div class="stat-title">Application Tracking</div>
        </div>

    </div>


    <!-- FEATURES -->

    <div class="section">

        <div class="section-label">WHAT WE OFFER</div>

        <h2>Everything you need, in one place</h2>

        <p>
            A simple and intelligent way to explore scholarship opportunities.
        </p>

    </div>

    <div class="features">

        <div class="feature-card">

            <div class="feature-icon">🎯</div>

            <h3>Eligibility Check</h3>

            <p>
                Check scholarships based on your category,
                family income, academic details and eligibility criteria.
            </p>

        </div>

        <div class="feature-card">

            <div class="feature-icon">✨</div>

            <h3>AI Recommendations</h3>

            <p>
                Explore ranked scholarship suggestions based on
                your profile and matching eligibility criteria.
            </p>

        </div>

        <div class="feature-card">

            <div class="feature-icon">📋</div>

            <h3>Application Tracking</h3>

            <p>
                Record your application reference and keep track
                of the status you update.
            </p>

        </div>

    </div>


    <!-- HOW IT WORKS -->

    <div class="section">

        <div class="section-label">GET STARTED</div>

        <h2>Four simple steps to get started</h2>

        <p>Your scholarship discovery journey begins here.</p>

    </div>

    <div class="steps">

        <div class="step-card">
            <div class="step-number">STEP 01</div>
            <h4>Create Profile</h4>
            <p>Enter your personal and academic information.</p>
        </div>

        <div class="step-card">
            <div class="step-number">STEP 02</div>
            <h4>Check Eligibility</h4>
            <p>Find scholarships matching your profile.</p>
        </div>

        <div class="step-card">
            <div class="step-number">STEP 03</div>
            <h4>Get Recommendations</h4>
            <p>Explore your ranked scholarship matches.</p>
        </div>

        <div class="step-card">
            <div class="step-number">STEP 04</div>
            <h4>Track Applications</h4>
            <p>Record and follow your applications.</p>
        </div>

    </div>


    <!-- CTA -->

    <div class="cta">

        <h2>Make Your Educational Dreams Possible.</h2>

        <p>
            Discover scholarship opportunities that match your goals.<br>
            Take the first step towards your brighter future.
        </p>

    </div>


    <!-- FOOTER -->

    <div class="footer">

        <strong>🎓 Scholarship Finder</strong><br>

        AI-Based Scholarship Eligibility and Recommendation System<br>

        Empowering students through smarter scholarship discovery.<br>

        © 2026 Scholarship Finder. All rights reserved.

    </div>

</div>

</body>
</html>
""", height=2300, scrolling=True)

