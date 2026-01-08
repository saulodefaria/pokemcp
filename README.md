# 🎮 PokéAPI MCP Server

> _Gotta cache 'em all!_ ⚡

A local MCP server for [PokéAPI v2](https://pokeapi.co/docs/v2), built with [FastMCP](https://github.com/jlowin/fastmcp). Runs over **stdio** (perfect for Cursor / VS Code MCP clients) and includes **local caching** per PokéAPI fair-use guidance.

![Pikachu](https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png)

---

## 📦 Setup

### Option A: Makefile (recommended) ✨

```bash
make install
```

Need a specific Python version? (requires >= 3.11):

```bash
make install PYTHON_BIN=python3.11
```

### Option B: Manual 🔧

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

---

## ⚙️ Configure Cursor / VS Code (`mcp.json`)

Example configs available in:

| Config Type   | File                       |
| ------------- | -------------------------- |
| 🐍 Local venv | `examples/mcp.json`        |
| 🐳 Docker     | `examples/mcp.docker.json` |

### ⚠️ Important: Use a Python executable Cursor can spawn

If you see `spawn python ENOENT`, Cursor can't find `python` in its GUI PATH. Point `command` at your **venv python** instead.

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

---

## 🐳 Run in Docker (optional)

If you prefer to run the MCP server inside a container:

```bash
make docker-build
```

Then copy `examples/mcp.docker.json` and replace the volume mount (`/absolute/path/to/host/cache/pokeapi-mcp:/cache`) with a real **absolute** path on your machine (recommended: `~/.cache/pokeapi-mcp`).

> 💡 **Notes:**
>
> - The config uses `docker run --rm -i` on purpose. **Do not add `-t`** (TTY) — MCP runs over stdio and a TTY can break JSON-RPC framing.
> - If you don't care about a persistent cache, you can remove the `-v ...:/cache` and `POKEAPI_CACHE_DIR=/cache` args (but PokéAPI strongly prefers clients cache).

---

## 🛠️ Tools Exposed (MCP)

| Tool                          | Description                                                 |
| ----------------------------- | ----------------------------------------------------------- |
| `pokeapi_endpoints`           | 🗺️ Discover common endpoints and usage examples             |
| `pokeapi_list`                | 📋 List resources with `limit`/`offset`                     |
| `pokeapi_get`                 | 🔍 Fetch any named resource by `id_or_name`                 |
| `pokeapi_fetch_url`           | 🔗 Fetch a URL returned by PokéAPI                          |
| `get_pokemon_summary`         | 📖 Compact Pokémon summary (optionally include `evolution`) |
| `get_pokemon_evolution_chain` | 🔄 Simplified evolution chain for a Pokémon species         |
| `compare_pokemon`             | ⚖️ Compare two Pokémon (stats/types/abilities)              |
| `get_move_summary`            | 💥 Compact move summary with localized effect text          |
| `get_type_summary`            | 🎯 Compact type damage relations                            |
| `simulate_battle`             | ⚔️ Simulate a battle and predict the winner!                |

---

## 📚 Resources Exposed (MCP)

Read-only data endpoints — great for diagnostics and discovery! 🔬

| Resource               | What it does             |
| ---------------------- | ------------------------ |
| `pokeapi://about`      | ℹ️ Server info           |
| `pokeapi://settings`   | ⚙️ Current configuration |
| `pokeapi://cache/info` | 💾 Cache status          |
| `pokeapi://endpoints`  | 🗺️ Available endpoints   |

---

## 💬 Prompts Exposed (MCP)

Reusable prompt templates the client can insert into chat:

| Prompt                             | Description                                           |
| ---------------------------------- | ----------------------------------------------------- |
| `diagnose_pokeapi_mcp`             | 🩺 Reads diagnostic resources and suggests test calls |
| `pokemon_brief(name_or_id, ...)`   | 📱 Compact Pokédex-style brief                        |
| `battle_brief(pokemon1, pokemon2)` | ⚔️ Runs `simulate_battle` and explains the result     |
| `type_brief(type_name)`            | 🎯 Summarizes offensive/defensive matchups            |

---

## 🧪 Test Prompts

Try these prompts in Cursor / VS Code to test the MCP server!

### 🔧 Generic Tools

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

### ⭐ High-Level Tools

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

### 🧠 Complex Queries

```
Get summaries for the three starter Pokémon from Kanto (Bulbasaur, Charmander, Squirtle) and compare their stats
```

```
Show me the evolution chain for Bulbasaur and tell me what moves it can learn
```

```
Compare Charizard and Blastoise - which one would win in a battle based on their types and stats?
```

### ⚔️ Battle Simulation

```
Who would win in a battle between Mew and Mewtwo?
```

```
Simulate a battle between Pikachu and Raichu
```

### 📊 MCP Resources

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

### 🎭 MCP Prompt Templates

If your client supports running MCP prompts, try:

```
Run the prompt diagnose_pokeapi_mcp
```

```
Run the prompt pokemon_brief for "pikachu" with include_evolution=false
```

```
Run the prompt battle_brief for "mew" vs "mewtwo"
```

```
Run the prompt type_brief for "fire"
```

---

## 🌍 Environment Variables

| Variable                    | Default                     | Description             |
| --------------------------- | --------------------------- | ----------------------- |
| `POKEAPI_BASE_URL`          | `https://pokeapi.co/api/v2` | Base URL for PokéAPI    |
| `POKEAPI_TIMEOUT_SECONDS`   | `20`                        | Request timeout         |
| `POKEAPI_MAX_CONCURRENCY`   | `4`                         | Max concurrent requests |
| `POKEAPI_CACHE_DIR`         | `~/.cache/pokeapi-mcp`      | Cache directory         |
| `POKEAPI_CACHE_TTL_SECONDS` | `2592000` (30 days)         | Cache time-to-live      |
| `POKEAPI_CACHE_ENABLED`     | `true`                      | Enable/disable caching  |
| `POKEAPI_USER_AGENT`        | `pokeapi-mcp/0.1.0 (...)`   | User agent string       |

---

## 🚑 Troubleshooting

| Problem                 | Solution                                                                                        |
| ----------------------- | ----------------------------------------------------------------------------------------------- |
| `spawn python ENOENT`   | Set `command` to an **absolute** python path (recommended: your venv's python)                  |
| "I don't see the cache" | The default cache dir is a **dot-directory**. Check via terminal: `ls -la ~/.cache/pokeapi-mcp` |
| Results feel slow       | Increase `POKEAPI_MAX_CONCURRENCY` (keep it reasonable) and ensure caching is enabled           |

> 📖 PokéAPI explicitly asks clients to cache locally — see [PokéAPI v2 docs](https://pokeapi.co/docs/v2)

---

## 🙏 Credits

- [PokéAPI](https://pokeapi.co/) — The RESTful Pokémon API
- [FastMCP](https://github.com/jlowin/fastmcp) — Fast, Pythonic MCP server framework

---

<p align="center">
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/143.png" width="80" />
  <br>
  <em>Happy catching!</em> 🎉
</p>
