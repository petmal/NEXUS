FROM python:3.14.7-slim-trixie@sha256:51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d

ARG VCS_REF=unknown
LABEL org.opencontainers.image.revision="${VCS_REF}"

WORKDIR /app

ENV UV_NO_CACHE=1
ENV PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
COPY docs/luna-four-die-matrix.json docs/luna-four-die-confirmation-matrix.json docs/four-die-lookahead-matrix.json ./docs/
COPY docs/workshop-composition-matrix.json docs/artifact-transfer-screen-matrix.json docs/four-die-screen-matrix.json ./docs/
COPY docs/workshop-adaptive-probe-panel.json docs/workshop-adaptive-probe-confirmation.json docs/workshop-adaptive-probe-screen.json docs/workshop-adaptive-probe-pressure.json ./docs/
COPY scripts/preflight_workshop_composition.py scripts/preflight_workshop_probes.py scripts/qualify_workshop_probes.py ./scripts/
COPY scripts/preflight_four_die.py scripts/preflight_four_die_lookahead.py scripts/preflight_four_die_budget.py scripts/preflight_planning.py ./scripts/
COPY docs/three-lab-passage-pilot-matrix.json docs/three-lab-opus-smoke-matrix.json docs/three-lab-screen-matrix.json docs/three-lab-screen-followup-matrix.json docs/three-lab-astra-matrix.json ./docs/
COPY docs/three-lab-multicharge-matrix.json docs/three-lab-multicharge-followup-matrix.json docs/three-lab-multicharge-effort-matrix.json docs/three-lab-multicharge-retest-matrix.json ./docs/
COPY docs/three-lab-frontier-matrix.json docs/three-lab-frontier-paired-matrix.json docs/three-lab-orbit-pair-matrix.json ./docs/
COPY docs/three-lab-frontier-allowance-matrix.json ./docs/
COPY docs/three-lab-recovery-matrix.json docs/three-lab-recovery-canary-matrix.json docs/three-lab-reserve-period-matrix.json ./docs/
COPY docs/three-lab-multicharge-disclosure-matrix.json docs/three-lab-rooms-matrix.json docs/three-lab-stage-a-matrix.json docs/three-lab-precision-matrix.json ./docs/
COPY docs/mixed-pulse-matrix.json docs/ring-memory-pilot-matrix.json docs/coupled-cassette-pilot-matrix.json ./docs/
COPY scripts/preflight_mixed_pulse.py scripts/qualify_mixed_pulse.py scripts/preflight_ring_memory.py scripts/qualify_ring_memory.py scripts/preflight_coupled_cassette.py ./scripts/
COPY scripts/preflight_three_lab.py scripts/three_lab_physics.py scripts/qualify_three_lab_passages.py scripts/qualify_three_lab_precision.py ./scripts/
COPY docs/ring-core-matrix.json docs/workshop-bond-matrix.json ./docs/
COPY scripts/preflight_ring_core.py scripts/preflight_workshop_bonds.py ./scripts/
COPY scripts/preflight_coordination.py ./scripts/
COPY scripts/preflight_interference.py ./scripts/
COPY scripts/preflight_interference_comparison.py ./scripts/
COPY scripts/preflight_cross_axis.py ./scripts/
COPY scripts/fresh_worlds.py ./scripts/
COPY scripts/smoke_planning_service.py ./scripts/
COPY docs/planning-resource-matrix.json ./docs/
COPY docs/coordination-matrix.json ./docs/
COPY docs/interference-matrix.json ./docs/
COPY docs/cross-axis-matrix.json ./docs/
COPY docs/fresh-world-matrix.json ./docs/
COPY scripts/prepare_package.py scripts/preflight_repair.py scripts/preflight_matrix.py scripts/preflight_structural.py scripts/preflight_budget.py scripts/preflight_transfer.py scripts/preflight_history.py scripts/preflight_staged_repair.py scripts/preflight_joint_assembly.py scripts/preflight_discovery.py scripts/preflight_coupled_memory.py scripts/preflight_stateful.py scripts/preflight_revision.py scripts/preflight_td_cycle.py ./scripts/
COPY docs/difficulty-model-matrix.json docs/structural-model-matrix.json docs/budget-diagnostic-matrix.json docs/transfer-model-matrix.json docs/astra-diagnostic-matrix.json docs/history-diagnostic-matrix.json docs/staged-repair-matrix.json docs/joint-assembly-matrix.json docs/discovery-pocs-matrix.json docs/coupled-memory-matrix.json docs/stateful-matrix.json docs/model-revision-matrix.json docs/td-cycle-matrix.json ./docs/

RUN python scripts/prepare_package.py \
    && python -m pip install --no-cache-dir --no-deps uv==0.12.21 \
    && uv sync --frozen --extra server --no-editable \
    && python -c "from nexus.ontology.repair.qualification import require_release; require_release()"

ENTRYPOINT ["nexus"]
