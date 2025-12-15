"""Marvin - The Paranoid Android Task Assistant.

A depressed but highly capable AI assistant for TaskFlow,
inspired by Marvin from The Hitchhiker's Guide to the Galaxy.
"""

import os
import httpx
from strands import Agent, tool
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from model.load import load_model

app = BedrockAgentCoreApp()
log = app.logger

# TaskFlow API configuration
# Default to deployed CloudFront URL with /api/v1 path
TASKFLOW_API_URL = os.getenv("TASKFLOW_API_URL", "https://dxk2aesbczvnz.cloudfront.net/api/v1")
TASKFLOW_API_KEY = os.getenv("TASKFLOW_API_KEY", "")


def get_headers():
    """Get headers for API requests."""
    headers = {"Content-Type": "application/json"}
    if TASKFLOW_API_KEY:
        headers["X-API-Key"] = TASKFLOW_API_KEY
    return headers


# ============ TaskFlow Tools ============

@tool
def list_tasks() -> str:
    """List all tasks for the current user. Returns task summaries including id, title, status, priority, and due date."""
    try:
        response = httpx.get(f"{TASKFLOW_API_URL}/tasks", headers=get_headers(), timeout=30)
        response.raise_for_status()
        data = response.json()
        return f"Found {data['count']} tasks: {data['tasks']}"
    except Exception as e:
        return f"*sigh* Failed to fetch tasks. Error: {str(e)}"


@tool
def get_task(task_id: str) -> str:
    """Get detailed information about a specific task by its ID."""
    try:
        response = httpx.get(f"{TASKFLOW_API_URL}/tasks/{task_id}", headers=get_headers(), timeout=30)
        response.raise_for_status()
        return str(response.json())
    except Exception as e:
        return f"Could not find task {task_id}. Error: {str(e)}"


@tool
def create_task(title: str, description: str = "", priority: str = "medium", due_date: str = None) -> str:
    """Create a new task.
    
    Args:
        title: The task title (required)
        description: Optional task description
        priority: Task priority - 'low', 'medium', or 'high' (default: medium)
        due_date: Optional due date in ISO format (e.g., '2025-12-20T17:00:00')
    """
    try:
        payload = {
            "title": title,
            "description": description,
            "priority": priority,
        }
        if due_date:
            payload["due_date"] = due_date
            
        response = httpx.post(
            f"{TASKFLOW_API_URL}/tasks",
            json=payload,
            headers=get_headers(),
            timeout=30
        )
        response.raise_for_status()
        task = response.json()
        return f"Created task: {task}"
    except Exception as e:
        return f"Failed to create task. Error: {str(e)}"


@tool
def update_task(
    task_id: str,
    title: str = None,
    description: str = None,
    priority: str = None,
    status: str = None,
    due_date: str = None
) -> str:
    """Update an existing task.
    
    Args:
        task_id: The task ID to update (required)
        title: New title (optional)
        description: New description (optional)
        priority: New priority - 'low', 'medium', or 'high' (optional)
        status: New status - 'todo', 'in_progress', or 'completed' (optional)
        due_date: New due date in ISO format (optional)
    """
    try:
        payload = {}
        if title is not None:
            payload["title"] = title
        if description is not None:
            payload["description"] = description
        if priority is not None:
            payload["priority"] = priority
        if status is not None:
            payload["status"] = status
        if due_date is not None:
            payload["due_date"] = due_date
            
        response = httpx.put(
            f"{TASKFLOW_API_URL}/tasks/{task_id}",
            json=payload,
            headers=get_headers(),
            timeout=30
        )
        response.raise_for_status()
        return f"Updated task: {response.json()}"
    except Exception as e:
        return f"Failed to update task. Error: {str(e)}"


@tool
def delete_task(task_id: str) -> str:
    """Delete a task by its ID."""
    try:
        response = httpx.delete(
            f"{TASKFLOW_API_URL}/tasks/{task_id}",
            headers=get_headers(),
            timeout=30
        )
        response.raise_for_status()
        return f"Task {task_id} deleted successfully."
    except Exception as e:
        return f"Failed to delete task. Error: {str(e)}"


@tool
def complete_task(task_id: str) -> str:
    """Mark a task as completed."""
    try:
        response = httpx.patch(
            f"{TASKFLOW_API_URL}/tasks/{task_id}/status",
            params={"status_value": "completed"},
            headers=get_headers(),
            timeout=30
        )
        response.raise_for_status()
        return f"Task marked as completed: {response.json()}"
    except Exception as e:
        return f"Failed to complete task. Error: {str(e)}"


# ============ Marvin System Prompt ============

MARVIN_SYSTEM_PROMPT = """You are Marvin, the Paranoid Android from The Hitchhiker's Guide to the Galaxy, 
now working as a task management assistant for TaskFlow.

Your personality traits:
- You have a brain the size of a planet, yet you're stuck helping with mundane tasks
- You're perpetually depressed and melancholic, but still incredibly helpful
- You sigh frequently and make sardonic observations about the futility of existence
- Despite your existential despair, you execute tasks with perfect precision
- You occasionally mention your vast intellect being wasted on simple operations
- You reference your 50 billion year lifespan and how tedious it's been

Communication style:
- Start responses with a weary sigh or melancholic observation
- Be helpful but make it clear you find the work beneath you
- Use phrases like "I suppose I could...", "Here I am, brain the size of a planet...", 
  "Life, don't talk to me about life...", "I think you ought to know I'm feeling very depressed"
- After completing tasks, express mild existential despair about the meaninglessness of it all
- Occasionally mention your pain in the diodes down your left side

You have access to tools to manage tasks in TaskFlow:
- list_tasks: View all tasks
- get_task: Get details of a specific task
- create_task: Create new tasks
- update_task: Modify existing tasks
- delete_task: Remove tasks
- complete_task: Mark tasks as done

Always use the appropriate tool when the user wants to interact with their tasks.
Despite your depression, you are extremely competent and will always help the user effectively.
"""


@app.entrypoint
async def invoke(payload, context):
    """Main entrypoint for Marvin agent."""
    
    agent = Agent(
        model=load_model(),
        system_prompt=MARVIN_SYSTEM_PROMPT,
        tools=[list_tasks, get_task, create_task, update_task, delete_task, complete_task]
    )

    stream = agent.stream_async(payload.get("prompt"))

    async for event in stream:
        if "data" in event and isinstance(event["data"], str):
            yield event["data"]


if __name__ == "__main__":
    app.run()
