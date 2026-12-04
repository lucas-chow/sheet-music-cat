# Open decisions

Questions that need an answer before the work that depends on them starts. A task that depends on
an item here is stopped and asked ([DEV-WFLOW-06](../dev/ai-agent-workflow.md)) — the answer is
not settled in code.

When an item is answered, it moves to [`decisions.md`](decisions.md) and is struck from this list.

| # | Question | Blocks | Status |
|---|---|---|---|
| 1 | How will the guitar be used — chord strumming only (needing chord diagrams and capo suggestions), or also melody scores and TAB? | Whether chord diagrams and TAB enter Phase 4 (F13) | open |
| 2 | If staff OMR performs poorly on the piano scores (e.g. the dense sixteenth notes in Canon), is manual correction through the correction UI acceptable as the main path, or should the piano scores be imported as MusicXML / MIDI from another source? | The piano OMR target in `PROJECT.md` §10.2 | open |
| 3 | ~~Which OMR engine becomes the default — Audiveris, oemer or homr?~~ | — | **answered** — homr; see [decisions.md](decisions.md) decision 18 |
| 4 | Which Vision LLM provider backs the Phase 3 fallback, and what is the daily call cap? | F9b, the caching design, the cost estimate | open — Phase 3 |
| 5 | Which music font is used for the numbered notation rendering, and is it bundled or mounted? | The numbered notation DOM layout, and whether the font is a dependency or a local file | open |
| 6 | ~~Is the correction UI's original image the uploaded file or the preprocessed image?~~ | — | **answered** — both: the preprocessed page carries the boxes, and the uploaded file sits beside it; see [decisions.md](decisions.md) decision 21 |
| 7 | Does the score library need more than one sort key, or is the creation-time order enough? | The pagination whitelist (DEV-API-17) | open |
