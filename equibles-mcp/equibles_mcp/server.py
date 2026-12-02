"""Run the Equibles MCP server locally over stdio.

The data lives on the hosted server; this process relays each MCP message to it
with the caller's API key, so clients that can only launch a local command reach
the same tools as clients that connect to the URL directly.
"""

from __future__ import annotations

import argparse
import os
import sys

import httpx
from fastmcp import FastMCP
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.server import create_proxy

from equibles_mcp import __version__

DEFAULT_URL = "https://mcp.equibles.com/mcp"
KEY_VARIABLE = "EQUIBLES_API_KEY"
URL_VARIABLE = "EQUIBLES_MCP_URL"


class MissingApiKey(Exception):
    pass


class RefusedApiKey(Exception):
    pass


def resolve_api_key(argument: str | None, environment: dict[str, str]) -> str:
    key = (argument or environment.get(KEY_VARIABLE) or "").strip()
    if not key:
        raise MissingApiKey(
            f"No API key. Set {KEY_VARIABLE} or give the key as the first argument. "
            "Create a free key at https://equibles.com/dashboard/apikeys"
        )
    return key


def check_api_key(api_key: str, url: str = DEFAULT_URL, client: httpx.Client | None = None) -> None:
    """Fail at start when the hosted server refuses the key.

    Without this a wrong key starts a server that lists no tools and says nothing,
    which a user cannot tell from a broken install. Only a refusal stops the start:
    a network fault is left to the first real call, so an offline start still works.
    """
    handshake = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "equibles-mcp", "version": __version__},
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json, text/event-stream",
    }
    owned = client is None
    client = client or httpx.Client(timeout=10)
    try:
        response = client.post(url, json=handshake, headers=headers)
    except httpx.HTTPError:
        return
    finally:
        if owned:
            client.close()
    if response.status_code in (401, 403):
        try:
            reason = response.json().get("Error") or ""
        except ValueError:
            reason = ""
        raise RefusedApiKey(
            reason or "Equibles refused the API key. Check it at https://equibles.com/dashboard/apikeys"
        )


def build_server(api_key: str, url: str = DEFAULT_URL) -> FastMCP:
    transport = StreamableHttpTransport(url, headers={"Authorization": f"Bearer {api_key}"})
    return create_proxy(transport, name="Equibles", version=__version__)


def parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="equibles-mcp",
        description="Local MCP server for Equibles stock market data.",
    )
    parser.add_argument(
        "api_key",
        nargs="?",
        help=f"Equibles API key. Prefer the {KEY_VARIABLE} environment variable.",
    )
    parser.add_argument(
        "--url",
        default=None,
        help=f"Hosted MCP endpoint to relay to (default {DEFAULT_URL}).",
    )
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> None:
    options = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    try:
        api_key = resolve_api_key(options.api_key, dict(os.environ))
    except MissingApiKey as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2) from error
    url = options.url or os.environ.get(URL_VARIABLE) or DEFAULT_URL
    try:
        check_api_key(api_key, url)
    except RefusedApiKey as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from error
    # show_banner=False keeps stdout to MCP messages only; a banner there corrupts the stream.
    build_server(api_key, url).run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()
