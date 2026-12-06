#!/usr/bin/env bash
set -euo pipefail

venv="${RUNNER_TEMP:?}/alint"
python3 -m venv "$venv"

# PyPI's publish attestation identifies asamarts/alint's release.yml workflow.
"$venv/bin/python" -m pip install --no-index --no-deps --require-hashes --requirement /dev/stdin <<'REQUIREMENTS'
alint @ https://files.pythonhosted.org/packages/9e/55/cae87da36610808e4817bb9f8baaf5eee4b4ac63116d72235b7552f4260d/alint-0.22.1-py3-none-manylinux_2_17_x86_64.musllinux_1_2_x86_64.whl \
    --hash=sha256:2300a034de8bf56a6385e70aac1724b696b79d835dce4d5f23bf619522e55194
REQUIREMENTS

printf '%s\n' "$venv/bin" >> "${GITHUB_PATH:?}"
