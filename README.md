# Company Policy MCP Server

A small MCP server that lets an AI client answer questions about company policies.
# Policy MCP Server

[![M8ven Score](https://m8ven.ai/badge/mcp/charlemaro-policy-mcp-server-73pw42?v=6d5489a31ab0f7d44a6ed55a50ed5166)](https://m8ven.ai/mcp/charlemaro-policy-mcp-server-73pw42?s=readme)

## Project layout

```
policy-mcp-server/
  server.py          the MCP server (read this first)
  requirements.txt   python dependency (mcp)
  policies/          one Markdown file per policy
```

## Concepts used

| MCP concept | In this project |
|-------------|-----------------|
| Tool        | `list_policies`, `search_policies`, `get_policy` |
| Resource    | `policy://<name>` returns a full policy file |
| Prompt      | `answer_policy_question` guides how the model answers |

Flow: user asks a question, the client's model calls `search_policies`, the server returns matching sections, the model writes the answer.

## Run

```powershell
pip install -r requirements.txt
python server.py
```

## Try it with the MCP Inspector

```powershell
npx @modelcontextprotocol/inspector python server.py
```

## Connect to Claude Desktop

Add this to `claude_desktop_config.json` and restart the app:

```json
{
  "mcpServers": {
    "company-policy": {
      "command": "python",
      "args": ["D:\\Nlp\\policy-mcp-server\\server.py"]
    }
  }
}
```

Then ask: "How many sick leave days do I get?"

## Add or change policies

Drop a new `.md` file into `policies/`. Start each file with a `# Title`
and split topics with `## Section` headings. Restart the server to reload.

## Limits and ideas

- Search is keyword based. For better results, swap in embeddings.
- Policies load once at start-up.
