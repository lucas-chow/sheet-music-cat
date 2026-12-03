import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { I18nProvider } from "../../contexts/I18nContext";
import { ScoreLibraryPage } from "./ScoreLibraryPage";

const LIBRARY = {
  items: [
    {
      id: "sco_1",
      title: "Canon",
      notation: "staff",
      view: "staff",
      transposition: 0,
      target_key: null,
      accidental_preference: "auto",
      measure_count: 12,
      created_at: "2026-12-01T10:00:00Z",
      updated_at: "2026-12-01T10:00:00Z",
    },
  ],
  page: 1,
  page_size: 20,
  total: 1,
};

function renderLibrary() {
  return render(
    <MemoryRouter>
      <I18nProvider>
        <ScoreLibraryPage />
      </I18nProvider>
    </MemoryRouter>,
  );
}

function stubLibrary() {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      new Response(JSON.stringify(LIBRARY), { headers: { "Content-Type": "application/json" } }),
    ),
  );
}

describe("the score library", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("lists the scores the backend holds", async () => {
    stubLibrary();
    renderLibrary();
    expect(await screen.findByText("Canon")).toBeInTheDocument();
  });

  it("shows how many measures a score has", async () => {
    stubLibrary();
    renderLibrary();
    expect(await screen.findByText("12 measures")).toBeInTheDocument();
  });

  it("says so when there is nothing yet", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ items: [], page: 1, page_size: 20, total: 0 }), {
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );
    renderLibrary();
    expect(await screen.findByText(/No scores yet/)).toBeInTheDocument();
  });

  it("shows what went wrong", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "The backend is down", code: "UNKNOWN" }), {
          status: 500,
          headers: { "Content-Type": "application/json" },
        }),
      ),
    );
    renderLibrary();
    expect(await screen.findByText("The backend is down")).toBeInTheDocument();
  });
});
