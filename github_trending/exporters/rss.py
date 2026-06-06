#!/usr/bin/env python3
"""RSS/Atom exporter."""
from ..exporters import BaseExporter, register_exporter
import datetime, xml.etree.ElementTree as ET

@register_exporter
class RSSExporter(BaseExporter):
    name = "rss"
    
    def export(self, items, output_path, top_n=15):
        rss = ET.Element("rss", version="2.0")
        ch = ET.SubElement(rss, "channel")
        ET.SubElement(ch, "title").text = "GitHub Trending Weekly"
        ET.SubElement(ch, "link").text = "https://github.com/trending"
        ET.SubElement(ch, "description").text = f"Weekly trending - {datetime.date.today()}"
        for r in items[:top_n]:
            it = ET.SubElement(ch, "item")
            ET.SubElement(it, "title").text = f"{r.get('full_name','')} STAR:{r.get('stargazers_count',0)}"
            ET.SubElement(it, "link").text = r.get("html_url","")
            ET.SubElement(it, "description").text = (r.get("description") or "")[:300]
        ET.ElementTree(rss).write(output_path, encoding="utf-8", xml_declaration=True)
        return output_path
