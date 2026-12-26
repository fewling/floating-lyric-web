import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import NotFound from "./not-found";

describe("NotFound page", () => {
  it("renders a branded M3E 404 heading and recovery navigation links", () => {
    render(<NotFound />);
    expect(
      screen.getByRole("heading", { level: 1, name: /This page isn’t here/i }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Back to overview/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Android setup guide/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /LRC & \.elrc guide/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Support/i })).toBeInTheDocument();
  });
});
