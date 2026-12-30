#!/bin/bash
# Doppelklick im Finder oder Aufruf aus dem Terminal.
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ENV_NAME="${BELEGSCANNER_ENV:-belege}"
INPUT="${BELEGSCANNER_INPUT:-$HOME/Belege/Eingang}"
OUTPUT="${BELEGSCANNER_OUTPUT:-$HOME/Belege/Fertig}"

# Der Finder lädt .zshrc normalerweise nicht. Daher Conda auch ohne conda init
# finden. Bei einem abweichenden Installationspfad BELEGSCANNER_CONDA setzen.
CONDA_BIN=""
for candidate in \
    "${BELEGSCANNER_CONDA:-}" \
    "${CONDA_EXE:-}" \
    "$(command -v conda || true)" \
    "$HOME/miniforge3/bin/conda" \
    "/opt/miniforge3/bin/conda" \
    "$HOME/opt/miniforge3/bin/conda" \
    "/usr/local/miniforge3/bin/conda" \
    "$HOME/miniconda3/bin/conda" \
    "/opt/miniconda3/bin/conda"; do
    if [[ -n "$candidate" && -x "$candidate" && ! -d "$candidate" ]]; then
        CONDA_BIN="$candidate"
        break
    fi
done

if [[ -z "$CONDA_BIN" ]]; then
    echo "Conda nicht gefunden. Bitte Miniforge installieren oder BELEGSCANNER_CONDA setzen." >&2
    echo "Details: README.md" >&2
    exit 1
fi

# Ohne Ordnerargumente die Standardordner nutzen, auch z.B. bei --retry-review.
if [[ $# -eq 0 || "$1" == -* ]]; then
    if [[ "${1:-}" != "--help" && "${1:-}" != "-h" ]]; then
        mkdir -p "$INPUT" "$OUTPUT"
    fi
    set -- "$INPUT" "$OUTPUT" "$@"
fi

# conda run benötigt weder conda activate noch Änderungen an der Benutzer-Shell.
# Ollama darf bereits als App laufen; der Python-Code prüft Server und Modell.
exec "$CONDA_BIN" run --no-capture-output -n "$ENV_NAME" \
    python "$SCRIPT_DIR/belegscanner.py" --model qwen3:8b "$@"
