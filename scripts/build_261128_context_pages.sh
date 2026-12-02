#!/bin/bash
# ---
# template: execution
# version: 1.0.0
# summary: "Rebuild the two 261128 context-loading pages (design and explainer) from their committed sources beside them, with their live arguments."
# created: 2026-11-28
# last_updated: 2026-12-02
# maintainer: rowan-anicca
# ---
# Rebuild both 261128 pages with their live arguments. Usage: build.sh <outdir> [extra args]
OUT=${1:-/home/jkhereford/ai-workspace/projects/presentations/pvragon}; shift
cd /home/jkhereford/ai-workspace/team-lib
D=/home/jkhereford/ai-workspace/projects/presentations/pvragon
python3 skills/markdown-to-branded-html/scripts/md_to_branded_html.py $D/261128-context-loading-design.md $OUT/261128-context-loading-design.html --brand pvragon --share-header --eyebrow "Pvragon · ai-workspace · Context loading" --accent-words 2 --footer "Source: projects/presentations/pvragon/261128-context-loading-design.md." "$@" 2>&1 | grep -v '^ok \|contrast'
python3 skills/markdown-to-branded-html/scripts/md_to_branded_html.py $D/261128-rowan-instantiation-explainer.md $OUT/261128-rowan-instantiation-explainer.html --brand pvragon --share-header --eyebrow "Pvragon · ai-workspace · Context loading" --accent-words 2 --footer "Design: prez pvragon/261128-context-loading-design. Source: projects/presentations/pvragon/261128-rowan-instantiation-explainer.md." "$@" 2>&1 | grep -v '^ok \|contrast'
