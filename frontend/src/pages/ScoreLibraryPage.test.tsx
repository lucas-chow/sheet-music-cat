import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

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
    render(
      <MemoryRouter>
        <ScoreLibraryPage />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Canon")).toBeInTheDocument();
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
    render(
      <MemoryRouter>
        <ScoreLibraryPage />
      </MemoryRouter>,
    );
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
    render(
      <MemoryRouter>
        <ScoreLibraryPage />
      </MemoryRouter>,
    );
    expect(await screen.findByText("The backend is down")).toBeInTheDocument();
  });
});
