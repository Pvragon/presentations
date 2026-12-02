#!/bin/bash
# ---
# template: execution
# version: 1.2.0
# summary: "Rebuild the two 261128 context-loading pages (design and explainer) from their committed sources beside them, with their live arguments."
# created: 2026-11-28
# last_updated: 2026-12-02
# maintainer: rowan-anicca
# ---
# Rebuild both 261128 pages with their live arguments. Usage: build.sh <outdir> [extra args]
OUT=${1:-/home/jkhereford/ai-workspace/projects/presentations/pvragon}; shift
cd /home/jkhereford/ai-workspace/team-lib
D=/home/jkhereford/ai-workspace/projects/presentations/pvragon
# The renderer's output is filtered for noise, but its exit status is kept: a failed copy gate (or any render
# error) fails this script, so a stale HTML page is never mistaken for a fresh one.
# --copy-base: the copy gate judges only sentences changed since the committed page in $D, wherever <outdir> is.
# Without it a rebuild into another folder judged every sentence again with a model, and the model raised new
# findings on unchanged copy (final review pass 3, should-fix 15): the build could not reproduce its own page.
render() {
  python3 skills/markdown-to-branded-html/scripts/md_to_branded_html.py "$@" 2>&1 | grep -v '^ok \|contrast'
  local rc=${PIPESTATUS[0]}
  if [ "$rc" -ne 0 ]; then echo "build_261128_context_pages: render of $1 FAILED (exit $rc)" >&2; fi
  return "$rc"
}
fail=0
render $D/261128-context-loading-design.md $OUT/261128-context-loading-design.html --copy-base $D/261128-context-loading-design.html --brand pvragon --share-header --eyebrow "Pvragon · ai-workspace · Context loading" --accent-words 2 --footer "Source: projects/presentations/pvragon/261128-context-loading-design.md." "$@" || fail=1
render $D/261128-rowan-instantiation-explainer.md $OUT/261128-rowan-instantiation-explainer.html --copy-base $D/261128-rowan-instantiation-explainer.html --brand pvragon --share-header --eyebrow "Pvragon · ai-workspace · Context loading" --accent-words 2 --footer "Design: prez pvragon/261128-context-loading-design. Source: projects/presentations/pvragon/261128-rowan-instantiation-explainer.md." "$@" || fail=1
exit $fail
