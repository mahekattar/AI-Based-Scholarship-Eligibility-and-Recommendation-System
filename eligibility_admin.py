
import streamlit as st
from database import get_connection


# =====================================================
# GET ALL SCHOLARSHIPS
# =====================================================

def get_all_scholarships():

    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT scholarship_id, scheme_name, provider_type
            FROM scholarship
            ORDER BY scheme_name
        """)

        return cursor.fetchall()

    except Exception as e:
        st.error(f"Error loading scholarships: {e}")
        return []

    finally:
        cursor.close()
        conn.close()


# =====================================================
# GET EXISTING ELIGIBILITY RULES
# =====================================================

def get_scholarship_rules(scholarship_id):

    conn = get_connection()

    if conn is None:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT rule_id, rule_type, operator,
                   rule_value, is_mandatory
            FROM eligibility_rule
            WHERE scholarship_id = %s
            ORDER BY rule_id
        """, (scholarship_id,))

        return cursor.fetchall()

    except Exception as e:
        st.error(f"Error loading eligibility rules: {e}")
        return []

    finally:
        cursor.close()
        conn.close()


# =====================================================
# ADD ELIGIBILITY RULE
# =====================================================

def add_eligibility_rule(
    scholarship_id,
    rule_type,
    operator,
    rule_value,
    is_mandatory
):

    conn = get_connection()

    if conn is None:
        return False, "Database connection failed."

    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO eligibility_rule
            (
                scholarship_id,
                rule_type,
                operator,
                rule_value,
                is_mandatory
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (
            scholarship_id,
            rule_type,
            operator,
            rule_value,
            is_mandatory
        ))

        conn.commit()

        return True, "Eligibility rule added successfully!"

    except Exception as e:
        conn.rollback()
        return False, f"Error adding rule: {e}"

    finally:
        cursor.close()
        conn.close()


# =====================================================
# DELETE ELIGIBILITY RULE
# =====================================================

def delete_eligibility_rule(rule_id):

    conn = get_connection()

    if conn is None:
        return False, "Database connection failed."

    cursor = conn.cursor()

    try:
        cursor.execute("""
            DELETE FROM eligibility_rule
            WHERE rule_id = %s
        """, (rule_id,))

        conn.commit()

        return True, "Eligibility rule deleted successfully!"

    except Exception as e:
        conn.rollback()
        return False, f"Error deleting rule: {e}"

    finally:
        cursor.close()
        conn.close()


# =====================================================
# ADMIN ELIGIBILITY RULES PAGE
# =====================================================

def show_eligibility_rules_management():

    st.title("⚙️ Eligibility Rules Management")

    st.caption(
        "Configure the conditions students must satisfy "
        "for each scholarship."
    )

    scholarships = get_all_scholarships()

    if not scholarships:
        st.warning("No scholarships found. Add a scholarship first.")
        return

    scholarship_options = {
        f"{s['scheme_name']} ({s['provider_type']})":
        s["scholarship_id"]
        for s in scholarships
    }

    selected_scholarship = st.selectbox(
        "Select Scholarship",
        list(scholarship_options.keys())
    )

    scholarship_id = scholarship_options[selected_scholarship]

    st.divider()

    st.subheader("➕ Add Eligibility Condition")

    rule_types = {
        "Category": "category",
        "Domicile State": "domicile_state",
        "Annual Family Income": "annual_income",
        "Academic Marks": "academic_marks"
    }

    selected_rule = st.selectbox(
        "Select Eligibility Condition",
        list(rule_types.keys())
    )

    rule_type = rule_types[selected_rule]

    if rule_type in ["annual_income", "academic_marks"]:
        operators = ["<=", ">=", "=", "!=", "<", ">"]
    else:
        operators = ["=", "!="]

    operator = st.selectbox(
        "Select Operator",
        operators
    )

    if rule_type == "category":
        rule_value = st.selectbox(
            "Required Category",
            ["General", "OBC", "SC", "ST", "VJNT", "SBC", "EWS", "Minority"]
        )

    elif rule_type == "domicile_state":
        rule_value = st.text_input(
            "Required Domicile State",
            placeholder="Example: Maharashtra"
        )

    elif rule_type == "annual_income":
        rule_value = st.number_input(
            "Maximum / Required Annual Income (₹)",
            min_value=0,
            value=800000,
            step=10000
        )

    else:
        rule_value = st.number_input(
            "Required Academic Marks (%)",
            min_value=0.0,
            max_value=100.0,
            value=60.0,
            step=1.0
        )

    is_mandatory = st.checkbox(
        "This condition is mandatory",
        value=True
    )

    if st.button("➕ Add Eligibility Rule", type="primary"):

        value = str(rule_value).strip()

        if not value:
            st.error("Please enter a rule value.")

        else:
            success, message = add_eligibility_rule(
                scholarship_id,
                rule_type,
                operator,
                value,
                is_mandatory
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    # =================================================
    # DISPLAY EXISTING RULES
    # =================================================

    st.subheader("📋 Existing Eligibility Conditions")

    rules = get_scholarship_rules(scholarship_id)

    if not rules:
        st.info(
            "No eligibility conditions configured for this scholarship."
        )

    else:

        for rule in rules:

            col1, col2 = st.columns([5, 1])

            with col1:

                st.write(
                    f"**{rule['rule_type'].replace('_', ' ').title()}** "
                    f"{rule['operator']} **{rule['rule_value']}**"
                )

                if rule["is_mandatory"]:
                    st.caption("Mandatory condition")
                else:
                    st.caption("Optional condition")

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_rule_{rule['rule_id']}"
                ):

                    success, message = delete_eligibility_rule(
                        rule["rule_id"]
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
