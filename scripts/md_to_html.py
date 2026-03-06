#!/usr/bin/env python3
"""Convert markdown blog posts to professional HTML with SEO optimization."""
import argparse
import json
import re
from pathlib import Path
from datetime import datetime

try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False

def estimate_reading_time(text: str) -> int:
    words = len(text.split())
    return max(1, round(words / 200))

def slugify(text: str) -> str:
    return re.sub(r'[^\w\s-]', '', text.lower()).strip().replace(' ', '-')

def convert_markdown(md_content: str) -> str:
    if not MARKDOWN_AVAILABLE:
        raise ImportError("pip install markdown")
    md = markdown.Markdown(extensions=['fenced_code', 'tables', 'toc'])
    return md.convert(md_content)

def generate_html(title: str, content: str) -> str:
    css = """
    body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 800px; margin: 0 auto; padding: 40px 20px; line-height: 1.7; color: #333; }
    h1 { font-size: 2.5rem; margin-bottom: 0.5rem; }
    h2 { border-bottom: 2px solid #6366f1; padding-bottom: 0.5rem; }
    pre { background: #f3f4f6; padding: 1rem; border-radius: 8px; overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; margin: 1rem 0; }
    th, td { padding: 0.75rem; text-align: left; border-bottom: 1px solid #e5e7eb; }
    th { background: #f3f4f6; }
    """
    return f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>{title}</title>
<style>{css}</style></head>
<body><h1>{title}</h1>{content}</body></html>"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', required=True)
    parser.add_argument('--output', '-o', default='./output')
    args = parser.parse_args()
    
    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    md_content = input_path.read_text()
    title = input_path.stem.replace('-', ' ').title()
    
    html_content = convert_markdown(md_content)
    html_page = generate_html(title, html_content)
    
    slug = slugify(title)
    html_path = output_dir / f"{slug}.html"
    html_path.write_text(html_page)
    
    print(f"Generated: {html_path}")
    return 0

if __name__ == "__main__":
    exit(main())
