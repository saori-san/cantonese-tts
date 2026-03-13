# Customizing Your MCP Server

## Step 1: Add a New Tool

Edit `src/index.ts`:

```typescript
// 1. Add to tools array
{
  name: "weather_lookup",
  description: "Get weather for a location",
  inputSchema: {
    type: "object",
    properties: {
      city: { type: "string", description: "City name" },
      units: { type: "string", enum: ["celsius", "fahrenheit"] }
    },
    required: ["city"]
  }
}

// 2. Add schema
const WeatherSchema = z.object({
  city: z.string(),
  units: z.enum(["celsius", "fahrenheit"]).default("celsius")
});

// 3. Add handler
async function handleWeather(args: unknown) {
  const { city, units } = WeatherSchema.parse(args);
  // Your logic here
  const temp = await fetchWeather(city, units);
  return {
    content: [{ type: "text", text: `${city}: ${temp}°${units === "celsius" ? "C" : "F"}` }]
  };
}

// 4. Wire up in switch
case "weather_lookup":
  return await handleWeather(args);
```

## Step 2: Build

```bash
npm run build
```

## Step 3: Test with Claude

Add to Claude Desktop config and restart Claude.

## Tips

- Use Zod for runtime validation
- Keep tool descriptions clear - Claude reads them
- Return structured data, not just strings
- Use `text` content type for results

## Examples

See `src/index.ts` for 4 complete tool implementations.
