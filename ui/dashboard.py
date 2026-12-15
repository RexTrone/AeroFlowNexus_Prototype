import streamlit as st
import pandas as pd

from ui.components import (
    render_brand_header,
    render_section_header,
)


# =========================================================
# HELPER: READ DICTIONARY VALUES WITHOUT KEY CASE ISSUES
# =========================================================

def get_value(data, *possible_keys, default=None):
    """
    Search for a value using multiple possible dictionary keys.
    This helps handle slightly different JSON key formats.
    """

    if not isinstance(data, dict):
        return default

    # Direct key lookup
    for key in possible_keys:
        if key in data:
            return data[key]

    # Case-insensitive lookup
    lower_keys = {
        str(key).lower(): value
        for key, value in data.items()
    }

    for key in possible_keys:
        if str(key).lower() in lower_keys:
            return lower_keys[str(key).lower()]

    return default


def safe_number(value, default=0):
    """Convert a value into a number safely."""

    try:
        if value is None:
            return default

        return float(value)

    except (TypeError, ValueError):
        return default


def format_number(value):
    """Format numerical values for display."""

    try:
        number = float(value)

        if number.is_integer():
            return str(int(number))

        return str(round(number, 1))

    except (TypeError, ValueError):
        return str(value)


# =========================================================
# HELPER: HTML CARD
# =========================================================

def render_html_card(title, value, subtitle, accent="#38BDF8"):
    st.html(
        f"""
        <div style="
            background: #111C2E;
            border: 1px solid #23334A;
            border-left: 4px solid {accent};
            border-radius: 12px;
            padding: 18px;
            min-height: 115px;
        ">
            <div style="
                color: #94A3B8;
                font-size: 13px;
                font-weight: 600;
            ">
                {title}
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 30px;
                font-weight: 800;
                margin-top: 8px;
            ">
                {value}
            </div>

            <div style="
                color: #94A3B8;
                font-size: 12px;
                margin-top: 5px;
            ">
                {subtitle}
            </div>
        </div>
        """
    )


# =========================================================
# HELPER: SIMULATION BANNER
# =========================================================

def render_simulation_banner():
    st.html(
        """
        <div style="
            background: #332514;
            border: 1px solid #92400E;
            border-radius: 10px;
            padding: 12px 16px;
            color: #FCD34D;
            margin-bottom: 20px;
        ">
            <b>SIMULATION MODE</b>
            <span style="color: #FDE68A;">
                &nbsp; All airport data, operational events and actions
                displayed here are simulated.
            </span>
        </div>
        """
    )


# =========================================================
# HELPER: INCIDENT CARD
# =========================================================

def render_incident_card(incident):
    incident_id = get_value(
        incident,
        "incident_id",
        "id",
        "Incident_ID",
        default="INCIDENT"
    )

    flight_id = get_value(
        incident,
        "flight_id",
        "Flight_ID",
        default="Unknown flight"
    )

    title = get_value(
        incident,
        "title",
        "incident_title",
        "name",
        default="Operational disruption"
    )

    description = get_value(
        incident,
        "description",
        "details",
        "issue",
        default="No description available."
    )

    severity = str(
        get_value(
            incident,
            "severity",
            "priority",
            default="Medium"
        )
    ).upper()

    if severity in ["HIGH", "CRITICAL"]:
        accent = "#F87171"
        badge_background = "#451A1A"
        badge_color = "#FCA5A5"

    elif severity == "MEDIUM":
        accent = "#FBBF24"
        badge_background = "#422D0B"
        badge_color = "#FDE68A"

    else:
        accent = "#38BDF8"
        badge_background = "#102D43"
        badge_color = "#7DD3FC"

    st.html(
        f"""
        <div style="
            background: #111C2E;
            border: 1px solid #23334A;
            border-left: 4px solid {accent};
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 12px;
        ">

            <div style="
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 8px;
            ">
                <span style="
                    color: #67E8F9;
                    font-weight: 700;
                    font-size: 13px;
                ">
                    {incident_id} &nbsp; | &nbsp; {flight_id}
                </span>

                <span style="
                    background: {badge_background};
                    color: {badge_color};
                    padding: 4px 10px;
                    border-radius: 20px;
                    font-size: 11px;
                    font-weight: bold;
                ">
                    {severity}
                </span>
            </div>

            <div style="
                color: #F8FAFC;
                font-size: 17px;
                font-weight: 700;
                margin-top: 10px;
            ">
                {title}
            </div>

            <div style="
                color: #94A3B8;
                font-size: 13px;
                margin-top: 8px;
                line-height: 1.5;
            ">
                {description}
            </div>
        </div>
        """
    )


# =========================================================
# FLIGHT OPERATIONS BOARD
# =========================================================

def render_flight_board(flights):
    render_section_header(
        "Flight Operations Board",
        "Overview of monitored flights and their operational status."
    )

    flight_rows = []

    for flight in flights:

        flight_id = get_value(
            flight,
            "flight_id",
            "Flight_ID",
            "id",
            default="N/A"
        )

        airline = get_value(
            flight,
            "airline",
            "airline_name",
            default="AeroX Airways"
        )

        origin = get_value(
            flight,
            "origin",
            "departure_airport",
            default="N/A"
        )

        destination = get_value(
            flight,
            "destination",
            "arrival_airport",
            default="N/A"
        )

        gate = get_value(
            flight,
            "gate",
            "gate_id",
            default="N/A"
        )

        status = get_value(
            flight,
            "status",
            "flight_status",
            default="Unknown"
        )

        delay = get_value(
            flight,
            "delay_minutes",
            "delay",
            default=0
        )

        scheduled_arrival = get_value(
            flight,
            "scheduled_arrival",
            "arrival_time",
            default="N/A"
        )

        scheduled_departure = get_value(
            flight,
            "scheduled_departure",
            "departure_time",
            default="N/A"
        )

        flight_rows.append({
            "Flight": flight_id,
            "Airline": airline,
            "Origin": origin,
            "Destination": destination,
            "Gate": gate,
            "Status": status,
            "Delay (min)": delay,
            "Scheduled Arrival": scheduled_arrival,
            "Scheduled Departure": scheduled_departure,
        })

    if flight_rows:
        df = pd.DataFrame(flight_rows)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No flight records are currently available.")


# =========================================================
# RESOURCE AVAILABILITY
# =========================================================

def render_resource_summary(resources):
    render_section_header(
        "Resource Availability",
        "Current availability across operational departments."
    )

    available_resources = []

    for resource in resources:

        status = str(
            get_value(
                resource,
                "status",
                "availability",
                default=""
            )
        ).lower()

        if status in [
            "available",
            "free",
            "idle",
            "ready"
        ]:
            available_resources.append(resource)

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Resources",
            len(resources)
        )

    with col2:
        st.metric(
            "Available Resources",
            len(available_resources)
        )

    if resources:

        resource_rows = []

        for resource in resources:

            resource_id = get_value(
                resource,
                "resource_id",
                "id",
                "Resource_ID",
                default="N/A"
            )

            name = get_value(
                resource,
                "name",
                "resource_name",
                default=resource_id
            )

            department = get_value(
                resource,
                "department",
                "type",
                default="Unknown"
            )

            status = get_value(
                resource,
                "status",
                "availability",
                default="Unknown"
            )

            assigned_flight = get_value(
                resource,
                "assigned_flight",
                "flight_id",
                "assignment",
                default="None"
            )

            resource_rows.append({
                "Resource": resource_id,
                "Name": name,
                "Department": department,
                "Status": status,
                "Assignment": assigned_flight,
            })

        st.dataframe(
            pd.DataFrame(resource_rows),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No resource information available.")


# =========================================================
# AI INVESTIGATION
# =========================================================

def render_ai_investigation(investigate_operations):
    render_section_header(
        "AI Operations Intelligence",
        "Investigate operational disruptions using the AI orchestrator."
    )

    st.html(
        """
        <div style="
            background: #102D43;
            border: 1px solid #155E75;
            border-radius: 10px;
            padding: 14px;
            margin-bottom: 15px;
        ">
            <div style="
                color: #67E8F9;
                font-weight: bold;
            ">
                AI ORCHESTRATOR
            </div>

            <div style="
                color: #BAE6FD;
                font-size: 13px;
                margin-top: 5px;
            ">
                The AI investigates the request by using approved
                operational tools and the simulated airport database.
                Investigation does not execute operational actions.
            </div>
        </div>
        """
    )

    with st.form("ai_investigation_form"):

        user_request = st.text_area(
            "Investigation request",
            value=(
                "Investigate the disruption affecting AX218. "
                "Identify the delayed tasks, unavailable resources, "
                "dependencies, and possible recovery options."
            ),
            height=120
        )

        submit_investigation = st.form_submit_button(
            "Run AI Investigation",
            use_container_width=True
        )

    if submit_investigation:

        if not user_request.strip():
            st.warning("Please enter an investigation request.")

        else:

            with st.spinner(
                "AI is investigating the operational situation..."
            ):

                try:

                    result = investigate_operations(
                        user_request.strip()
                    )

                    st.session_state["last_ai_result"] = result

                except Exception as error:

                    st.error(
                        "The AI investigation failed. "
                        "Check the terminal for additional details."
                    )

                    st.exception(error)

    # Display most recent investigation result
    result = st.session_state.get("last_ai_result")

    if result:

        st.markdown("#### Investigation Results")

        if isinstance(result, dict):

            report = get_value(
                result,
                "report",
                "response",
                "analysis",
                "message",
                default=None
            )

            if report is not None:
                st.markdown(str(report))

            else:
                st.json(result)

            # Tool activity
            tool_activity = get_value(
                result,
                "tool_activity",
                "tools_used",
                "activity",
                default=[]
            )

            if tool_activity:

                st.markdown("#### Investigation Tool Trace")

                for index, activity in enumerate(
                    tool_activity,
                    start=1
                ):

                    if isinstance(activity, dict):

                        tool_name = get_value(
                            activity,
                            "tool",
                            "tool_name",
                            "name",
                            default=f"Tool {index}"
                        )

                        arguments = get_value(
                            activity,
                            "arguments",
                            "input",
                            "args",
                            default={}
                        )

                        tool_result = get_value(
                            activity,
                            "result",
                            "output",
                            default=None
                        )

                        with st.expander(
                            f"{index}. {tool_name}"
                        ):

                            st.markdown("**Arguments**")
                            st.json(arguments)

                            st.markdown("**Returned data**")
                            st.write(tool_result)

                    else:

                        with st.expander(
                            f"{index}. Tool activity"
                        ):
                            st.write(activity)

        else:

            st.write(result)


# =========================================================
# MAIN DASHBOARD
# =========================================================

def render_dashboard(
    flights,
    tasks,
    resources,
    incidents,
    investigate_operations
):

    # Brand
    render_brand_header()

    st.markdown(
        "Monitor airport operations, disruptions, resources, "
        "and AI-assisted recovery intelligence."
    )

    render_simulation_banner()

    # -----------------------------------------------------
    # KPI SECTION
    # -----------------------------------------------------

    total_flights = len(flights)

    delayed_flights = 0

    for flight in flights:

        delay = safe_number(
            get_value(
                flight,
                "delay_minutes",
                "delay",
                default=0
            )
        )

        if delay > 0:
            delayed_flights += 1

    active_incidents = len(incidents)

    available_resources = 0

    for resource in resources:

        status = str(
            get_value(
                resource,
                "status",
                "availability",
                default=""
            )
        ).lower()

        if status in [
            "available",
            "free",
            "idle",
            "ready"
        ]:
            available_resources += 1

    st.markdown("### Operational Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_html_card(
            "FLIGHTS MONITORED",
            total_flights,
            "Flights in simulation",
            "#38BDF8"
        )

    with col2:
        render_html_card(
            "DELAYED FLIGHTS",
            delayed_flights,
            "Flights reporting a delay",
            "#FBBF24"
        )

    with col3:
        render_html_card(
            "ACTIVE INCIDENTS",
            active_incidents,
            "Operational disruptions",
            "#F87171"
        )

    with col4:
        render_html_card(
            "AVAILABLE RESOURCES",
            available_resources,
            "Ready for assignment",
            "#34D399"
        )

    st.markdown("---")

    # -----------------------------------------------------
    # INCIDENT SECTION
    # -----------------------------------------------------

    render_section_header(
        "Disruption Watch",
        "Incidents requiring operational attention."
    )

    if incidents:

        incident_columns = st.columns(2)

        for index, incident in enumerate(incidents):

            with incident_columns[index % 2]:
                render_incident_card(incident)

    else:
        st.success("No active incidents detected.")

    st.markdown("---")

    # -----------------------------------------------------
    # FLIGHT BOARD
    # -----------------------------------------------------

    render_flight_board(flights)

    st.markdown("---")

    # -----------------------------------------------------
    # RESOURCES
    # -----------------------------------------------------

    render_resource_summary(resources)

    st.markdown("---")

    # -----------------------------------------------------
    # AI INVESTIGATION
    # -----------------------------------------------------

    render_ai_investigation(
        investigate_operations
    )