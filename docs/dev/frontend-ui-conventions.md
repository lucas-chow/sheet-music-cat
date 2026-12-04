# Frontend UI conventions

MUI + Emotion, pages, routing, the API client, state, the score canvas and i18n.

---

## Styling

### DEV-UI-01 — MUST: The MUI theme is the single source of tokens

Colours, spacing, typography and breakpoints come from the theme (`useTheme()`). No hard-coded hex
colours, pixel values or re-derived one-off shades.

### DEV-UI-02 — MUST: One styling approach

Emotion via `sx` or `styled()`; `Stack`, `Box` and MUI's grid for layout. Inline `style={...}` is
a smell. No Tailwind, no CSS modules beyond the top-level `App.css` / `index.css`.

### DEV-UI-03 — MUST: MUI components over raw HTML

`<Button>`, `<TextField>`, `<Table>` — not `<button>`, `<input>`, `<table>`. The one exception is
the score canvas: the SVG that Verovio emits and the numbered notation DOM are rendered as they are, because
their element ids are the contract with the annotation layer ([DEV-UI-14](#the-score-canvas)).

## Pages and routing

### DEV-UI-04 — MUST: Page-specific parts live with the page

A page starts as `pages/<domain>/<Page>.tsx`. Its dialogs, fields and subviews sit beside it, in
subfolders once they grow. `src/components/` is for parts used by two or more pages.

### DEV-UI-05 — MUST: react-router-dom v7, one central route table

Route-level code is lazy-loaded. Paths are lowercase and hyphenated (`/score/:scoreId`).

## API client

### DEV-UI-06 — MUST: One shared API client

Every backend call goes through `frontend/src/services/api.ts`, which carries the base URL and
normalises errors into a typed `ApiError`. Components and hooks call named functions exported by
that module, never the transport.

### DEV-UI-07 — MUST NOT: Raw HTTP outside the designated clients

No `fetch()`, `XMLHttpRequest` or HTTP library outside `services/api.ts`, the one client. The
browser makes no request to an external service — every byte comes from the local backend.

### DEV-UI-08 — MUST: Components call typed API functions

Parameters and return types come from the generated `schema.d.ts` ([DEV-HELP-05](helpers-and-types.md)).

## State

### DEV-UI-10 — MUST: The narrowest state tier that works

| Tier | Use for | Not for |
|---|---|---|
| Local (`useState`, `useReducer`) | One screen's view state, form drafts | Anything another page or the menu needs |
| Context | Session-wide: the loaded score, the current view mode | Per-screen filters |
| Store (`src/store/`) | The score document and its undo history — shared by the canvas, the toolbar and the correction UI | Anything only one component reads |
| URL / route | What should survive refresh (the open score) | Secrets, transient UI |

Before lifting into a context ask: "what breaks if this resets on navigation?" If nothing, keep
it local.

### DEV-UI-11 — MUST: One hook shape for loading, error and data

```typescript
const { data, isLoading, error } = useScores(page);
```

### DEV-UI-12 — MUST NOT: Add a data-fetching library

No SWR, React Query or similar without a recorded decision in
[`decisions.md`](../project/decisions.md).

### DEV-UI-13 — MUST NOT: Use `any`

`unknown` at the boundary; the first receiver narrows it. Compiler settings:
[DEV-TOOL-08](tooling-and-ci.md).

## The score canvas

### DEV-UI-14 — MUST: Every element is addressed by note ID, never by position

The canvas holds one coordinate adapter (`src/adapters/`) that maps a note ID to a screen
position, for the staff SVG and for the numbered notation DOM alike. The annotation layer, the highlight on
click and the correction overlay all go through it. No component computes a note's position from
its index in an array, and no annotation stores a pixel coordinate.

The adapter is the only place that knows about Verovio's element ids and about the numbered notation layout.

### DEV-UI-15 — MUST: The two notations render from the same score state

Switching between the staff view, the numbered-notation view and the side-by-side view re-renders the same
score; it never triggers a re-recognition and never fetches a different document. The view mode
is display state.

### DEV-UI-16 — MUST: The note ID is stable for the life of the score

The ID is assigned when the score is recognised and survives transposition, re-layout and
re-recognition. A component that needs to remember something about a note keys it by that ID.

## i18n

### DEV-UI-17 — MUST: UI chrome through `t(key)`; score data keeps its own language

Buttons, menus, labels and messages go through `t(key)` from the i18n context. Add each new key
with **both** English and zh-HK values in the same commit. Data is not translated: a title, a
lyric line and a chord symbol are shown as they were recognised — see the
[DEV-UI-17 override](../project/overrides.md).

### DEV-UI-18 — MUST: Bilingual *data* goes through `pickLocalized`

A value that arrives in both languages on a data row (an English and a Chinese title, an
`ENAME` / `CNAME` pair) has no translation key. Use
`pickLocalized(language, english, chinese)` from `utils/localized.ts`, with `language` from
`useI18n()`.

```tsx
<p>{isZh ? score.titleZh : score.title}</p>                  // wrong
<p>{pickLocalized(language, score.title, score.titleZh)}</p> // right
```

### DEV-UI-20 — MUST: The icons are Font Awesome, drawn through MUI's `SvgIcon`

`@fortawesome/free-solid-svg-icons` holds the paths; `components/icons.tsx` turns them into
MUI `SvgIcon` components, so every icon takes `color`, `fontSize` and `sx` like the rest of the
interface (DEV-UI-01). The paths are bundled into the build, so no host is contacted at run time
(DEV-UI-19).

### DEV-UI-21 — MUST: A freehand mark is anchored to a note, like every other annotation

A stroke the user draws on the sheet is stored as a path measured from the note it was drawn
nearest, and it is written back on that note. The mark therefore travels with the note when the
score is transposed, the way the text, the highlight, the fingering and the dynamics do
(DEV-UI-14).

### DEV-UI-19 — MUST NOT: Load code, styles or images from a third-party host at run time

The page's Content-Security-Policy allows only this origin. Verovio's WASM, the SoundFont and the
music fonts are bundled or served locally. A new external host is a reviewed change to the
policy, not a URL in a component.
