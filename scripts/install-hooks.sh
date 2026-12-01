#!/bin/sh
set -e
cd "$(dirname "$0")/.."
git config core.hooksPath .githooks
chmod +x .githooks/commit-msg
echo "已启用 .githooks/commit-msg，提交必须带 Actor trailer。"
