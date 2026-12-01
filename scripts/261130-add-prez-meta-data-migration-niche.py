#!/usr/bin/env python3
# ---
# template: execution
# version: 1.0.0
# summary: Add prez meta tags to the rendered data-migration-niche draft and its drafts/index.html card (idempotent).
# created: 2026-11-30
# last_updated: 2026-12-01
# maintainer: rowan-anicca
# ---
"""Usage: python3 261130-add-prez-meta-data-migration-niche.py   (idempotent; run after re-rendering the page)"""
import re, pathlib
R = pathlib.Path.home() / "ai-workspace/projects/presentations/drafts"
page = R / "261130-data-migration-niche.html"
h = page.read_text()
tags = ('<meta name="prez-date" content="2026-11-30">\n<meta name="prez-topic" content="Pvragon">\n'
        '<meta name="prez-summary" content="Is a data migration services specialty viable for Pvragon, and how to launch it.">\n')
if 'name="prez-date"' not in h:
    h = h.replace('<meta name="prez-comments" content="on">', '<meta name="prez-comments" content="on">\n' + tags.rstrip("\n"), 1)
    assert 'name="prez-date"' in h, "anchor missing"
    page.write_text(h)
idx = R / "index.html"; s = idx.read_text()
card = '''    <li>
      <a class="card" href="261130-data-migration-niche">
        <div class="t">Data migration as a Pvragon specialty: market, demand, channels and a launch plan</div>
        <div class="d">Viable as a HubSpot-destination specialty (Salesforce, Pipedrive, Zoho, Dynamics, Intercom) at fixed prices between $149 self-serve tools and $3,000+ agencies. Upwork migration demand is thin; HubSpot agencies are the first channel. Library model, cost curve, risks and a five-client plan.</div>
        <div class="m">Nov 30, 2026</div>
      </a>
    </li>
'''
if 'href="261130-data-migration-niche"' not in s:
    anchor = '    <li>\n      <a class="card" href="261130-sf-hubspot-migration">'
    assert anchor in s
    s = s.replace(anchor, card + anchor, 1); idx.write_text(s)
print("ok")
