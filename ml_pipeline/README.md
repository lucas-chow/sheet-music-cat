# ml_pipeline

Training only. Nothing here is imported by the backend at run time
([DEV-STRUCT-06](../docs/dev/folder-structure.md)); the backend loads a trained
artefact from `models/`.

## The order of the work

```text
synth_data/generate.py   →  the pages and their labels
synth_data/augment.py    →  the pages that look like the real ones
train/train_detector.py  →  the model, exported as ONNX
evaluate/evaluate.py     →  the numbers, over the real samples
```

## Generating the data

```bash
python -m ml_pipeline.synth_data.generate --count 2000 --target data/synthetic
```

The generator writes the label of every page next to its source. The label is
what went *into* the renderer — never a re-read of the rendered image
([DEV-ML-02](../docs/dev/ml-pipeline.md)).

The renderer is the LilyPond numbered-notation preprocessor; it is not part of
the repository, so its executable comes from the setting
`SMC_NUMBERED_RENDERER`. Without it the generator writes the labels and the
sources and says that it could not render, rather than writing an empty page.

## Augmenting it

The domain gap is the main risk: the real songbooks are low resolution,
compressed, watermarked and skewed. `synth_data/augment.py` makes the synthetic
pages look like that — rotation, perspective, blur, noise, JPEG, a pale
watermark, a lower resolution.

## Training

```bash
python -m ml_pipeline.train.train_detector --dataset data/synthetic/dataset.yaml --output runs/detector
```

The training runs on the DGX Spark; the export is ONNX, so the same artefact
runs on the Mac mini. A change to the export is verified by comparing the
inference results on both machines, not by assuming they match
([DEV-ML-06](../docs/dev/ml-pipeline.md)).

## Measuring it

```bash
python -m ml_pipeline.evaluate.evaluate --expected samples/expected --found data/recognised
```

The numbers come from the **real** samples. Accuracy measured on synthetic data
is a diagnostic, never evidence ([DEV-ML-04](../docs/dev/ml-pipeline.md)). The
comparison itself lives in `tools/musicxml_diff.py`, the same tool
`PROJECT.md` §10.1 names.
