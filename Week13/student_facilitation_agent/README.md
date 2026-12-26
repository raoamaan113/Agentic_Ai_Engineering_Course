# Student Facilitation Agent

A Python project demonstrating goal decomposition, dependency graphs (DAG),
forward/backward planning, replanning and MCP-based university services.

## Setup (Windows PowerShell)

```powershell
cd path\to\student_facilitation_agent
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

## DAG demonstration

```powershell
python dependency_graph.py
```

## Architecture

- `main.py`: coordinates the registration workflow.
- `planner.py`: decomposes the goal and demonstrates forward/backward planning.
- `dependency_graph.py`: builds a DAG, prints a topological order, demonstrates cycle detection and repair.
- `environment.py`: reads the JSON data.
- `mcp_server.py`: exposes university records and checks through MCP.
- `mcp_client.py`: launches and communicates with the MCP server over stdio.
- `replanner.py`: searches for available alternative courses.

## Important note

The supplied dataset contains no available alternative course for S101 when CS402 is requested.
The replanner therefore correctly reports that no suitable alternative was found.
