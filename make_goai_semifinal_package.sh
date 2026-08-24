#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
output="${1:-$root/GOAI_SEMIFINAL_PACKAGE.zip}"
python_bin="${PYTHON:-python3}"
pytest_bin="${PYTEST:-$root/.deps/bin/pytest}"

test -x "$pytest_bin" || { echo "pytest is required: $pytest_bin" >&2; exit 1; }
git -C "$root" diff --quiet --exit-code || {
  echo "tracked worktree changes must be committed before packaging" >&2
  exit 1
}
git -C "$root" diff --cached --quiet --exit-code || {
  echo "staged changes must be committed before packaging" >&2
  exit 1
}

test_output="$(PYTHONPATH="$root:$root/.deps" "$pytest_bin" -q)"
printf '%s\n' "$test_output"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
stage="$tmp/opportunity-memory-agent"
mkdir -p "$stage"
git -C "$root" archive HEAD | tar -x -C "$stage"

rm -rf "$stage/devpost_demo_narration" "$stage/goai_demo_narration"
rm -f "$stage/assets/opportunity-memory-agent-devpost-1080p.mp4"
rm -f "$stage/GOAI_SUBMISSION_PACKAGE.zip" "$stage/GOAI_SEMIFINAL_PACKAGE.zip"

PYTHONPATH="$root:$root/.deps" "$python_bin" \
  "$root/scripts/run_semifinal_benchmark.py" \
  --output "$stage/GOAI_SEMIFINAL_BENCHMARK.json" >/dev/null

commit="$(git -C "$root" rev-parse HEAD)"
python_version="$($python_bin --version 2>&1)"
{
  echo "GOAI semifinal candidate package manifest"
  echo "status=candidate material; does not claim semifinal qualification"
  echo "source_commit=$commit"
  echo "python=$python_version"
  echo "test_command=PYTHONPATH=.:.deps .deps/bin/pytest -q"
  echo "test_result=$test_output"
  echo
  echo "artifact_sha256:"
  (cd "$stage" && sha256sum \
    GOAI_SEMIFINAL_PROPOSAL.md \
    GOAI_SEMIFINAL_READINESS.md \
    GOAI_SEMIFINAL_DEMO_SCRIPT.md \
    GOAI_SEMIFINAL_BENCHMARK.json \
    assets/goai-semifinal-architecture.svg \
    scripts/run_semifinal_benchmark.py \
    README.md \
    requirements.txt)
} > "$stage/GOAI_SEMIFINAL_MANIFEST.txt"

rm -f "$output"
(cd "$tmp" && "$python_bin" -m zipfile -c "$output" opportunity-memory-agent)
"$python_bin" -m zipfile -t "$output"
echo "created $output"
sha256sum "$output"
