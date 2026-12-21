"""
Company Policy MCP Server
=========================

A small Model Context Protocol (MCP) server that lets an AI client
(Claude Desktop, Cursor, etc.) answer questions about company policies.

How it works
------------
1. Policies live as plain Markdown files in the ./policies folder.
2. At start-up the server loads them into memory.
3. It exposes three things to the AI client:
     - Tools     : actions the AI can call  (list_policies, search_policies, get_policy)
     - Resources : readable documents       (policy://<name>)
     - Prompts   : reusable question templates (answer_policy_question)

The AI client decides when to call a tool. The server only returns text;
the client's model writes the final answer to the user.

Run it
------
    pip install -r requirements.txt
    python server.py            # talks MCP over stdio
"""

import re
from pathlib import Path

from mcp.server.fastmcp import FastMCP

POLICY_DIR = Path(__file__).parent / "policies"

mcp = FastMCP("company-policy")


# --------------------------------------------------------------------------
# Loading policies
# --------------------------------------------------------------------------
def load_policies() -> dict[str, dict]:
    """Read every .md file in POLICY_DIR.

    Returns {name: {"title": str, "text": str}} where `name` is the file name
    without extension (e.g. "leave-policy").
    """
    policies = {}
    for path in sorted(POLICY_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        first_line = text.strip().splitlines()[0] if text.strip() else path.stem
        policies[path.stem] = {
            "title": first_line.lstrip("# ").strip(),
            "text": text,
        }
    return policies


POLICIES = load_policies()


def split_sections(text: str) -> list[str]:
    """Split a policy into chunks at every '## ' heading."""
    parts = re.split(r"(?m)^(?=## )", text)
    return [p.strip() for p in parts if p.strip()]


# --------------------------------------------------------------------------
# Tools  (the AI calls these)
# --------------------------------------------------------------------------
@mcp.tool()
def list_policies() -> str:
    """List all available company policies with their names and titles."""
    if not POLICIES:
        return "No policies found."
    return "\n".join(f"- {name}: {p['title']}" for name, p in POLICIES.items())


@mcp.tool()
def search_policies(query: str, max_results: int = 3) -> str:
    """Search all policies for sections that match the query.

    Simple keyword search: each section is scored by how many query words
    it contains. Returns the best matching sections with their source.
    """
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    if not words:
        return "Please give a more specific search term."

    scored = []
    for name, policy in POLICIES.items():
        for section in split_sections(policy["text"]):
            lowered = section.lower()
            score = sum(lowered.count(w) for w in words)
            if score:
                scored.append((score, name, section))

    if not scored:
        return "No matching policy found. Please contact HR."

    scored.sort(key=lambda item: item[0], reverse=True)
    results = [
        f"[Source: {name}]\n{section}" for _, name, section in scored[:max_results]
    ]
    return "\n\n---\n\n".join(results)


@mcp.tool()
def get_policy(name: str) -> str:
    """Return the full text of one policy, e.g. get_policy('leave-policy')."""
    policy = POLICIES.get(name)
    if policy is None:
        return f"Policy '{name}' not found. Available: {', '.join(POLICIES)}"
    return policy["text"]


# --------------------------------------------------------------------------
# Resources  (documents the client can read directly)
# --------------------------------------------------------------------------
@mcp.resource("policy://{name}")
def policy_resource(name: str) -> str:
    """Expose each policy file as a readable resource."""
    return get_policy(name)


# --------------------------------------------------------------------------
# Prompts  (reusable templates the user can pick)
# --------------------------------------------------------------------------
@mcp.prompt()
def answer_policy_question(question: str) -> str:
    """Template that tells the model how to answer a policy question."""
    return (
        "You are a company policy assistant. "
        "Use the search_policies tool to find the relevant policy, "
        "then answer using only what the policy says. "
        "Mention which policy you used. "
        "If the policy does not cover it, say so and suggest contacting HR.\n\n"
        f"Question: {question}"
    )


if __name__ == "__main__":
    mcp.run()  # stdio transport
