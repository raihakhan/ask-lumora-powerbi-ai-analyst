"""Shared helper: open Microsoft's Power BI Modeling MCP server and connect to the open Power BI Desktop file."""
import json, os, sys, winreg
from contextlib import asynccontextmanager
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agent"))
import ask  # noqa: E402


def text(res):
    return ask.tool_text(res)


@asynccontextmanager
async def session(readonly=True):
    env = dict(os.environ)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        env["PBI_MODELING_MCP_ACCEPT_EULA"] = winreg.QueryValueEx(k, "PBI_MODELING_MCP_ACCEPT_EULA")[0]
    env["npm_config_cache"] = str(ask.NPM_CACHE)
    log_dir = ROOT / "results" / "mcp-audit"
    args = ["-y", ask.MCP_PACKAGE, "--readonly" if readonly else "--readwrite", f"--audit-log-path={log_dir}"]
    async with stdio_client(StdioServerParameters(command="npx.cmd", args=args, env=env)) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            inst = json.loads(text(await s.call_tool("connection_operations", {"request": {"operation": "ListLocalInstances"}})))
            pbi = [i for i in inst["data"] if i.get("parentProcessName") == "PBIDesktop"]
            if len(pbi) != 1:
                raise SystemExit(f"Expected exactly one Power BI Desktop file open, found {len(pbi)}")
            await s.call_tool("connection_operations", {"request": {
                "operation": "Connect", "connectionString": f"Data Source=localhost:{pbi[0]['port']}"}})
            yield s
