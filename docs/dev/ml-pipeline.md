# ML pipeline

Training, synthetic data, model formats and evaluation. Applies to `ml_pipeline/` only.

---

## Rules

| ID | Level | Rule |
|---|---|---|
| DEV-ML-01 | MUST | `ml_pipeline/` is never imported by the backend or the frontend. The backend loads a trained artefact from `models/` ([DEV-STRUCT-06](folder-structure.md)). |
| DEV-ML-02 | MUST | The ground truth is the generator's input. A synthetic sample is generated from a known numbered notation source, and that source — not a re-read of the rendered image — is the label. The symbol positions come from the renderer's own output, never from a human clicking boxes. |
| DEV-ML-03 | MUST | The augmentation matches the real samples. Low resolution, JPEG artifacts, watermarks, skew and the fonts of real songbooks are part of the augmentation set, because the domain gap is the main risk in this project. |
| DEV-ML-04 | MUST | The validation set is real samples only. Accuracy measured on synthetic data is a diagnostic, never evidence. |
| DEV-ML-05 | MUST | A model is exported in a portable format (ONNX). A checkpoint that only one framework can load cannot move between the Mac mini and the DGX Spark. |
| DEV-ML-06 | MUST | The same artefact runs on both machines. A change to the export is verified by comparing inference results on the Mac and on the DGX, not by assuming they match. |
| DEV-ML-07 | MUST | Weights live in `models/` and are git-ignored. A model is identified by name and version, not by the path it happened to be trained at. |
| DEV-ML-08 | MUST | An evaluation writes its numbers down. The result goes into `docs/omr-evaluation.md` (engines) or into the metrics file next to the model (detection accuracy), with the sample set it was measured on. |
| DEV-ML-09 | MUST | The training environment is not the inference environment. The DGX Spark is ARM64 + CUDA; the Mac mini is Apple Silicon without CUDA. A training dependency never enters the backend image. |
| DEV-ML-10 | MUST: The pipeline stays offline | Synthetic data generation, training and evaluation run without a network call. A dataset is not downloaded during a run — it is placed in `data/` by an explicit step. |

## The generator

Synthetic data comes from GNU LilyPond plus the LilyPond numbered-notation preprocessor. It is
not part of the repository, so its executable comes from the setting
`SMC_NUMBERED_RENDERER`; without it the generator writes the labels and the sources and says
that it could not render.

Its input text is the ground truth ([DEV-ML-02](#rules)); its LilyPond SVG output gives the
symbol positions, so no annotation is needed.

## Note on the two machines

Both are ARM64, so a container image built for `linux/arm64` runs on the Mac mini and on the
DGX Spark without a second build ([DEV-TOOL-11](tooling-and-ci.md)). The difference is the
accelerator: CUDA is available on the DGX only, so the backend image carries a CPU inference
runtime and the training runs happen on the DGX with its own image.
