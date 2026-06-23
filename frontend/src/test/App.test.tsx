import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import App from "../App";

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });

describe("App", () => {
  it("renders homepage heading", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter>
          <App />
        </MemoryRouter>
      </QueryClientProvider>,
    );
    expect(screen.getByText("RoboPolicy")).toBeInTheDocument();
  });
});
