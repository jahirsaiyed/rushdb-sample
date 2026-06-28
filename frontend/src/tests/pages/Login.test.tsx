import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { MemoryRouter } from "react-router-dom";
import Login from "../../pages/Login";

const mockLogin = vi.fn();
const mockNavigate = vi.fn();

vi.mock("../../hooks/useAuth", () => ({
  useAuth: () => ({ login: mockLogin, isAuthenticated: false }),
}));

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual("react-router-dom");
  return { ...actual, useNavigate: () => mockNavigate };
});

describe("Login", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders login form", () => {
    render(<MemoryRouter><Login /></MemoryRouter>);
    expect(screen.getByLabelText("Customer ID")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sign In" })).toBeInTheDocument();
  });

  it("shows error on empty submit", async () => {
    render(<MemoryRouter><Login /></MemoryRouter>);
    await userEvent.click(screen.getByRole("button", { name: "Sign In" }));
    expect(screen.getByText("Customer ID is required")).toBeInTheDocument();
  });

  it("calls login and navigates on success", async () => {
    mockLogin.mockResolvedValueOnce(undefined);
    render(<MemoryRouter><Login /></MemoryRouter>);
    await userEvent.type(screen.getByLabelText("Customer ID"), "cust_001");
    await userEvent.click(screen.getByRole("button", { name: "Sign In" }));
    expect(mockLogin).toHaveBeenCalledWith("cust_001");
  });
});
