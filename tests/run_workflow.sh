#!/usr/bin/env bash
# Start a workflow on a branch, wait for it and fail if it fails.   run_workflow.sh FILE BRANCH COMMIT
# For .github/workflows/rules-freshness.yml: pushes made with GITHUB_TOKEN start no workflow, workflow_dispatch does.
set -euo pipefail
file=$1 branch=$2 commit=$3
gh workflow run "$file" --ref "$branch"
for _ in $(seq 30); do
  sleep 5
  id=$(gh run list --workflow "$file" --commit "$commit" --event workflow_dispatch --limit 1 --json databaseId --jq '.[0].databaseId // empty')
  [ -n "$id" ] && break
done
[ -n "$id" ] || { echo "FAIL: $file did not start on $commit"; exit 1; }
echo "run=$id" >> "$GITHUB_OUTPUT"
echo "$file: $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$id"
gh run watch "$id" --interval 20 --exit-status > /dev/null
