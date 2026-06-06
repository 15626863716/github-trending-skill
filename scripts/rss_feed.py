#!/usr/bin/env python3
"""RSS/Atom feed generator for GitHub Trending."""
import json, sys, io, datetime, argparse, os, xml.etree.ElementTree as ET
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def generate_rss(items, title="GitHub Trending Weekly", output="trending.xml"):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = title
    ET.SubElement(channel, "link").text = "https://github.com/trending"
    ET.SubElement(channel, "description").text = f"Weekly GitHub trending repos - {datetime.date.today()}"
    ET.SubElement(channel, "lastBuildDate").text = datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000")

    for r in items[:30]:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = f"{r.get('full_name','')} STAR:{r.get('stargazers_count',0)}"
        ET.SubElement(item, "link").text = r.get("html_url","")
        ET.SubElement(item, "description").text = (r.get("description") or "")[:300]
        ET.SubElement(item, "pubDate").text = datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000")

    tree = ET.ElementTree(rss)
    tree.write(output, encoding="utf-8", xml_declaration=True)
    print(f"[OK] RSS feed: {output}")

def main():
    p = argparse.ArgumentParser(); p.add_argument("--input", required=True); p.add_argument("--output", default="trending.xml")
    args = p.parse_args()
    with open(args.input, encoding="utf-8") as f: items = json.load(f)
    generate_rss(items, output=args.output)

if __name__ == "__main__": main()
