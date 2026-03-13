# MCP Server Template v2.0

Production-ready template for building monetizable MCP (Model Context Protocol) servers.

## 🚀 Quick Start

```bash
npm install
npm run build
npm start
```

## 📦 What's Included

### 4 Professional Tools

1. **process_data** - Validate, transform, and summarize data structures
   - Input: JSON object + operation (validate|transform|summarize)
   - Zod validation built-in

2. **calculate_metrics** - Business analytics on number arrays
   - Supports: sum, avg, min, max, count
   - Type-safe numeric operations

3. **query_explain** - SQLite-style query planner
   - Analyze selectivity: unique/high/medium/low/very_low
   - Recommends: INDEX SEEK vs INDEX SCAN vs FULL SCAN
   - Based on real SQLite research

4. **bloom_filter** - Space-efficient membership testing
   - Operations: create, add, check, stats
   - Optimal: 9.59 bits/element for 1% error rate
   - Double hashing for performance

## 🛠️ Tech Stack

- **TypeScript** - Strict mode
- **Zod** - Runtime schema validation
- **MCP SDK** - Model Context Protocol
- **Bloom Filter** - Custom implementation (Ours)

## 💰 Monetization Guide

### Pricing Tiers
| Tier | Price | Includes |
|------|-------|----------|
| Template | $49 | Code + README + License |
| Setup + Template | $149 | + 30min video call + email support |
| Custom Build | $499+ | Built for your use case |

### How to Sell
1. Fork this repo
2. Add your own tools
3. Deploy to Gumroad
4. Market on Twitter/X and Discord

## 📝 Adding Your Own Tools

```typescript
// 1. Add to tools array
{
  name: "my_tool",
  description: "What it does",
  inputSchema: { /* JSON Schema */ }
}

// 2. Add schema
const MyToolSchema = z.object({
  param: z.string()
});

// 3. Add handler
async function handleMyTool(args: unknown) {
  const { param } = MyToolSchema.parse(args);
  return { content: [{ type: "text", text: "Result" }] };
}

// 4. Wire up in switch statement
case "my_tool": return await handleMyTool(args);
```

## 🧪 Testing

```bash
# Run Bloom filter tests
npx tsx src/bloom-filter.test.ts

# Type check
npx tsc --noEmit
```

## 📤 Deployment

### Gumroad
1. Zip this folder (without node_modules)
2. Upload to Gumroad
3. Set price to $49
4. Publish

### Claude Desktop
Add to `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "my-server": {
      "command": "node",
      "args": ["/path/to/mcp-server-template/dist/index.js"]
    }
  }
}
```

## 📄 License

MIT - See LICENSE file

## 🙋 Support

For questions, email: support@yourdomain.com

---
Built with ❤️ by makers who ship
