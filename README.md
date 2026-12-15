# Agent Knowledge Wiki

Search Markdown technical topics and read exact lines from versioned evidence. The included corpus is a small original example.

```sh
python3 -m pip install -r requirements-mcp.txt
python3 wiki.py search "work distribution"
python3 wiki.py read-source sver-example --start 3 --end 5
```

Store topic notes under `topics/` and supporting records under `sources/`. Store immutable document versions under `hermes/raw/documents/` and register each version and SHA-256 in `hermes/catalog/source-catalog.json`. The reader checks the file hash and serves at most 200 lines per call. The catalog format is illustrated by [the example](hermes/catalog/source-catalog.json).

To connect the read-only tools to Codex, register the stdio server with absolute paths in a trusted project.

```toml
[mcp_servers.agent_knowledge]
command = "/absolute/path/to/.venv/bin/python"
args = ["-B", "/absolute/path/to/knowledge-wiki-oss/wiki_mcp.py"]
```

[MIT License](LICENSE)
