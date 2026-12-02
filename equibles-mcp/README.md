# equibles-mcp

Run the [Equibles](https://equibles.com) MCP server as a local command, for MCP clients that launch a process instead of connecting to a URL. It gives the assistant stock market data: live quotes and prices, options, financial statements, filings with line citations, earnings calls, 13F and insider holdings, short interest, screens and valuations, each figure dated and sourced.

The data stays on the hosted server at `https://mcp.equibles.com/mcp`; this command relays each MCP message to it with your API key. If your client can connect to a URL (Claude, ChatGPT, Claude Code, Codex, Cursor, VS Code and most others can), use the URL instead and sign in with your account: see [Connect a client](https://equibles.com/docs/mcp).

## Use it

Create a free API key at [equibles.com/dashboard/apikeys](https://equibles.com/dashboard/apikeys) (100 requests a day, no credit card), then add this to your client's MCP config:

```json
{
  "mcpServers": {
    "equibles": {
      "command": "uvx",
      "args": ["equibles-mcp"],
      "env": { "EQUIBLES_API_KEY": "eq_your_api_key" }
    }
  }
}
```

Or run it directly:

```bash
EQUIBLES_API_KEY=eq_your_api_key uvx equibles-mcp
```

The key can also be the first argument (`uvx equibles-mcp eq_your_api_key`); the environment variable keeps it out of process lists. Needs Python 3.11 or later; `uvx` comes with [uv](https://docs.astral.sh/uv/).

## Test it

Ask your assistant:

- Using Equibles, who are NVIDIA's top institutional holders this quarter?
- Using Equibles, summarize Microsoft's most recent earnings call.

## What it serves

Every tool of the hosted server, with the same names, descriptions and answers. The reference, with a real example for each tool, is at [equibles.com/docs/mcp/tools](https://equibles.com/docs/mcp/tools). Every plan reaches the server; a few data sets, such as option chains and live quotes, need a paid plan: [plans and pricing](https://equibles.com/pricing).

## Options

| Setting | Meaning |
|---|---|
| `EQUIBLES_API_KEY` | Your API key. Required unless given as the first argument. |
| `EQUIBLES_MCP_URL` or `--url` | Another endpoint to relay to. Default `https://mcp.equibles.com/mcp`. |

## License

MIT
