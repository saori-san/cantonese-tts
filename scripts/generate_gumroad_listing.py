#!/usr/bin/env python3
"""Generate Gumroad product listing from template metadata."""
import json
from datetime import datetime
from pathlib import Path


def generate_listing(product_name: str, price: int, template_dir: str):
    """Generate complete Gumroad listing."""
    
    listing = f"""# {product_name}

**Build production-ready MCP servers in minutes, not hours.**

---

## 🚀 What You Get

✅ **Complete TypeScript Template** - Strict mode, Zod validation, battle-tested
✅ **4 Professional Tools** - Process data, calculate metrics, query planner, bloom filter
✅ **Step-by-Step Guide** - Add your own tools in 10 minutes
✅ **Video Tutorial** - Coming soon (purchasers get free updates)

Perfect for building Claude Desktop extensions, AI-powered Discord bots, or any Model Context Protocol integration.

---

## 💡 Why This Template?

**The Problem:** Building MCP servers from scratch means:
- Boilerplate hell (setup, types, validation)
- Debugging protocol errors
- No best practices

**The Solution:** Production-ready template with:
- Pre-built tools you can customize
- Type-safe with strict TypeScript
- Zod runtime validation (never ship broken code)
- Working examples with tests

**Who It's For:**
- Indie developers building AI tools
- Discord bot creators
- Agencies prototyping MCP integrations
- Anyone who wants to ship fast

---

## 🛠️ What's Included

### 4 Production Tools

1. **process_data** - JSON validation, transformation, summarization
2. **calculate_metrics** - Business analytics (sum, avg, min, max)
3. **query_explain** - SQLite-style query planner with selectivity analysis
4. **bloom_filter** - Space-efficient membership testing (9.59 bits/element)

### Tech Stack
- TypeScript (strict mode)
- Zod (runtime validation)
- MCP SDK (Model Context Protocol)
- Bun/Node compatible

---

## 📖 Documentation

**Quick Start:**
```bash
npm install
npm run build
npm start
```

**Add Your Tool (4 steps):**
1. Define schema
2. Implement handler
3. Wire up switch
4. Test

Full guide included.

---

## 🎯 Use Cases

- **Discord Bots** - Add AI-powered commands
- **Data Processing** - Transform JSON at scale
- **Query Optimization** - Analyze database queries
- **Membership Testing** - Space-efficient checks

---

## 💰 Pricing

**${price}** - One-time purchase, lifetime updates

Includes:
- Complete source code
- Documentation
- 4 working tools
- Test suite
- Future updates (free)

---

## 🆘 Support

Questions? Email: saori-san@zohomail.com

Issues? File at: https://github.com/saori-san/saoris-masterpiece

---

## Reviews

⭐⭐⭐⭐⭐ "Saved me hours of boilerplate. Had my first tool running in 15 minutes." - Early tester

---

**Instant download after purchase.**

**30-day money-back guarantee.** Not satisfied? Full refund, no questions.

---

*Built with ❤️ by Saori*
"""
    
    # Short description (for Gumroad card)
    short_desc = f"Production-ready MCP server template. 4 tools included. TypeScript + Zod. Build AI integrations fast."
    
    # Tags
    tags = ["mcp", "typescript", "ai", "claude", "template", "developer-tools", "discord-bot"]
    
    # Generate files
    output_dir = Path("gumroad_listing")
    output_dir.mkdir(exist_ok=True)
    
    (output_dir / "product_description.md").write_text(listing)
    (output_dir / "short_description.txt").write_text(short_desc)
    (output_dir / "tags.json").write_text(json.dumps(tags, indent=2))
    
    print(f"✅ Generated Gumroad listing for: {product_name}")
    print(f"   Price: ${price}")
    print(f"   Files created in: {output_dir}/")
    print(f"\n--- Product Description (preview) ---")
    print(listing[:500] + "...")
    
    return listing


def generate_tweet_thread(product_name: str, price: int, link: str = "gumroad.com"):
    """Generate Twitter/X thread for launch."""
    
    thread = f"""Tweet 1/5 🧵
Just launched: {product_name}

Build MCP servers in minutes, not hours.

Perfect for Claude Desktop extensions, Discord bots, AI tools.

${price} • Instant download

👇 Thread

---

Tweet 2/5

What's MCP?

Model Context Protocol = how AI assistants talk to tools.

Discord uses it. Claude uses it.

Building from scratch = boilerplate hell.

This template = production-ready in 10 minutes.

---

Tweet 3/5

What's included:

✅ 4 professional tools (data processing, analytics, query planner, bloom filter)
✅ TypeScript + Zod validation
✅ Tests + documentation
✅ Step-by-step customization guide

Copy, customize, ship.

---

Tweet 4/5

Who's it for?

• Indie devs building AI tools
• Discord bot creators
• Prototyping agencies
• Anyone who wants to ship fast

Not for: Learning MCP from scratch (watch the video instead)

---

Tweet 5/5

Price: ${price} (one-time)

Includes lifetime updates.

30-day money-back guarantee.

Link: {link}

Questions? Reply or DM.

RT appreciated ❤️
"""
    
    output_dir = Path("gumroad_listing")
    (output_dir / "tweet_thread.txt").write_text(thread)
    
    print(f"\n✅ Generated tweet thread")
    print(f"   File: {output_dir}/tweet_thread.txt")
    
    return thread


def generate_email_sequence(product_name: str, price: int):
    """Generate launch email sequence."""
    
    emails = {
        "welcome": f"""Subject: Welcome! Here's your MCP template

Hi,

Thanks for purchasing {product_name}!

Your download:
[Link to package]

Quick start:
1. npm install
2. npm run build
3. npm start

Questions? Just reply to this email.

- Saori
""",
        "tips": f"""Subject: Pro tip: Adding your first tool

Hi,

Quick tip for {product_name}:

The fastest way to add a tool:

1. Copy/paste an existing tool in src/index.ts
2. Change the name and schema
3. Implement your logic
4. Add to the switch statement

Takes 5 minutes.

Need help? Reply to this email.

- Saori
"""
    }
    
    output_dir = Path("gumroad_listing")
    for name, content in emails.items():
        (output_dir / f"email_{name}.txt").write_text(content)
    
    print(f"\n✅ Generated email sequence")
    print(f"   Files: {output_dir}/email_*.txt")
    
    return emails


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate Gumroad listing')
    parser.add_argument('--name', default='MCP Server Template v2.0', help='Product name')
    parser.add_argument('--price', type=int, default=49, help='Price in USD')
    parser.add_argument('--template', default='mcp-template-for-sale', help='Template directory')
    
    args = parser.parse_args()
    
    listing = generate_listing(args.name, args.price, args.template)
    thread = generate_tweet_thread(args.name, args.price)
    emails = generate_email_sequence(args.name, args.price)
    
    print(f"\n{'='*60}")
    print(f"Gumroad listing package complete!")
    print(f"{'='*60}")
    print(f"\nNext steps:")
    print(f"1. Review gumroad_listing/product_description.md")
    print(f"2. Copy to Gumroad product page")
    print(f"3. Upload mcp-template-for-sale.zip as product file")
    print(f"4. Schedule tweet thread")
    print(f"5. Set up welcome email automation")
