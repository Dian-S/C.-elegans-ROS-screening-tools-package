# Scellseg analysis package

This directory packages the software-side materials needed to inspect or
reconstruct the observed single-worm image-processing workflow.

## Contents

- `third_party/scellseg-publish/`: upstream Scellseg source, GUI assets,
  examples, and licences pinned to the commit recorded in
  `SOURCE_VERSION.txt` (model-weight files are not included);
- `configs/scellseg_workflow_config.yaml`: observed counts and unresolved
  project-specific settings;
- `scripts/prepare_query_inputs.py`: builds a manifest or materializes the
  `w1` query-image layout from the image metadata;
- `scripts/audit_scellseg_outputs.py`: audits query, mask, preview, single-worm,
  and 8-bit output counts;
- `scripts/run_scellseg_gui.sh`: launches the packaged Scellseg GUI;
- `environment.yml` and `requirements.txt`: installation inputs; and
- `models/README.md`: model provenance and the outstanding project-checkpoint
  requirement.

The project model weights are currently missing and should be obtained from the
algorithm owner. The package therefore supports source inspection and workflow
preparation, but segmentation cannot be reproduced until the confirmed weights
and run parameters are added.

See `docs/scellseg_analysis_workflow.md` in the companion documentation package
for the full workflow, representative archived outputs, and commands.
