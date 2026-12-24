# Equibles for Hermes Agent

Stock market data in [Hermes Agent](https://hermes-agent.nousresearch.com), from the hosted [Equibles MCP server](https://equibles.com/mcp): live quotes and price history, financial statements, SEC filings with line citations, earnings call transcripts, analyst estimates, 13F and insider ownership, short interest, options and stock screens. Every figure comes with its date and source.

## Install

1. Create a free API key at [equibles.com/dashboard/apikeys](https://equibles.com/dashboard/apikeys) (100 requests a day, no credit card).
2. Add it to the `.env` file of your Hermes profile:

   ```bash
   EQUIBLES_API_KEY=eq_your_api_key
   ```

3. Install and enable the plugin:

   ```bash
   hermes plugins install equibles --enable
   ```

Restart Hermes if it was already running.

## Try it

> Using Equibles, who are NVIDIA's top institutional holders this quarter?

> Using Equibles, summarize Microsoft's most recent earnings call and cite the transcript lines.

> Using Equibles, compare Nike's gross margin over its last eight quarters.

The tool reference, with a real example for each tool, is at [equibles.com/docs/mcp/tools](https://equibles.com/docs/mcp/tools). Some data sets, such as option chains and live quotes, need a paid plan: [plans and pricing](https://equibles.com/pricing).

## Approvals

Most tools only read market data. Ten write: they create and edit portfolios and watchlists in your Equibles account, or send Equibles a problem report or a suggestion. The package therefore marks the server `untrusted`, so Hermes asks before each tool until you approve it for the session or always, and refuses the calls where nobody can answer, such as cron jobs.

To run it unattended, take over the entry in `config.yaml` and leave the writing tools out:

```yaml
mcp_servers:
  equibles:
    url: https://mcp.equibles.com/mcp
    headers:
      Authorization: "Bearer ${EQUIBLES_API_KEY}"
    trust: full
    tools:
      exclude: [CreateMyPortfolio, DeleteMyPortfolio, AddPortfolioLot, UpdatePortfolioLot, ClosePortfolioLot, RemovePortfolioLot, WatchInstrument, UnwatchInstrument, ReportProblem, SuggestToolImprovement]
```

## What it connects to

- One remote MCP server, `https://mcp.equibles.com/mcp`, and nothing else. The package has no code, hooks, telemetry or background process.
- Your tool calls, with your API key, go to that server. Its answers reach your model provider through the session.
- The tool list comes from the server at run time, so a pinned commit of this package does not fix it.

[Privacy policy](https://equibles.com/legal/privacy) · [Terms](https://equibles.com/legal/terms) · support@equibles.com

## License

MIT
