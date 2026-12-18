# Draw.io in Codex

From the root of `m3pro_ws`, initialize the official submodule at the revision pinned by this project and copy the skill with its helper scripts.

```bash
skill_src=submodules/drawio-mcp/plugins/codex/drawio/skills/drawio
git submodule update --init -- submodules/drawio-mcp
mkdir -p .agents/skills/drawio
cp -RL "$skill_src/." .agents/skills/drawio/
diff -qr "$skill_src" .agents/skills/drawio
```

Open a new Codex session from the project root and invoke `$drawio`.

To save a diagram in the workspace, ask Codex for a `.drawio` file. For example, `$drawio Create an editable .drawio diagram of the ROS 2 nodes and topics in this workspace.` The skill uses Draw.io Desktop for PNG, SVG, and PDF exports.

The project's `.codex/config.toml` also configures the hosted Draw.io MCP server at `https://mcp.draw.io/mcp`. Codex loads it when the project is trusted. Run `/mcp` inside Codex or `codex mcp list` from the project root to check the configuration. To use the hosted server for a diagram, explicitly ask Codex to use the Draw.io MCP.

[Official Draw.io repository](https://github.com/jgraph/drawio-mcp) · [Codex skills](https://developers.openai.com/codex/skills) · [Codex MCP configuration](https://developers.openai.com/codex/mcp)
