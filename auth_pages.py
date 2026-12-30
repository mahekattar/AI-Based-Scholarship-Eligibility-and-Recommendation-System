
import streamlit as st
from auth import register_user, login_user


def show_auth_page():

    st.title("🎓 Scholarship Finder")
    st.caption("Discover opportunities. Shape your future.")

    if st.button("← Back to Home"):
        st.query_params.clear()
        st.rerun()

    st.divider()

    # Login or Registration mode
    page = st.query_params.get("mode", "login")

    # ---------------- LOGIN PAGE ----------------

    if page == "login":

        st.subheader("Welcome Back")
        st.write("Login to access your scholarship dashboard.")

        with st.form("login_form"):

            email = st.text_input("Email Address")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if not email.strip() or not password:
                    st.error("Please enter your email and password.")

                else:

                    success, user, message = login_user(
                        email.strip().lower(),
                        password
                    )

                    if success:

                        st.session_state["logged_in"] = True
                        st.session_state["user"] = user

                        st.rerun()

                    else:
                        st.error(message)

    # ---------------- REGISTRATION PAGE ----------------

    elif page == "register":

        st.subheader("Create Your Student Account")

        st.write("Register to explore scholarship opportunities.")

        with st.form("register_form"):

            email = st.text_input("Email Address")

            password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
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

                    success, message = register_user(
                        email.strip().lower(),
                        password
                    )

                    if success:
                        st.success(message)
                        st.info("Your account is created. Please login.")

                    else:
                        st.error(message)

        st.divider()

        if st.button("← Back to Login", use_container_width=True):

            st.query_params["mode"] = "login"
            st.rerun()


