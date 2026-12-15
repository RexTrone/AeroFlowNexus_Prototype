import json
from pathlib import Path
from datetime import datetime


# Find our project folders
PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data"
LOG_DIR = PROJECT_DIR / "logs"


# --------------------------------------------------
# DATABASE READER
# --------------------------------------------------

def read_database(filename):
    """Read a JSON file from our simulated database."""

    filepath = DATA_DIR / filename

    if not filepath.exists():
        return []

    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# TOOL 1: GET FLIGHT INFORMATION
# --------------------------------------------------

def get_flight_details(flight_id):
    """Retrieve information about a particular flight."""

    flights = read_database("flights.json")

    for flight in flights:
        if flight["flight_id"].upper() == flight_id.upper():
            return flight

    return {
        "error": f"Flight {flight_id} was not found."
    }


# --------------------------------------------------
# TOOL 2: GET FLIGHT TASKS
# --------------------------------------------------

def get_tasks_for_flight(flight_id):
    """Retrieve operational tasks associated with a flight."""

    tasks = read_database("tasks.json")

    matching_tasks = [
        task for task in tasks
        if task["flight_id"].upper() == flight_id.upper()
    ]

    if not matching_tasks:
        return {
            "message": "No operational tasks were found.",
            "flight_id": flight_id
        }

    return matching_tasks


# --------------------------------------------------
# TOOL 3: CHECK RESOURCES
# --------------------------------------------------

def get_available_resources(department=None):
    """Retrieve available airport resources."""

    resources = read_database("resources.json")

    available = [
        resource for resource in resources
        if resource["status"] == "Available"
    ]

    if department:
        available = [
            resource for resource in available
            if resource["department"].lower()
            == department.lower()
        ]

    return available


# --------------------------------------------------
# TOOL 4: INVESTIGATE INCIDENTS
# --------------------------------------------------

def get_incidents_for_flight(flight_id):
    """Retrieve incidents connected to a flight."""

    incidents = read_database("incidents.json")

    matching_incidents = [
        incident for incident in incidents
        if incident["flight_id"].upper() == flight_id.upper()
    ]

    if not matching_incidents:
        return {
            "message": "No incidents found for this flight."
        }

    return matching_incidents


# --------------------------------------------------
# TOOL 5: GET ALL DEPARTMENT RESOURCES
# --------------------------------------------------

def get_department_resources(department):
    """Inspect all resources within a department."""

    resources = read_database("resources.json")

    matching_resources = [
        resource for resource in resources
        if resource["department"].lower()
        == department.lower()
    ]

    return matching_resources


# --------------------------------------------------
# AUDIT LOG
# --------------------------------------------------

def record_tool_activity(tool_name, arguments, result):
    """Record AI tool calls for the simulation audit trail."""

    LOG_DIR.mkdir(exist_ok=True)

    audit_file = LOG_DIR / "simulation_audit.json"

    if audit_file.exists():
        with open(audit_file, "r", encoding="utf-8") as file:
            audit_records = json.load(file)
    else:
        audit_records = []

    record = {
        "timestamp": datetime.now().isoformat(),
        "tool": tool_name,
        "arguments": arguments,
        "result": result
    }

    audit_records.append(record)

    with open(audit_file, "w", encoding="utf-8") as file:
        json.dump(
            audit_records,
            file,
            indent=2,
            ensure_ascii=False
        )