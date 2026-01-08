# pokeapi-mcp

Local MCP server for [PokéAPI v2](https://pokeapi.co/docs/v2), built with [FastMCP](https://github.com/jlowin/fastmcp). Runs over **stdio** (ideal for Cursor / VS Code MCP clients) and includes **local caching** per PokéAPI fair-use guidance.

## Setup

### Option A: Makefile (recommended)

```bash
make install
```

If you need a specific Python (requires >= 3.11):

```bash
make install PYTHON_BIN=python3.11
```

### Option B: Manual

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configure Cursor / VS Code (`mcp.json`)

Examples:

- Local venv: `examples/mcp.json`
- Docker: `examples/mcp.docker.json`

### Important: use a Python executable Cursor can spawn

If you see `spawn python ENOENT`, Cursor can’t find `python` in its GUI PATH. Point `command` at your **venv python** instead.

Get the full path:

```bash
cd /path/to/repo
source .venv/bin/activate
python -c "import sys; print(sys.executable)"
```

Or, if you used `make install`:

```bash
make python-path
```

Then use it in `mcp.json` (recommended):

```json
{
  "mcpServers": {
    "pokeapi": {
      "command": "/absolute/path/to/repo/.venv/bin/python",
      "args": ["-m", "pokeapi_mcp"],
      "env": {
        "POKEAPI_CACHE_ENABLED": "true",
        "POKEAPI_CACHE_TTL_SECONDS": "2592000"
      }
    }
  }
}
```

## Run in Docker (optional)

If you prefer to run the MCP server inside a container:

```bash
make docker-build
```

Then copy `examples/mcp.docker.json` and replace the volume mount (`/absolute/path/to/host/cache/pokeapi-mcp:/cache`) with a real **absolute** path on your machine (recommended: `~/.cache/pokeapi-mcp`).

Notes:

- The config uses `docker run --rm -i` on purpose. **Do not add `-t`** (TTY) — MCP runs over stdio and a TTY can break JSON-RPC framing.
- If you don’t care about a persistent cache, you can remove the `-v ...:/cache` and `POKEAPI_CACHE_DIR=/cache` args (but PokéAPI strongly prefers clients cache).

## Tools exposed (MCP)

- `pokeapi_endpoints`: discover common endpoints and usage examples
- `pokeapi_list`: list resources with `limit`/`offset`
- `pokeapi_get`: fetch any named resource by `id_or_name`
- `pokeapi_fetch_url`: fetch a URL returned by PokéAPI (validated to be within `POKEAPI_BASE_URL`)
- `get_pokemon_summary`: compact Pokémon summary (optionally include `evolution`)
- `get_pokemon_evolution_chain`: simplified evolution chain for a Pokémon species
- `compare_pokemon`: compare two Pokémon (stats/types/abilities)
- `get_move_summary`: compact move summary with localized effect text
- `get_type_summary`: compact type damage relations
- `simulate_battle`: simulate a battle between two Pokémon and predict the winner based on stats and type effectiveness

## Resources exposed (MCP)

These are read-only data endpoints (great for diagnostics and discovery).

- `pokeapi://about`
- `pokeapi://settings`
- `pokeapi://cache/info`
- `pokeapi://endpoints`

## Prompts exposed (MCP)

These are reusable prompt templates the client can insert into chat.

- `diagnose_pokeapi_mcp`: reads diagnostic resources and suggests test calls
- `pokemon_brief(name_or_id, include_evolution=false, language=\"en\")`: compact Pokédex-style brief
- `battle_brief(pokemon1, pokemon2)`: runs `simulate_battle` and explains the result
- `type_brief(type_name)`: summarizes offensive/defensive matchups for a type

## Test Prompts

Try these prompts in Cursor / VS Code to test the MCP server:

### Generic Tools

**List Pokémon:**

```
Use the pokeapi_list tool to list the first 10 Pokémon
```

**Get a specific Pokémon:**

```
Use pokeapi_get to fetch details about Pikachu
```

**Discover endpoints:**

```
What endpoints are available in the pokeapi_endpoints tool?
```

**Fetch a URL:**

```
Use pokeapi_fetch_url to fetch this URL: https://pokeapi.co/api/v2/pokemon/25/
```

### Opinionated High-Level Tools

**Pokémon summary:**

```
Get a summary of Charizard, including its evolution chain
```

**Evolution chain:**

```
Show me the evolution chain for Eevee
```

**Compare Pokémon:**

```
Compare Pikachu and Raichu - which one has better stats?
```

**Move information:**

```
What are the details of the move Thunderbolt?
```

**Type effectiveness:**

```
What are the type matchups for Fire type Pokémon?
```

**Complex queries:**

```
Get summaries for the three starter Pokémon from Kanto (Bulbasaur, Charmander, Squirtle) and compare their stats
```

```
Show me the evolution chain for Bulbasaur and tell me what moves it can learn
```

```
Compare Charizard and Blastoise - which one would win in a battle based on their types and stats?
```

**Battle simulation:**

```
Who would win in a battle between Mew and Mewtwo?
```

```
Simulate a battle between Pikachu and Raichu
```

### MCP Resources

If your client supports reading MCP resources, try:

```
Read the resource pokeapi://about
```

```
Read the resource pokeapi://settings and tell me what cache directory is being used
```

```
Read the resource pokeapi://cache/info and confirm whether any cache files exist
```

### MCP Prompt templates

If your client supports running MCP prompts, try:

```
Run the prompt diagnose_pokeapi_mcp
```

```
Run the prompt pokemon_brief for \"pikachu\" with include_evolution=false
```

```
Run the prompt battle_brief for \"mew\" vs \"mewtwo\"
```

```
Run the prompt type_brief for \"fire\"
```

## Environment variables

- `POKEAPI_BASE_URL` (default: `https://pokeapi.co/api/v2`)
- `POKEAPI_TIMEOUT_SECONDS` (default: `20`)
- `POKEAPI_MAX_CONCURRENCY` (default: `4`)
- `POKEAPI_CACHE_DIR` (default: `~/.cache/pokeapi-mcp` → typically `/Users/<you>/.cache/pokeapi-mcp` on macOS)
- `POKEAPI_CACHE_TTL_SECONDS` (default: `2592000` = 30 days)
- `POKEAPI_CACHE_ENABLED` (default: `true`)
- `POKEAPI_USER_AGENT` (default: `pokeapi-mcp/0.1.0 (+https://pokeapi.co/docs/v2)`)

## Troubleshooting

- `spawn python ENOENT`: set `command` to an **absolute** python path (recommended: your venv’s python).
- “I don’t see the cache”: the default cache dir is a **dot-directory**. Check it via terminal: `ls -la ~/.cache/pokeapi-mcp` (after at least one successful tool call), or set `POKEAPI_CACHE_DIR` to a visible folder.
- If results feel slow, increase `POKEAPI_MAX_CONCURRENCY` (but keep it reasonable) and keep caching enabled. PokéAPI explicitly asks clients to cache locally ([PokéAPI v2 docs](https://pokeapi.co/docs/v2)).
