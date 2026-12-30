
import streamlit as st
from database import get_connection


# ==========================================
# GET SCHOLARSHIPS AND ELIGIBILITY RULES
# ==========================================

def get_scholarships_with_rules():

    connection = get_connection()

    if connection is None:
        return None

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                s.scholarship_id,
                s.scheme_name,
                s.provider_type,
                s.description,
                s.award_amount,
                s.deadline,
                s.official_url,
                er.rule_id,
                er.rule_type,
                er.operator,
                er.rule_value,
                er.is_mandatory
            FROM scholarship s
            LEFT JOIN eligibility_rule er
                ON s.scholarship_id = er.scholarship_id
            WHERE s.is_active = 1
            ORDER BY s.scholarship_id, er.rule_id
        """)

        return cursor.fetchall()

    except Exception as e:
        st.error(f"Unable to load scholarship rules: {e}")
        return None

    finally:
        cursor.close()
        connection.close()


# ==========================================
# COMPARE STUDENT DATA WITH RULES
# ==========================================

def compare_rule(student_value, operator, rule_value):

    if student_value is None:
        return None

    try:

        # Numeric comparisons
        if operator in ["<", ">", "<=", ">="]:

            student_value = float(student_value)
            rule_value = float(rule_value)

        else:

            student_value = str(student_value).strip().lower()
            rule_value = str(rule_value).strip().lower()

        if operator in ["=", "=="]:
            return student_value == rule_value

        elif operator == "!=":
            return student_value != rule_value

        elif operator == "<=":
            return student_value <= rule_value

        elif operator == ">=":
            return student_value >= rule_value

        elif operator == "<":
            return student_value < rule_value

        elif operator == ">":
            return student_value > rule_value

        return None

    except (ValueError, TypeError):
        return None


# ==========================================
# CHECK INDIVIDUAL SCHOLARSHIP ELIGIBILITY
# ==========================================

def evaluate_scholarship(rules, profile, academic):

    field_mapping = {
        "category": "category",
        "domicile_state": "domicile_state",
        "annual_income": "annual_income",
        "academic_marks": "marks"
    }

    explanations = []
    mandatory_results = []
    incomplete = False

    for rule in rules:

        rule_type = rule["rule_type"]
        operator = rule["operator"]
        rule_value = rule["rule_value"]
        mandatory = bool(rule["is_mandatory"])

        field_name = field_mapping.get(rule_type)

        if field_name is None:

            explanations.append(
                f"Unsupported eligibility condition: {rule_type}"
            )

            if mandatory:
                incomplete = True

            continue

        if field_name == "marks":

            student_value = (
                academic.get("marks") if academic else None
            )

        else:

            student_value = profile.get(field_name)

        result = compare_rule(
            student_value,
            operator,
            rule_value
        )

        if result is None:

            explanations.append(
                f"Missing or invalid information for {rule_type}."
            )

            if mandatory:
                incomplete = True

            continue

        condition = (
            f"{rule_type}: {student_value} "
            f"{operator} {rule_value}"
        )

        if result:

            explanations.append(
                f"✓ Condition satisfied: {condition}"
            )

        else:

            explanations.append(
                f"✗ Condition not satisfied: {condition}"
            )

        if mandatory:
            mandatory_results.append(result)

    if incomplete:
        return "Incomplete Profile", explanations

    if not mandatory_results:
        return "Criteria Not Configured", explanations

    if all(mandatory_results):
        return "Eligible", explanations

    return "Not Eligible", explanations


# ==========================================
# SAVE ELIGIBILITY RESULTS
# ==========================================

def save_eligibility_results(student_id, results):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:

        for result in results:

            cursor.execute("""
                INSERT INTO eligibility_check
                (
                    student_id,
                    scholarship_id,
                    is_eligible,
                    explanation
                )
                VALUES (%s, %s, %s, %s)
            """, (
                student_id,
                result["scholarship_id"],
                1 if result["status"] == "Eligible" else 0,
                "\n".join(result["explanations"])
            ))

        connection.commit()

        return True, "Eligibility results saved successfully!"

    except Exception as e:

        connection.rollback()

        return False, f"Unable to save results: {e}"

    finally:
        cursor.close()
        connection.close()


# ==========================================
# ELIGIBILITY CHECKING PAGE
# ==========================================

def show_eligibility_check(profile, academic):

    st.subheader("🎓 Scholarship Eligibility Checking")

    st.write(
        "Check which scholarships match your personal "
        "and academic information."
    )

    if not profile:

        st.warning(
            "Please complete your Personal Information first."
        )
        return

    if not academic:

        st.warning(
            "Please complete your Academic Details first."
        )
        return

    if st.button(
        "Check My Scholarship Eligibility",
        use_container_width=True
    ):

        scholarships = get_scholarships_with_rules()

        if scholarships is None:
            return

        if not scholarships:
            st.warning("No active scholarships found.")
            return

        # Group rules by scholarship
        grouped = {}

        for row in scholarships:

            scholarship_id = row["scholarship_id"]

            if scholarship_id not in grouped:

                grouped[scholarship_id] = {
                    "name": row["scheme_name"],
                    "provider": row["provider_type"],
                    "amount": row["award_amount"],
                    "deadline": row["deadline"],
                    "rules": []
                }

            if row["rule_id"] is not None:
                grouped[scholarship_id]["rules"].append(row)

        results = []

        for scholarship_id, scholarship in grouped.items():

            rules = scholarship["rules"]

            if not rules:

                status = "Criteria Not Configured"
                explanations = [
                    "Eligibility rules have not been added "
                    "for this scholarship."
                ]

            else:

                status, explanations = evaluate_scholarship(
                    rules,
                    profile,
                    academic
                )

            results.append({
                "scholarship_id": scholarship_id,
                "name": scholarship["name"],
                "status": status,
                "explanations": explanations
            })

        # Display results
        st.divider()

        st.markdown("### Eligibility Results")

        eligible_count = sum(
            1 for r in results if r["status"] == "Eligible"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Scholarships", len(results))
        col2.metric("Eligible", eligible_count)
        col3.metric("Not Eligible", sum(
            1 for r in results if r["status"] == "Not Eligible"
        ))

        for result in results:

            with st.expander(result["name"]):

                status = result["status"]

                if status == "Eligible":
                    st.success("You are eligible for this scholarship.")

                elif status == "Not Eligible":
                    st.error("You do not meet all mandatory conditions.")

                elif status == "Incomplete Profile":
                    st.warning("Some information needs to be completed.")

                else:
                    st.info("Eligibility criteria are not configured.")

                st.write("**Eligibility Explanation:**")

                for explanation in result["explanations"]:
                    st.write("• " + explanation)

        # Save only evaluated scholarships
        evaluated_results = [
            r for r in results
            if r["status"] in ["Eligible", "Not Eligible"]
        ]

        if evaluated_results:

            success, message = save_eligibility_results(
                profile["student_id"],
                evaluated_results
            )

            if success:
                st.success(message)
            else:
                st.error(message)

        else:
            st.info("No complete eligibility results were available to save.")
