import os

import httpx
import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

from equibles_mcp import server


def test_key_argument_wins_over_the_environment():
    assert server.resolve_api_key("eq_argument", {server.KEY_VARIABLE: "eq_environment"}) == "eq_argument"


def test_key_falls_back_to_the_environment():
    assert server.resolve_api_key(None, {server.KEY_VARIABLE: " eq_environment "}) == "eq_environment"


def test_a_missing_key_says_where_to_get_one():
    with pytest.raises(server.MissingApiKey) as raised:
        server.resolve_api_key(None, {})
    assert "equibles.com/dashboard/apikeys" in str(raised.value)


def test_a_blank_key_counts_as_missing():
    with pytest.raises(server.MissingApiKey):
        server.resolve_api_key("  ", {})


def test_main_without_a_key_exits_2_and_writes_only_to_stderr(monkeypatch, capsys):
    monkeypatch.delenv(server.KEY_VARIABLE, raising=False)
    with pytest.raises(SystemExit) as stopped:
        server.main([])
    assert stopped.value.code == 2
    captured = capsys.readouterr()
    # stdout carries MCP messages, so a refusal must never land there.
    assert captured.out == ""
    assert server.KEY_VARIABLE in captured.err


def test_url_option_is_read():
    assert server.parse_arguments(["eq_key", "--url", "https://example.test/mcp"]).url == "https://example.test/mcp"


def _client_answering(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_a_refused_key_stops_the_start_with_the_servers_reason():
    def refuse(request):
        assert request.headers["Authorization"] == "Bearer eq_wrong"
        return httpx.Response(401, json={"Error": "Invalid API key."})

    with pytest.raises(server.RefusedApiKey) as raised:
        server.check_api_key("eq_wrong", client=_client_answering(refuse))
    assert str(raised.value) == "Invalid API key."


def test_a_refusal_without_a_reason_still_says_where_to_check():
    with pytest.raises(server.RefusedApiKey) as raised:
        server.check_api_key("eq_wrong", client=_client_answering(lambda request: httpx.Response(403, text="no")))
    assert "equibles.com/dashboard/apikeys" in str(raised.value)


def test_an_accepted_key_passes():
    server.check_api_key("eq_good", client=_client_answering(lambda request: httpx.Response(200, text="event: message")))


def test_a_network_fault_does_not_stop_the_start():
    def unreachable(request):
        raise httpx.ConnectError("offline")

    server.check_api_key("eq_good", client=_client_answering(unreachable))


def test_a_server_fault_does_not_stop_the_start():
    server.check_api_key("eq_good", client=_client_answering(lambda request: httpx.Response(503)))


@pytest.mark.live
async def test_relays_the_hosted_tools_and_a_call():
    import sys

    transport = StdioTransport(command=sys.executable, args=["-m", "equibles_mcp.server"], env={**os.environ})
    async with Client(transport) as client:
        tools = await client.list_tools()
        assert len(tools) > 100
        assert all(tool.title or (tool.annotations and tool.annotations.title) for tool in tools)
        answer = await client.call_tool("GetMarketStatus", {})
        assert not answer.is_error
        assert "market status" in answer.content[0].text.lower()
