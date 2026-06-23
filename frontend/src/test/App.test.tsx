import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import App from "../App";

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });

function renderApp(initialEntry = "/") {
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("App routing", () => {
  it("renders B2C home screen at /", () => {
    renderApp("/");
    // B2C home has the bottom nav
    expect(screen.getByText("Home")).toBeInTheDocument();
  });

  it("renders B2B layout with sidebar at /b2b/fleet", () => {
    renderApp("/b2b/fleet");
    // Sidebar brand name
    expect(screen.getByText("RoboPolicy")).toBeInTheDocument();
    // "Parco Robot" appears in sidebar nav link AND page h1 — use role query for h1
    expect(screen.getByRole("heading", { name: "Parco Robot" })).toBeInTheDocument();
  });
});
