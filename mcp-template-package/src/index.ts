#!/usr/bin/env node

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { CallToolRequestSchema, ListToolsRequestSchema, Tool } from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";
import { BloomFilter } from "./bloom-filter.js";

const filterStore = new Map<string, BloomFilter>();

const tools: Tool[] = [
  {
    name: "process_data",
    description: "Process data with validation",
    inputSchema: {
      type: "object",
      properties: {
        data: { type: "object" },
        operation: { type: "string", enum: ["validate", "transform", "summarize"] }
      },
      required: ["data", "operation"]
    }
  },
  {
    name: "calculate_metrics",
    description: "Calculate metrics from numbers",
    inputSchema: {
      type: "object",
      properties: {
        values: { type: "array", items: { type: "number" } },
        metric: { type: "string", enum: ["sum", "avg", "min", "max", "count"] }
      },
      required: ["values", "metric"]
    }
  },
  {
    name: "query_explain",
    description: "SQLite-style query planner",
    inputSchema: {
      type: "object",
      properties: {
        dataset_size: { type: "integer" },
        filter_column: { type: "string" },
        filter_selectivity: { type: "string", enum: ["unique", "high", "medium", "low", "very_low"] },
        has_index: { type: "boolean" }
      },
      required: ["dataset_size", "filter_column", "filter_selectivity", "has_index"]
    }
  },
  {
    name: "bloom_filter",
    description: "Bloom filter membership testing",
    inputSchema: {
      type: "object",
      properties: {
        operation: { type: "string", enum: ["create", "add", "check", "stats"] },
        filter_name: { type: "string" },
        items: { type: "array", items: { type: "string" } },
        expected_items: { type: "integer" },
        error_rate: { type: "number" }
      },
      required: ["operation", "filter_name"]
    }
  }
];

const ProcessDataSchema = z.object({
  data: z.record(z.unknown()),
  operation: z.enum(["validate", "transform", "summarize"])
});

const CalculateMetricsSchema = z.object({
  values: z.array(z.number()),
  metric: z.enum(["sum", "avg", "min", "max", "count"])
});

const QueryExplainSchema = z.object({
  dataset_size: z.number().int().positive(),
  filter_column: z.string(),
  filter_selectivity: z.enum(["unique", "high", "medium", "low", "very_low"]),
  has_index: z.boolean()
});

const BloomFilterSchema = z.object({
  operation: z.enum(["create", "add", "check", "stats"]),
  filter_name: z.string(),
  items: z.array(z.string()).optional(),
  expected_items: z.number().int().positive().optional(),
  error_rate: z.number().min(0).max(1).optional().default(0.01)
});

async function handleProcessData(args: unknown) {
  const { data, operation } = ProcessDataSchema.parse(args);
  switch (operation) {
    case "validate":
      return { content: [{ type: "text", text: JSON.stringify({ valid: true, keys: Object.keys(data) }) }] };
    case "summarize":
      return { content: [{ type: "text", text: JSON.stringify({ type: typeof data, keys: Object.keys(data).length }) }] };
    default:
      return { content: [{ type: "text", text: JSON.stringify({ transformed: data, ts: new Date().toISOString() }) }] };
  }
}

async function handleCalculateMetrics(args: unknown) {
  const { values, metric } = CalculateMetricsSchema.parse(args);
  let result = 0;
  switch (metric) {
    case "sum": result = values.reduce((a, b) => a + b, 0); break;
    case "avg": result = values.reduce((a, b) => a + b, 0) / values.length; break;
    case "min": result = Math.min(...values); break;
    case "max": result = Math.max(...values); break;
    case "count": result = values.length; break;
  }
  return { content: [{ type: "text", text: `${metric}: ${result}` }] };
}

async function handleQueryExplain(args: unknown) {
  const { dataset_size, filter_column, filter_selectivity, has_index } = QueryExplainSchema.parse(args);
  const map: Record<string, number> = { unique: 1, high: dataset_size * 0.05, medium: dataset_size * 0.2, low: dataset_size * 0.45, very_low: dataset_size * 0.8 };
  const est = Math.floor(map[filter_selectivity]);
  const strategy = !has_index ? "FULL SCAN" : (filter_selectivity === "unique" || filter_selectivity === "high") ? "INDEX SEEK" : "INDEX SCAN";
  return { content: [{ type: "text", text: `Strategy: ${strategy}\nRows: ~${est.toLocaleString()}/${dataset_size.toLocaleString()}\nFilter: ${filter_column}` }] };
}

async function handleBloomFilter(args: unknown) {
  const { operation, filter_name, items, expected_items, error_rate } = BloomFilterSchema.parse(args);
  
  switch (operation) {
    case "create": {
      const expected = expected_items || 10000;
      const rate = error_rate || 0.01;
      filterStore.set(filter_name, new BloomFilter({ expectedItems: expected, falsePositiveRate: rate }));
      return { content: [{ type: "text", text: `Created "${filter_name}": ${expected.toLocaleString()} items @ ${(rate * 100).toFixed(0)}% error` }] };
    }
    case "add": {
      const filter = filterStore.get(filter_name);
      if (!filter) throw new Error(`Filter not found: ${filter_name}`);
      if (!items) throw new Error("Items required");
      items.forEach(item => filter.add(item));
      return { content: [{ type: "text", text: `Added ${items.length} items (total: ${filter.getStats().itemCount})` }] };
    }
    case "check": {
      const filter = filterStore.get(filter_name);
      if (!filter) throw new Error(`Filter not found: ${filter_name}`);
      if (!items) throw new Error("Items required");
      const results = items.map(item => ({ item, in_set: filter.mightContain(item) }));
      return { content: [{ type: "text", text: JSON.stringify(results, null, 2) }] };
    }
    case "stats": {
      const filter = filterStore.get(filter_name);
      if (!filter) throw new Error(`Filter not found: ${filter_name}`);
      const s = filter.getStats();
      return { content: [{ type: "text", text: `"${filter_name}" stats:\nItems: ${s.itemCount}\nBits: ${s.bitCount.toLocaleString()}\nMemory: ${s.memoryBytes.toLocaleString()} bytes\nFill: ${(s.fillRatio * 100).toFixed(1)}%\nEst.Error: ${(s.estimatedFalsePositiveRate * 100).toFixed(2)}%` }] };
    }
  }
  throw new Error(`Unknown: ${operation}`);
}

const server = new Server(
  { name: "mcp-server-template", version: "2.0.0" },
  { capabilities: { tools: {} } }
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({ tools }));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  try {
    switch (name) {
      case "process_data": return await handleProcessData(args);
      case "calculate_metrics": return await handleCalculateMetrics(args);
      case "query_explain": return await handleQueryExplain(args);
      case "bloom_filter": return await handleBloomFilter(args);
      default: throw new Error(`Unknown: ${name}`);
    }
  } catch (e) {
    return { content: [{ type: "text", text: `Error: ${(e as Error).message}` }], isError: true };
  }
});

const transport = new StdioServerTransport();
server.connect(transport).catch(console.error);

export { handleProcessData, handleCalculateMetrics, handleQueryExplain, handleBloomFilter };
