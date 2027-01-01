import { render, screen, fireEvent } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { Header } from "./SiteChrome";

vi.mock("next/navigation", () => ({
  usePathname: () => "/setup/",
}));

it("closes mobile navigation on selection, marks the active route, and Escape returns focus to its summary", () => {
  render(<Header />);
  const setupLinks = screen.getAllByRole("link", { name: "Setup" });
  expect(setupLinks[0]).toHaveAttribute("aria-current", "page");
  expect(setupLinks[1]).toHaveAttribute("aria-current", "page");

  const summary = screen.getByLabelText("Navigation menu");
  const menu = summary.parentElement as HTMLDetailsElement;
  menu.open = true;
  const link = setupLinks[1];
  link.addEventListener("click", (event) => event.preventDefault());
  fireEvent.click(link);
  expect(menu.open).toBe(false);
  menu.open = true;
  fireEvent.keyDown(menu, { key: "Escape" });
  expect(menu.open).toBe(false);
  expect(summary).toHaveFocus();
});
