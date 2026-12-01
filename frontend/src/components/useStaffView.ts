/** The staff view: Verovio renders the score, the adapter finds the notes. */

import { useCallback, useEffect, useRef, useState } from "react";

import type { NotePosition, PositionMap } from "../adapters/types";
import { MapAdapter } from "../adapters/types";

type VerovioTool = {
  renderToSVG: (pageNo?: number, xmlDeclaration?: boolean) => string;
  getNotatedIdForElement: (xmlId: string) => string;
  getElementAttr: (xmlId: string) => Record<string, string>;
  setOptions: (options: Record<string, unknown>) => boolean;
  loadData: (data: string) => boolean;
};

const PAGE_OPTIONS: Record<string, unknown> = {
  scale: 40,
  adjustPageHeight: true,
  breaks: "auto",
  header: "none",
  footer: "none",
};

const NOTE_CLASS = "note";

/** Render a score with Verovio and find where its notes are. */
export function useStaffView(musicxml: string | null) {
  const [svg, setSvg] = useState("");
  const [adapter, setAdapter] = useState<MapAdapter | null>(null);
  const [error, setError] = useState<string | null>(null);
  const toolRef = useRef<VerovioTool | null>(null);

  const render = useCallback(async () => {
    if (!musicxml) {
      return;
    }
    try {
      const tool = await getTool(toolRef);
      tool.setOptions(PAGE_OPTIONS);
      tool.loadData(musicxml);
      setSvg(tool.renderToSVG(1));
      setAdapter(buildAdapter(tool));
      setError(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : String(reason));
    }
  }, [musicxml]);

  useEffect(() => {
    void render();
  }, [render]);

  return { svg, adapter, error };
}

/** The Verovio toolkit, loaded once. */
async function getTool(holding: { current: VerovioTool | null }): Promise<VerovioTool> {
  if (holding.current) {
    return holding.current;
  }
  const [{ default: createModule }, { VerovioToolkit }] = await Promise.all([
    import("verovio/wasm"),
    import("verovio/esm"),
  ]);
  const module = await createModule();
  holding.current = new VerovioToolkit(module) as unknown as VerovioTool;
  return holding.current;
}

/**
 * Read the position of every note out of the rendered SVG.
 *
 * Verovio gives every element an id; `getNotatedIdForElement` maps it back to
 * the id the MusicXML carried, which is the id the annotations are anchored to.
 */
function buildAdapter(tool: VerovioTool): MapAdapter {
  const document = parseSvg(tool.renderToSVG(1));
  const positions: NotePosition[] = [];
  for (const element of document.querySelectorAll(`g.${NOTE_CLASS}`)) {
    const xmlId = element.getAttribute("xml:id") ?? element.getAttribute("id");
    if (!xmlId) {
      continue;
    }
    const noteId = tool.getNotatedIdForElement(xmlId);
    if (!noteId) {
      continue;
    }
    const attributes = tool.getElementAttr(xmlId);
    const x = Number(attributes.x ?? 0);
    const y = Number(attributes.y ?? 0);
    const width = Number(attributes.width ?? 0);
    const height = Number(attributes.height ?? 0);
    positions.push({ noteId, x, y, width, height });
  }
  return new MapAdapter(positions);
}

/** The rendered SVG as a document, so the notes can be read from it. */
function parseSvg(svg: string): Document {
  return new DOMParser().parseFromString(svg, "image/svg+xml");
}

/** The positions of the notes, for the layers that draw on them. */
export function positionsOf(adapter: MapAdapter | null): PositionMap {
  return adapter ? adapter.positions() : new Map();
}
