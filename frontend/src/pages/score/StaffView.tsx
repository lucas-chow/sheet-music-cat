/**
 * The staff view: the score as Verovio engraved it.
 *
 * The notes are found in the rendered page and measured, so an annotation
 * or a lyric sits on the note it belongs to (DEV-UI-14).
 */

import { useEffect, useLayoutEffect, useRef, useState } from "react";

import { MapAdapter } from "../../adapters/types";
import type { NotePosition } from "../../adapters/types";

/** The Verovio toolkit, as this module sees it. */
type VerovioTool = {
  renderToSVG: (pageNo?: number, xmlDeclaration?: boolean) => string;
  getNotatedIdForElement: (xmlId: string) => string;
  setOptions: (options: Record<string, unknown>) => boolean;
  loadData: (data: string) => boolean;
};

/** How the page is engraved. */
const PAGE_OPTIONS: Record<string, unknown> = {
  scale: 40,
  adjustPageHeight: true,
  // The page is as wide as the music needs, so a short piece fills the
  // sheet instead of sitting in the corner of a full page.
  adjustPageWidth: true,
  breaks: "auto",
  header: "none",
  footer: "none",
};

/** The class Verovio gives a note. */
const NOTE_CLASS = "note";

/** The Verovio toolkit, loaded once. */
async function loadToolkit(): Promise<VerovioTool> {
  const [{ default: createModule }, { VerovioToolkit }] = await Promise.all([
    import("verovio/wasm"),
    import("verovio/esm"),
  ]);
  const module = await createModule();
  return new VerovioToolkit(module) as unknown as VerovioTool;
}

/**
 * The staff view.
 *
 * `musicxml` is the score to engrave — with the lyrics written into it,
 * so Verovio lays them out under the notes.
 */
export function StaffView({
  musicxml,
  onAdapter,
}: {
  musicxml: string | null;
  onAdapter?: (adapter: MapAdapter) => void;
}) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const toolRef = useRef<VerovioTool | null>(null);
  const adapterRef = useRef(onAdapter);
  const [engraving, setEngraving] = useState<{
    source: string | null;
    svg: string;
    error: string | null;
  }>({ source: null, svg: "", error: null });

  useEffect(() => {
    adapterRef.current = onAdapter;
  }, [onAdapter]);

  useEffect(() => {
    let current = true;
    if (!musicxml) {
      return;
    }
    void (async () => {
      try {
        const tool = toolRef.current ?? (await loadToolkit());
        toolRef.current = tool;
        tool.setOptions(PAGE_OPTIONS);
        tool.loadData(musicxml);
        if (!current) {
          return;
        }
        setEngraving({ source: musicxml, svg: tool.renderToSVG(1), error: null });
      } catch (reason) {
        if (current) {
          setEngraving({
            source: musicxml,
            svg: "",
            error: reason instanceof Error ? reason.message : String(reason),
          });
        }
      }
    })();
    return () => {
      current = false;
    };
  }, [musicxml]);

  // The engraving on screen is the one made from the score in hand.
  const shown = engraving.source === musicxml ? engraving : { svg: "", error: null };

  // The notes are measured once the page is on the screen, because that is
  // the only moment their size is known.
  useLayoutEffect(() => {
    const container = containerRef.current;
    if (!container || !shown.svg) {
      return;
    }
    const tool = toolRef.current;
    const positions: NotePosition[] = [];
    for (const element of Array.from(container.querySelectorAll(`g.${NOTE_CLASS}`))) {
      const xmlId = element.getAttribute("xml:id") ?? element.getAttribute("id") ?? "";
      const noteId = tool ? tool.getNotatedIdForElement(xmlId) : xmlId;
      if (!noteId) {
        continue;
      }
      // The notehead is the note itself; the group around it also holds the
      // stem and the ledger lines, which would put the mark half a staff
      // above the note it belongs to.
      const head = element.querySelector(".notehead");
      const shape = head?.querySelector("ellipse, path, use") ?? head;
      const box = (shape ?? element).getBoundingClientRect();
      const origin = container.getBoundingClientRect();
      positions.push({
        noteId,
        x: box.left - origin.left,
        y: box.top - origin.top,
        width: box.width,
        height: box.height,
      });
    }
    adapterRef.current?.(new MapAdapter(positions));
  }, [shown.svg]);

  if (shown.error) {
    return (
      <p className="staff-view" role="alert">
        {shown.error}
      </p>
    );
  }

  return (
    <div ref={containerRef} className="staff-view" data-testid="staff-view">
      {shown.svg && <div dangerouslySetInnerHTML={{ __html: shown.svg }} />}
    </div>
  );
}
