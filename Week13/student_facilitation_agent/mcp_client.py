
"""Client helpers for communicating with the UniversityServices MCP server."""

import asyncio
import json
import sys
from pathlib import Path
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Get the absolute path of the MCP server.
SERVER_PATH = Path(__file__).resolve().parent / "mcp_server.py"


def decode_tool_result(result) -> dict:
    """Convert the MCP tool's JSON text response into a Python dictionary."""

    if getattr(result, "isError", False):
        raise RuntimeError(f"MCP tool error: {result.content}")

    for item in result.content:
        text = getattr(item, "text", None)

        if text:
            data = json.loads(text)

            if isinstance(data, dict) and "error" in data:
                raise ValueError(data["error"])

            return data

    raise ValueError("MCP server returned no readable result.")


class UniversityMCPClient:
    """Manage an MCP connection and provide university service methods."""

    async def __aenter__(self):

        # AsyncExitStack manages all asynchronous resources safely.
        self.exit_stack = AsyncExitStack()

        await self.exit_stack.__aenter__()

        try:

            # Configure the MCP server subprocess.
            server_params = StdioServerParameters(
                command=sys.executable,
                args=[str(SERVER_PATH)],
            )

            # Start the server and establish communication streams.
            read_stream, write_stream = await self.exit_stack.enter_async_context(
                stdio_client(server_params)
            )

            # Create the MCP client session.
            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_stream)
            )

            # Initialize the MCP communication protocol.
            await self.session.initialize()

            print("\nMCP connection established successfully!")

            return self

        except BaseException:
            # Clean up resources if initialization fails.
            await self.exit_stack.aclose()
            raise

    async def __aexit__(self, exc_type, exc, tb):

        # Close resources in reverse order of creation.
        return await self.exit_stack.__aexit__(exc_type, exc, tb)

    async def call(self, tool_name: str, arguments=None) -> dict:
        """Call an MCP server tool and decode its response."""

        result = await self.session.call_tool(
            tool_name,
            arguments or {}
        )

        return decode_tool_result(result)

    async def get_student(self, student_id: str) -> dict:

        return await self.call(
            "get_student",
            {"student_id": student_id}
        )

    async def get_course(self, course_id: str) -> dict:

        return await self.call(
            "get_course",
            {"course_id": course_id}
        )

    async def get_policy(self) -> dict:

        return await self.call("get_policy")

    async def get_courses(self) -> dict:

        return await self.call("get_courses")

    async def check_prerequisites(
        self,
        student_id: str,
        course_id: str
    ) -> dict:

        return await self.call(
            "check_prerequisites",
            {
                "student_id": student_id,
                "course_id": course_id
            }
        )


# Independent MCP connection test.
async def test_mcp_connection():

    async with UniversityMCPClient() as university:

        # Display available MCP tools.
        tools = await university.session.list_tools()

        print("\nAvailable MCP tools:")

        for tool in tools.tools:
            print("-", tool.name)

        # Test the prerequisite checking tool.
        result = await university.check_prerequisites(
            "S101",
            "CS401"
        )

        print("\nPrerequisite test result:")
        print(result)


if __name__ == "__main__":
    asyncio.run(test_mcp_connection())
