import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LyricsDemoProvider } from "./LyricsDemo";

const mockPathname = vi.fn<() => string | null>(() => "/");

vi.mock("next/navigation", () => ({
  usePathname: () => mockPathname(),
}));

afterEach(() => {
  mockPathname.mockReturnValue("/");
});

describe("LyricsDemoProvider ergonomics", () => {
  it("exposes a 1-tap minimize button in the titlebar that collapses to bubble and restores cleanly", async () => {
    render(
      <LyricsDemoProvider>
        <div id="experience">
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    const demoRegion = screen.getByRole("region", { name: "Floating lyrics demo" });
    await waitFor(() => {
      expect(demoRegion).toHaveAttribute("data-positioned", "true");
    });

    const minimizeButton = screen.getByRole("button", {
      name: "Minimize lyrics window to bubble",
    });
    fireEvent.click(minimizeButton);

    const restoreButton = screen.getByRole("button", { name: "Restore lyrics window" });
    expect(restoreButton).toBeInTheDocument();

    fireEvent.click(restoreButton);
    expect(
      screen.getByRole("button", { name: "Minimize lyrics window to bubble" }),
    ).toBeInTheDocument();
  });

  it("starts minimized in the corner bubble on direct visits to secondary guide routes", async () => {
    mockPathname.mockReturnValue("/privacy/");

    render(
      <LyricsDemoProvider>
        <main>Privacy policy</main>
      </LyricsDemoProvider>,
    );

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Restore lyrics window" })).toBeInTheDocument();
    });
    expect(
      screen.queryByRole("button", { name: "Minimize lyrics window to bubble" }),
    ).not.toBeInTheDocument();
  });
});
