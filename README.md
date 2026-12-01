# sheet-music-cat

Sheet Music Studio — upload a printed score (PDF or image), recognise it locally with OMR/OCR,
and edit it as MusicXML: transpose, change key signatures, annotate, add lyrics, practise.

| Read this | For |
|---|---|
| [`PROJECT.md`](PROJECT.md) | The specification and the phase plan |
| [`AGENTS.md`](AGENTS.md) | The entry point for anyone changing the repository |
| [`docs/dev/`](docs/dev/) | The engineering rules |
| [`docs/project/`](docs/project/) | Domain knowledge, decisions, open questions |

## Running it

```bash
cp docker/.env.example docker/.env
make dev      # API on 127.0.0.1:8000, web on 127.0.0.1:5173
```

Everything runs in containers (`linux/arm64`); `make help` lists the commands.

## Status

The repository holds the specification and the rules. The application is Phase 0 of
[`PROJECT.md`](PROJECT.md) — no code yet.
