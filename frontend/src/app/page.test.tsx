import { fireEvent, render, screen } from "@testing-library/react";
import HomePage from "./page";

describe("HomePage", () => {
  it("renders title and mode buttons", () => {
    render(<HomePage />);
    expect(screen.getByText("Photo Converter")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "JPG to IMG" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "HEIC to PNG" })).toBeInTheDocument();
  });

  it("shows validation message when convert clicked without file", () => {
    render(<HomePage />);
    fireEvent.click(screen.getByRole("button", { name: "Convert and Download" }));
    expect(screen.getByText("Please choose a file first.")).toBeInTheDocument();
  });
});
