# Ask a local planning question

Use the [fictional forecast pair](forecast.md) and [investment study](investment.md). An AI client can ask why one year's delay changes the result and propose a correction. The mathematics runs locally. No model, service, account or network is required for these operations.

## Python API v1

Run from the checkout root with CPython 3.12 or newer on Linux or macOS.

```sh
PYTHONPATH=src python3 - <<'PY'
from grid_horizons.planning_api import invoke
pair = invoke('example', {})
pair['choices']['data-center'] = 'consumer'
study = invoke('prepare', {'pair': pair})
args = dict(study=study, site='data-center')
comparison = invoke('compare', args)
print(comparison['decision'], comparison['shared']['online_year'])
proposal = invoke('suggest', args)
review = invoke('preview', dict(study=study, proposal=proposal))
print(review['change'], review['after']['decision'])
PY
```

Expect ADVANCE to 2034 and a change to ABANDON under the alternate source. This contrast is a reason to investigate the overlap. It gives no evidence that either vintage is correct. All tools take JSON objects. Invalid inputs raise ValueError in Python.

## MCP over standard input and output

Use a compatible local host with command `python3` and three arguments, the absolute path to `grid-horizons.py`, `plan` and `mcp`. Send newline-delimited JSON-RPC 2.0. The server accepts MCP 2025-06-18 and 2025-11-25, negotiates initialization and exposes only read-only tools. Each request fits in 1 MiB. Calls run sequentially. The server stops on end of input. No HTTP listener, sampling, authentication exchange, session files or access to a remote project.

| Tool | Arguments | Question |
| --- | --- | --- |
| example | none | What does an unresolved fictional pair look like? |
| reconcile | pair | Where do coincident kW differ? |
| prepare | pair | What are the initial assumptions? |
| solve | study | Which calendars passed? Returns all cases. |
| compare | study, site | Can one calendar pass both sources? |
| explain | study, year, season, option | What failed in this AC case? |
| suggest | study, site | What if we tested the other source? |
| preview | study, proposal | Would the choice change? |

Try this instruction in a host that already has a permitted model route.

> Load the example and ask me to choose the overlapping source. Compare the two sources for data-center. Trace a blocking year under the relevant source using explain with option none. Cite the interval, ratio, limit and input hash. Preview one alternate source. Stop for review, including when a solver fails.

Check `isError` before reading `structuredContent`. A valid study can return INCONCLUSIVE or INFEASIBLE. Keep the original uncertainty visible. A stale proposal requires a fresh preview. [Human acceptance and recovery](proposals.md) stay outside the tool set.

Use only fictional inputs. The client sees the full objects you give it and may send them to its model provider. Verify the host's data and cost settings first. Use local Python or the [selective packet](proposals.md#work-without-mcp) when that route is unavailable. Keep other tools with write permissions out of the session. No host or commercial model integration is certified here.

Run the protocol exercise with `PYTHONPATH=src python3 -m unittest tests/test_planning_api.py`. It launches the real command, checks structured results and recovers from malformed requests without contacting a provider.
