"""
Optional MCP server stub.

Requires:
  pip install mcp
and a compatible MCP host (Claude Desktop, etc.).

This file won't be used by the local test script.
"""

try:
    from mcp.server.fastmcp import FastMCP  # type: ignore
except ImportError:  # pragma: no cover
    FastMCP = None

from .engine import script_parser, shot_planner
from .models import Scene, Storyboard
from .storage.file_repository import FileStoryboardRepository
from .utils.ids import generate_project_id

repo = FileStoryboardRepository()


def build_server():
    if FastMCP is None:
        raise RuntimeError("FastMCP (mcp package) not installed.")
    mcp = FastMCP("SceneCraft MCP")

    @mcp.tool()
    async def create_storyboard(script: str, title: str | None = None) -> dict:
        scenes_raw = script_parser.parse_script(script)
        scenes: list[Scene] = []

        for idx, s in enumerate(scenes_raw, start=1):
            shots = await shot_planner.plan_shots(
                scene_text=s["raw_text"],
                scene_number=idx,
            )
            scenes.append(
                Scene(
                    scene_number=idx,
                    slugline=s["slugline"],
                    summary=s["summary"],
                    location=s["location"],
                    time_of_day=s["time_of_day"],
                    mood=s["mood"],
                    raw_text=s["raw_text"],
                    shots=shots,
                )
            )

        project_id = generate_project_id()
        sb = Storyboard(project_id=project_id, scenes=scenes)
        repo.save_storyboard(sb)

        return {
            "project_id": project_id,
            "scene_count": len(scenes),
            "shot_count": sb.total_shots,
        }

    return mcp


def main():
    if FastMCP is None:
        raise RuntimeError("mcp not installed. Install it to run this server.")
    server = build_server()
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
