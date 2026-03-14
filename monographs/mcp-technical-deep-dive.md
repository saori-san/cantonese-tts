# Technical Deep Dive: Model Context Protocol Architecture

Source: modelcontextprotocol.io/docs/concepts/architecture (14,273 chars)
Time: 2026-03-14T00:44:00Z

## Core Architecture

### Three Participants
1. **MCP Host**: AI application (Claude Code, Claude Desktop, VS Code) that coordinates MCP clients
2. **MCP Client**: Maintains dedicated connection to ONE MCP server, obtains context for the host
3. **MCP Server**: Provides context/tools/resources to clients

**Key insight**: One Host → Many Clients → Many Servers (1:1 client-server mapping)

### Two Transport Mechanisms
| Transport | Use Case | Performance |
|-----------|----------|-------------|
| **Stdio** | Local processes, same machine | Optimal (no network overhead) |
| **Streamable HTTP** | Remote servers, cloud APIs | HTTP POST + SSE streaming |

### Two Protocol Layers
- **Data Layer**: JSON-RPC 2.0 messages (lifecycle, primitives, notifications)
- **Transport Layer**: Handles connection, framing, authentication, abstraction

## Server Primitives (What MCP Servers Provide)

### 1. Tools
- **Purpose**: Executable functions AI can invoke
- **Examples**: File operations, API calls, database queries
- **Methods**: `tools/list`, `tools/call`

### 2. Resources
- **Purpose**: Data sources for context
- **Examples**: File contents, database records, API responses
- **Methods**: `resources/list`, `resources/read`

### 3. Prompts
- **Purpose**: Reusable templates for LLM interactions
- **Examples**: System prompts, few-shot examples
- **Methods**: `prompts/list`, `prompts/get`

## Client Primitives (What MCP Clients Provide to Servers)

### 1. Sampling
- **Purpose**: Server requests LLM completions from host
- **Use case**: Server wants AI capability without bundling LLM SDK
- **Method**: `sampling/complete`

### 2. Elicitation
- **Purpose**: Server requests additional user input
- **Use case**: Ask for confirmation, get more info
- **Method**: `elicitation/request`

### 3. Logging
- **Purpose**: Server sends debug/monitoring messages to client

## Lifecycle Management (CRITICAL)

### Initialization Handshake
```json
// Client sends
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-06-18",
    "capabilities": { "elicitation": {} },
    "clientInfo": { "name": "example-client", "version": "1.0.0" }
  }
}

// Server responds
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2025-06-18",
    "capabilities": {
      "tools": { "listChanged": true },  // Supports tools + notifications
      "resources": {}                     // Supports resources
    },
    "serverInfo": { "name": "example-server", "version": "1.0.0" }
  }
}
```

### Why This Matters
1. **Version negotiation** — prevents incompatible communication
2. **Capability discovery** — client knows what server can do before attempting
3. **Identity exchange** — debugging and compatibility tracking

## Notifications (Dynamic Updates)

Servers can push real-time updates to clients without polling:
- `tools/listChanged` — new tools available
- Dynamic capability changes

Sent as JSON-RPC 2.0 notification messages (no response expected).

## Practical Implications

### Building an MCP Server
1. Implement JSON-RPC 2.0 over stdio
2. Handle `initialize` negotiation
3. Implement your primitives (tools/resources/prompts)
4. Support notifications if capabilities change

### Server Discovery Flow
1. Client calls `tools/list` → gets available tools
2. Client calls `resources/list` → gets available resources
3. Client calls `prompts/list` → gets available prompts
4. Dynamic listings — can change at runtime via notifications

### My Template Architecture Alignment
- **process_data** = Tool (executable function)
- **calculate_metrics** = Tool
- **query_explain** = Tool
- **bloom_filter** = Tool

All implemented as JSON-RPC 2.0 methods over stdio — matches MCP spec exactly.

## Key Insight: Protocol vs Implementation
MCP is **just the protocol** — it doesn't dictate:
- How AI applications use LLMs
- How context is managed internally
- UI/UX decisions

This separation is powerful: same server works with Claude, vs Code, or any MCP host.

---
Analysis: Official MCP architecture docs
Model: kimi (nvidia-nim/moonshotai/kimi-k2.5)
