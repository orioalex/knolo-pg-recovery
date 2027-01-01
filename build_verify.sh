#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
export PATH="$ROOT/tools/node_modules/.bin:$PATH"
unset GROK_HOME KNOLO_BOX_SKILLS KNOLO_BOX_MANAGED_SKILLS KNOLO_BOX_MEMORY KNOLO_BOX_TRANSCRIPTS KNOLO_BOX_FILES KNOLO_BOX_AGENT_ID KNOLO_BOX_SESSION_ID KNOLO_BOX_AUTO_REBUILD KNOLO_MCP_CONFIG KNOLO_HUB_URL
RUN="$ROOT/${1:-run-v1}"
mkdir "$RUN"
export HOME="$RUN/publisher"
mkdir -p "$HOME/managed-skills"
knolo-box init --config "$HOME/box.config.json" --skills "$ROOT/pack-src" --managed-skills "$HOME/managed-skills" --agent publisher
knolo-box build --config "$HOME/box.config.json"
knolo-box export --config "$HOME/box.config.json" --out "$RUN/export" --license Apache-2.0
mkdir -p "$RUN/receiver/image" "$RUN/receiver/audit" "$RUN/proof"
cp "$HOME/.knolo/box/skills.v5" "$HOME/.knolo/box/policy.json" "$RUN/receiver/image/"
export HOME="$RUN/receiver"
pack="$HOME/image/skills.v5"
knolo verify "$pack" > "$RUN/proof/image-verify.json"
pin=$(sha256sum "$pack" | cut -d' ' -f1)
knolo mount add "sha256:$pin" --path "$pack" --policy "$HOME/image/policy.json" --config "$HOME/knolo-mcp.json" --id skills --agent receiver --audit-dir "$HOME/audit"
python3 "$ROOT/query_mcp.py" "$HOME/knolo-mcp.json" "$RUN/proof"
for audit in "$HOME/audit"/qr_*.json; do
  id=$(basename "$audit" .json)
  knolo receipt export "$id" --config "$HOME/knolo-mcp.json" --out "$RUN/proof/$id.receipt.json" --redact
  knolo receipt verify "$RUN/proof/$id.receipt.json" --pack "$pack" > "$RUN/proof/$id.verify.json"
  knolo receipt cite "$RUN/proof/$id.receipt.json" --pack "$pack" > "$RUN/proof/$id.cite.json"
done
python3 - "$RUN" <<'PY'
import pathlib,sys,json
p=pathlib.Path(sys.argv[1]); pack=p/'receiver/image/skills.v5'
bad=bytearray(pack.read_bytes());bad[-1]^=1;(p/'tampered.v5').write_bytes(bad)
v=list((p/'proof').glob('*.verify.json'))
assert len(v)==3 and all(json.loads(x.read_text())['ok'] for x in v)
print('three receipt verifications OK')
PY
first=$(find "$RUN/proof" -name '*.receipt.json' | head -1)
if knolo receipt verify "$first" --pack "$RUN/tampered.v5" > "$RUN/proof/tamper.log" 2>&1; then echo 'unexpected tampered verification'; exit 1; fi
echo "tampered image correctly rejected; sha256 $pin"
