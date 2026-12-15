import json
import os

from groq import Groq
from dotenv import load_dotenv

from tools.operations_tools import (
    get_flight_details,
    get_tasks_for_flight,
    get_available_resources,
    get_incidents_for_flight,
    get_department_resources,
    record_tool_activity
)


# --------------------------------------------------
# JSON SAFETY HELPER
# --------------------------------------------------

def make_json_safe(data):
    """Convert Python data into JSON-compatible structures."""

    return json.loads(
        json.dumps(
            data,
            default=lambda value: (
                list(value) if isinstance(value, set)
                else str(value)
            )
        )
    )


# --------------------------------------------------
# 1. LOAD CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# --------------------------------------------------
# 2. CREATE GROQ CLIENT
# --------------------------------------------------

def create_groq_client():

    if not API_KEY:
        raise ValueError(
            "Groq API key is missing from the .env file."
        )

    return Groq(api_key=API_KEY)


# --------------------------------------------------
# 3. DEFINE AI-AVAILABLE TOOLS
# --------------------------------------------------

TOOLS = [

    {
        "type": "function",
        "function": {
            "name": "get_flight_details",
            "description": (
                "Retrieve detailed information about a specific "
                "flight, including its schedule, delay, gate, "
                "and turnaround status."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_id": {
                        "type": "string",
                        "description": "Flight identifier, e.g. AX218"
                    }
                },
                "required": ["flight_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_tasks_for_flight",
            "description": (
                "Retrieve operational tasks for a flight, "
                "including task status, department, delay, "
                "dependencies, and assigned team."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_id": {
                        "type": "string",
                        "description": "Flight identifier"
                    }
                },
                "required": ["flight_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_available_resources",
            "description": (
                "Get resources that are currently available, optionally filtered by department."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "department": {
                        "type": "string",
                        "description": "Optional department filter. Examples: cleaning, baggage, ground handling, cargo."
                    }
                },
                "required": []
            }
        }
    },


    {
        "type": "function",
        "function": {
            "name": "get_incidents_for_flight",
            "description": (
                "Retrieve reported operational incidents "
                "associated with a flight."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_id": {
                        "type": "string",
                        "description": "Flight identifier"
                    }
                },
                "required": ["flight_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_department_resources",
            "description": (
                "Inspect all resources within a department, "
                "including busy and available resources. "
                "Use this to investigate assignments and "
                "potential resource conflicts."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "department": {
                        "type": "string",
                        "description": "Department name"
                    }
                },
                "required": ["department"]
            }
        }
    }
]


# --------------------------------------------------
# 4. CONNECT TOOL NAMES TO PYTHON IMPLEMENTATIONS
# --------------------------------------------------

TOOL_FUNCTIONS = {

    "get_flight_details":
        get_flight_details,

    "get_tasks_for_flight":
        get_tasks_for_flight,

    "get_available_resources":
        get_available_resources,

    "get_incidents_for_flight":
        get_incidents_for_flight,

    "get_department_resources":
        get_department_resources
}


# --------------------------------------------------
# 5. AI SYSTEM INSTRUCTIONS
# --------------------------------------------------

SYSTEM_PROMPT = """
You are AeroFlow Nexus, an intelligent airport operations
coordination AI operating within a controlled simulation.

You investigate operational disruptions and coordinate
information across airport departments.

You have access to tools that retrieve simulated operational
records.

YOUR RESPONSIBILITIES:

1. Investigate the user's operational request.
2. Decide which tools are necessary.
3. Retrieve evidence using the available tools.
4. Examine flight, task, resource and incident information.
5. Identify root causes and downstream risks.
6. Recommend possible recovery strategies.
7. Explain why the recommendation is appropriate.

IMPORTANT RULES:

- Use tools to retrieve information before making claims.
- Do not invent flight, resource, task or incident records.
- Clearly distinguish verified information from inference.
- If you do not have enough information, say so.
- Never claim that an operational action was executed.
- You are currently an investigation and recommendation agent.
- All operational changes require separate approval.
- Never recommend bypassing aviation safety requirements.
- Available resources may have future availability times.
- Do not assume a resource is suitable merely because it
  is marked available.
- Consider competing assignments and dependencies.
- Do not expose API credentials or internal secrets.

You may call multiple tools during your investigation.

Provide your final response using the following format:

# Executive Summary

# Verified Operational Findings

# Root Cause Analysis

# Downstream Risks

# Resource Assessment

# Recovery Options

# Recommended Recovery Strategy

# Risks and Assumptions

# Supervisor Actions Required

Make your response concise, professional, evidence-based,
and suitable for an airport operations supervisor.
"""


# --------------------------------------------------
# 6. EXECUTE A REQUESTED TOOL
# --------------------------------------------------

def execute_tool(tool_name, arguments):

    if tool_name not in TOOL_FUNCTIONS:

        return {
            "error": "Tool is not permitted."
        }

    function = TOOL_FUNCTIONS[tool_name]

    try:

        result = function(**arguments)

    except Exception as error:

        result = {
            "error": str(error)
        }

    # Save activity to the audit log
    record_tool_activity(
        tool_name,
        arguments,
        result
    )

    return result


# --------------------------------------------------
# 7. GROQ AGENT INVESTIGATION LOOP
# --------------------------------------------------

def investigate_operations(user_request):

    client = create_groq_client()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    # Prevent endless tool calling
    maximum_iterations = 8

    tool_activity = []

    for iteration in range(maximum_iterations):

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=make_json_safe(messages),
            tools=make_json_safe(TOOLS),
            tool_choice="auto",
            temperature=0.2,
            max_completion_tokens=3000
        )

        assistant_message = (
            response.choices[0].message
        )

        # Add the AI's response to conversation history
        messages.append(
            assistant_message.model_dump(
            mode="json",
            exclude_none=True
            )
        )

        # If the AI doesn't request more tools,
        # its response is the final investigation
        if not assistant_message.tool_calls:

            return {
                "report": assistant_message.content,
                "tool_activity": tool_activity,
                "iterations": iteration + 1
            }

        # AI has requested one or more tools
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            # Execute the approved tool
            result = execute_tool(
                tool_name,
                arguments
            )

            tool_activity.append({
                "tool": tool_name,
                "arguments": arguments,
                "result": result
            })

            # Return the tool result to Groq
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    # If we reached our limit, ask the model to summarize
    messages.append({
        "role": "user",
        "content": (
            "The investigation tool-call limit has been reached. "
            "Use the evidence collected so far and provide your "
            "final investigation report. Do not request additional tools."
        )
    })

    final_response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=3000
    )

    return {
        "report": final_response.choices[0].message.content,
        "tool_activity": tool_activity,
        "iterations": maximum_iterations
    }