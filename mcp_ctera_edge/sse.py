from fastapi import FastAPI
import uvicorn
from .tools import mcp

app = FastAPI()

# mcp 2.x: MCPServer builds the SSE app itself (the v1 private
# `mcp._mcp_server` attribute no longer exists).
# host="0.0.0.0" keeps DNS-rebinding protection off, as in the v1 setup,
# so the server is reachable from outside a container.
app.mount('/', mcp.sse_app(sse_path="/sse/", message_path="/messages/", host="0.0.0.0"))


def run_server(host, port):
    uvicorn.run("mcp_ctera_edge.sse:app", host=host, port=port)
