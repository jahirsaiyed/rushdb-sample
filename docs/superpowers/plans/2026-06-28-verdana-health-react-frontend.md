# Verdana Health React Frontend — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a customer-facing React chat app that connects to the existing Customer Support Agent FastAPI backend, styled with an adapted Verdana Health design system.

**Architecture:** Vite + React SPA with a thin custom component layer built on Tailwind design tokens. The app uses WebSocket for real-time chat with REST fallback, stores auth tokens in localStorage, and talks to the backend on port 8000.

**Tech Stack:** Vite, React 18, TypeScript, Tailwind CSS v4, react-router-dom v7, Vitest + React Testing Library

## Global Constraints

- All frontend code lives in `frontend/` directory at project root
- Node >= 18, npm for package management
- Backend runs at `http://localhost:8000`
- WebSocket endpoint: `ws://localhost:8000/ws/v1/conversations/{conv_id}?token={jwt}`
- WS message protocol: send `{"type":"message","content":"..."}`, receive `{"type":"typing"}`, `{"type":"chunk","content":"..."}`, `{"type":"done","message_id":"...","metadata":{...}}`
- REST auth: `Authorization: Bearer {token}` header on all requests
- Dev token: `POST /api/v1/dev/token?customer_id={id}&role={role}` returns `{"token":"...","customer_id":"...","role":"..."}`
- Memory endpoint requires `role=admin` in JWT
- Colors: Primary #0F172A, Accent #0D9488, Slate #64748B, Background #F8FAFC, Surface #FFFFFF
- Fonts: Plus Jakarta Sans (headings), DM Sans (body), Fira Code (mono)
- Spacing base: 8px. Radius default: 8px.

---

### Task 1: Project Scaffold + Tailwind Design Tokens

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tsconfig.app.json`
- Create: `frontend/tsconfig.node.json`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/styles/index.css`
- Create: `frontend/src/vite-env.d.ts`

**Interfaces:**
- Consumes: nothing (first task)
- Produces: A running Vite dev server with Tailwind configured. All design tokens available as Tailwind classes. `App` component renders a "Hello Verdana Health" placeholder.

- [ ] **Step 1: Scaffold Vite + React + TypeScript project**

```bash
cd D:/Garage/rushdb-sample
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm install -D tailwindcss @tailwindcss/vite
npm install react-router-dom@7
```

- [ ] **Step 2: Configure Vite with Tailwind plugin**

Replace `frontend/vite.config.ts`:

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
      "/ws": {
        target: "ws://localhost:8000",
        ws: true,
      },
    },
  },
});
```

- [ ] **Step 3: Set up Tailwind CSS with design tokens**

Replace `frontend/src/styles/index.css`:

```css
@import "tailwindcss";

@theme {
  /* Colors */
  --color-navy: #0F172A;
  --color-navy-hover: #020617;
  --color-navy-light: #0F172A0A;
  --color-slate: #64748B;
  --color-slate-light: #475569;
  --color-teal: #0D9488;
  --color-teal-hover: #0F766E;
  --color-bg: #F8FAFC;
  --color-surface: #FFFFFF;
  --color-border: #E2E8F0;
  --color-border-light: #F1F5F9;
  --color-success: #22C55E;
  --color-success-text: #16A34A;
  --color-success-bg: #22C55E15;
  --color-warning: #EAB308;
  --color-warning-text: #CA8A04;
  --color-warning-bg: #EAB30815;
  --color-error: #EF4444;
  --color-error-text: #DC2626;
  --color-error-bg: #EF444415;
  --color-info: #0EA5E9;
  --color-disabled-bg: #F1F5F9;
  --color-focus-ring: #0F172A18;
  --color-error-ring: #EF444418;

  /* Typography */
  --font-heading: "Plus Jakarta Sans", sans-serif;
  --font-body: "DM Sans", sans-serif;
  --font-mono: "Fira Code", monospace;

  /* Spacing (8px base) */
  --spacing-xs: 4px;
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --spacing-lg: 24px;
  --spacing-xl: 32px;
  --spacing-2xl: 48px;
  --spacing-3xl: 64px;

  /* Border Radius */
  --radius-sm: 4px;
  --radius-DEFAULT: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-full: 9999px;

  /* Shadows (Elevation) */
  --shadow-sm: 0 1px 3px #0F172A08;
  --shadow-DEFAULT: 0 2px 6px #0F172A0D;
  --shadow-md: 0 4px 16px #0F172A12;
  --shadow-lg: 0 8px 32px #0F172A1A;
}

@layer base {
  body {
    font-family: var(--font-body);
    background-color: var(--color-bg);
    color: var(--color-navy);
    font-size: 16px;
    line-height: 1.6;
    margin: 0;
  }

  h1, h2, h3, h4 {
    font-family: var(--font-heading);
  }

  code, pre {
    font-family: var(--font-mono);
    font-size: 14px;
  }
}
```

- [ ] **Step 4: Add Google Fonts to index.html**

Replace the `<head>` content in `frontend/index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Support Chat</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fira+Code:wght@400&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap"
      rel="stylesheet"
    />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 5: Set up App entry point**

Replace `frontend/src/App.tsx`:

```tsx
export default function App() {
  return (
    <div className="flex items-center justify-center min-h-screen bg-bg">
      <h1 className="font-heading text-[40px] font-bold leading-[1.15] text-navy">
        Support Chat
      </h1>
    </div>
  );
}
```

Replace `frontend/src/main.tsx`:

```tsx
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles/index.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
```

- [ ] **Step 6: Verify dev server runs**

```bash
cd frontend && npm run dev
```

Expected: Browser opens at `http://localhost:5173` showing "Support Chat" in Plus Jakarta Sans, navy text on #F8FAFC background.

- [ ] **Step 7: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/
git commit -m "feat: scaffold React frontend with Vite + Tailwind design tokens"
```

---

### Task 2: UI Component Library

**Files:**
- Create: `frontend/src/components/ui/Button.tsx`
- Create: `frontend/src/components/ui/Input.tsx`
- Create: `frontend/src/components/ui/Card.tsx`
- Create: `frontend/src/components/ui/Chip.tsx`
- Create: `frontend/src/components/ui/Avatar.tsx`
- Create: `frontend/src/components/ui/Spinner.tsx`
- Create: `frontend/src/components/ui/Toast.tsx`
- Create: `frontend/src/components/ui/index.ts`
- Create: `frontend/src/tests/components/ui/Button.test.tsx`
- Create: `frontend/src/tests/components/ui/Input.test.tsx`

**Interfaces:**
- Consumes: Tailwind design tokens from Task 1
- Produces: Importable `Button`, `Input`, `Card`, `Chip`, `Avatar`, `Spinner`, `Toast` components from `@/components/ui`

- [ ] **Step 1: Install test dependencies**

```bash
cd frontend
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom
```

Add to `frontend/vite.config.ts` (add the `test` block):

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
      "/ws": {
        target: "ws://localhost:8000",
        ws: true,
      },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/tests/setup.ts"],
  },
});
```

Create `frontend/src/tests/setup.ts`:

```ts
import "@testing-library/jest-dom/vitest";
```

- [ ] **Step 2: Write Button tests**

Create `frontend/src/tests/components/ui/Button.test.tsx`:

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";
import { Button } from "../../../components/ui";

describe("Button", () => {
  it("renders children text", () => {
    render(<Button>Click me</Button>);
    expect(screen.getByRole("button", { name: "Click me" })).toBeInTheDocument();
  });

  it("calls onClick when clicked", async () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Click</Button>);
    await userEvent.click(screen.getByRole("button"));
    expect(onClick).toHaveBeenCalledOnce();
  });

  it("does not call onClick when disabled", async () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick} disabled>Click</Button>);
    await userEvent.click(screen.getByRole("button"));
    expect(onClick).not.toHaveBeenCalled();
  });

  it("renders primary variant by default", () => {
    render(<Button>Primary</Button>);
    const btn = screen.getByRole("button");
    expect(btn.className).toContain("bg-navy");
  });

  it("renders destructive variant", () => {
    render(<Button variant="destructive">Delete</Button>);
    const btn = screen.getByRole("button");
    expect(btn.className).toContain("bg-error");
  });
});
```

- [ ] **Step 3: Run tests to verify they fail**

```bash
cd frontend && npx vitest run src/tests/components/ui/Button.test.tsx
```

Expected: FAIL — module not found

- [ ] **Step 4: Implement Button component**

Create `frontend/src/components/ui/Button.tsx`:

```tsx
import { type ButtonHTMLAttributes } from "react";

type ButtonVariant = "primary" | "secondary" | "ghost" | "destructive";
type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary: "bg-navy text-surface hover:bg-navy-hover",
  secondary: "bg-transparent text-navy border border-navy hover:bg-navy-light",
  ghost: "bg-transparent text-slate-light hover:bg-border-light",
  destructive: "bg-error text-surface hover:bg-error-text",
};

const sizeClasses: Record<ButtonSize, string> = {
  sm: "px-[14px] py-[6px] text-sm h-8",
  md: "px-[22px] py-[10px] text-sm h-[42px]",
  lg: "px-7 py-3 text-base h-12",
};

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  disabled,
  children,
  ...props
}: ButtonProps) {
  return (
    <button
      className={`inline-flex items-center justify-center font-medium rounded-DEFAULT transition-colors cursor-pointer
        ${variantClasses[variant]} ${sizeClasses[size]}
        ${disabled ? "opacity-40 cursor-not-allowed pointer-events-none" : ""}
        ${className}`}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
}
```

- [ ] **Step 5: Run Button tests to verify they pass**

```bash
cd frontend && npx vitest run src/tests/components/ui/Button.test.tsx
```

Expected: All 5 tests PASS

- [ ] **Step 6: Write Input tests**

Create `frontend/src/tests/components/ui/Input.test.tsx`:

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";
import { Input } from "../../../components/ui";

describe("Input", () => {
  it("renders with label", () => {
    render(<Input label="Email" />);
    expect(screen.getByLabelText("Email")).toBeInTheDocument();
  });

  it("shows error message", () => {
    render(<Input label="Email" error="Required field" />);
    expect(screen.getByText("Required field")).toBeInTheDocument();
  });

  it("shows helper text", () => {
    render(<Input label="Email" helperText="We'll never share it" />);
    expect(screen.getByText("We'll never share it")).toBeInTheDocument();
  });

  it("calls onChange on input", async () => {
    const onChange = vi.fn();
    render(<Input label="Name" onChange={onChange} />);
    await userEvent.type(screen.getByLabelText("Name"), "hello");
    expect(onChange).toHaveBeenCalled();
  });
});
```

- [ ] **Step 7: Run Input tests to verify they fail**

```bash
cd frontend && npx vitest run src/tests/components/ui/Input.test.tsx
```

Expected: FAIL

- [ ] **Step 8: Implement Input component**

Create `frontend/src/components/ui/Input.tsx`:

```tsx
import { type InputHTMLAttributes, useId } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
}

export function Input({
  label,
  error,
  helperText,
  className = "",
  disabled,
  ...props
}: InputProps) {
  const id = useId();

  return (
    <div className="flex flex-col gap-[6px]">
      {label && (
        <label
          htmlFor={id}
          className="text-sm font-medium text-navy"
        >
          {label}
        </label>
      )}
      <input
        id={id}
        className={`h-[42px] px-[14px] py-[10px] rounded-DEFAULT border text-sm font-body text-navy
          transition-all outline-none
          ${error
            ? "border-2 border-error shadow-[0_0_0_3px_var(--color-error-ring)]"
            : "border-border hover:border-navy focus:border-2 focus:border-navy focus:shadow-[0_0_0_3px_var(--color-focus-ring)]"
          }
          ${disabled ? "bg-disabled-bg border-border cursor-not-allowed" : "bg-surface"}
          ${className}`}
        disabled={disabled}
        aria-invalid={!!error}
        aria-describedby={error ? `${id}-error` : helperText ? `${id}-helper` : undefined}
        {...props}
      />
      {error && (
        <p id={`${id}-error`} className="text-xs text-error">
          {error}
        </p>
      )}
      {!error && helperText && (
        <p id={`${id}-helper`} className="text-xs text-slate">
          {helperText}
        </p>
      )}
    </div>
  );
}
```

- [ ] **Step 9: Run Input tests to verify they pass**

```bash
cd frontend && npx vitest run src/tests/components/ui/Input.test.tsx
```

Expected: All 4 tests PASS

- [ ] **Step 10: Implement remaining UI components**

Create `frontend/src/components/ui/Card.tsx`:

```tsx
import { type HTMLAttributes } from "react";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  elevated?: boolean;
}

export function Card({ elevated, className = "", children, ...props }: CardProps) {
  return (
    <div
      className={`bg-surface rounded-DEFAULT p-lg
        ${elevated ? "shadow-md" : "border border-border"}
        ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
```

Create `frontend/src/components/ui/Chip.tsx`:

```tsx
interface ChipProps {
  variant?: "filter" | "filter-active" | "success" | "warning" | "error";
  children: React.ReactNode;
  onClick?: () => void;
}

const variantClasses: Record<string, string> = {
  filter: "bg-bg text-navy border border-border",
  "filter-active": "bg-navy text-surface",
  success: "bg-success-bg text-success-text",
  warning: "bg-warning-bg text-warning-text",
  error: "bg-error-bg text-error-text",
};

export function Chip({ variant = "filter", children, onClick }: ChipProps) {
  const Tag = onClick ? "button" : "span";
  return (
    <Tag
      className={`inline-flex items-center px-3 py-1 rounded-sm text-xs font-medium uppercase tracking-[0.5px]
        ${variantClasses[variant]}
        ${onClick ? "cursor-pointer" : ""}`}
      onClick={onClick}
    >
      {children}
    </Tag>
  );
}
```

Create `frontend/src/components/ui/Avatar.tsx`:

```tsx
interface AvatarProps {
  name: string;
  src?: string;
  size?: number;
}

export function Avatar({ name, src, size = 40 }: AvatarProps) {
  const initials = name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);

  return (
    <div
      className="rounded-full bg-navy text-surface flex items-center justify-center font-heading font-semibold shrink-0"
      style={{ width: size, height: size, fontSize: size * 0.4 }}
    >
      {src ? (
        <img
          src={src}
          alt={name}
          className="rounded-full w-full h-full object-cover"
        />
      ) : (
        initials
      )}
    </div>
  );
}
```

Create `frontend/src/components/ui/Spinner.tsx`:

```tsx
interface SpinnerProps {
  size?: number;
}

export function Spinner({ size = 24 }: SpinnerProps) {
  return (
    <div
      className="animate-spin rounded-full border-2 border-border border-t-teal"
      style={{ width: size, height: size }}
      role="status"
      aria-label="Loading"
    />
  );
}
```

Create `frontend/src/components/ui/Toast.tsx`:

```tsx
import { useEffect } from "react";

interface ToastProps {
  message: string;
  type?: "error" | "success" | "info";
  onClose: () => void;
  duration?: number;
}

const typeClasses: Record<string, string> = {
  error: "bg-error text-surface",
  success: "bg-success text-surface",
  info: "bg-info text-surface",
};

export function Toast({ message, type = "error", onClose, duration = 5000 }: ToastProps) {
  useEffect(() => {
    const timer = setTimeout(onClose, duration);
    return () => clearTimeout(timer);
  }, [onClose, duration]);

  return (
    <div
      className={`fixed bottom-6 right-6 px-lg py-md rounded-DEFAULT shadow-lg z-50
        ${typeClasses[type]}`}
      role="alert"
    >
      <div className="flex items-center gap-sm">
        <span className="text-sm">{message}</span>
        <button onClick={onClose} className="ml-2 hover:opacity-70 cursor-pointer">
          ✕
        </button>
      </div>
    </div>
  );
}
```

- [ ] **Step 11: Create barrel export**

Create `frontend/src/components/ui/index.ts`:

```ts
export { Button } from "./Button";
export { Input } from "./Input";
export { Card } from "./Card";
export { Chip } from "./Chip";
export { Avatar } from "./Avatar";
export { Spinner } from "./Spinner";
export { Toast } from "./Toast";
```

- [ ] **Step 12: Run all tests**

```bash
cd frontend && npx vitest run
```

Expected: All 9 tests PASS

- [ ] **Step 13: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/components/ui/ frontend/src/tests/ frontend/vite.config.ts
git commit -m "feat: add UI component library (Button, Input, Card, Chip, Avatar, Spinner, Toast)"
```

---

### Task 3: Auth Layer + Login Page

**Files:**
- Create: `frontend/src/lib/constants.ts`
- Create: `frontend/src/lib/auth.ts`
- Create: `frontend/src/lib/api.ts`
- Create: `frontend/src/hooks/useAuth.ts`
- Create: `frontend/src/pages/Login.tsx`
- Create: `frontend/src/tests/lib/auth.test.ts`
- Create: `frontend/src/tests/pages/Login.test.tsx`

**Interfaces:**
- Consumes: `Button`, `Input` from Task 2
- Produces:
  - `getToken(): string | null` — reads JWT from localStorage
  - `setToken(token: string): void` — saves JWT to localStorage
  - `clearToken(): void` — removes JWT from localStorage
  - `getCustomerId(): string | null` — decodes `sub` from JWT payload
  - `isTokenExpired(): boolean` — checks `exp` claim
  - `useAuth(): { token, customerId, login, logout, isAuthenticated }` — React hook
  - `api` — fetch wrapper that adds Authorization header, redirects to `/login` on 401
  - `Login` page component

- [ ] **Step 1: Write auth utility tests**

Create `frontend/src/lib/constants.ts`:

```ts
export const API_BASE = "/api/v1";
export const TOKEN_KEY = "auth_token";
```

Create `frontend/src/tests/lib/auth.test.ts`:

```ts
import { describe, it, expect, beforeEach } from "vitest";
import { getToken, setToken, clearToken, getCustomerId, isTokenExpired } from "../../lib/auth";

beforeEach(() => {
  localStorage.clear();
});

describe("auth", () => {
  it("returns null when no token stored", () => {
    expect(getToken()).toBeNull();
  });

  it("stores and retrieves a token", () => {
    setToken("abc123");
    expect(getToken()).toBe("abc123");
  });

  it("clears the token", () => {
    setToken("abc123");
    clearToken();
    expect(getToken()).toBeNull();
  });

  it("extracts customer ID from JWT payload", () => {
    // JWT with payload: {"sub":"cust_001","role":"customer","iat":1000000000,"exp":9999999999}
    const token = btoa('{"alg":"HS256"}').replace(/=/g, "") +
      "." + btoa('{"sub":"cust_001","role":"customer","iat":1000000000,"exp":9999999999}').replace(/=/g, "") +
      ".signature";
    setToken(token);
    expect(getCustomerId()).toBe("cust_001");
  });

  it("detects expired token", () => {
    const token = btoa('{"alg":"HS256"}').replace(/=/g, "") +
      "." + btoa('{"sub":"cust_001","exp":1000000000}').replace(/=/g, "") +
      ".signature";
    setToken(token);
    expect(isTokenExpired()).toBe(true);
  });

  it("detects valid token", () => {
    const token = btoa('{"alg":"HS256"}').replace(/=/g, "") +
      "." + btoa('{"sub":"cust_001","exp":9999999999}').replace(/=/g, "") +
      ".signature";
    setToken(token);
    expect(isTokenExpired()).toBe(false);
  });
});
```

- [ ] **Step 2: Run auth tests to verify they fail**

```bash
cd frontend && npx vitest run src/tests/lib/auth.test.ts
```

Expected: FAIL — module not found

- [ ] **Step 3: Implement auth utilities**

Create `frontend/src/lib/auth.ts`:

```ts
import { TOKEN_KEY } from "./constants";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

function decodePayload(): Record<string, unknown> | null {
  const token = getToken();
  if (!token) return null;
  try {
    const payload = token.split(".")[1];
    return JSON.parse(atob(payload));
  } catch {
    return null;
  }
}

export function getCustomerId(): string | null {
  const payload = decodePayload();
  return (payload?.sub as string) ?? null;
}

export function getRole(): string | null {
  const payload = decodePayload();
  return (payload?.role as string) ?? null;
}

export function isTokenExpired(): boolean {
  const payload = decodePayload();
  if (!payload?.exp) return true;
  return Date.now() / 1000 > (payload.exp as number);
}
```

- [ ] **Step 4: Run auth tests to verify they pass**

```bash
cd frontend && npx vitest run src/tests/lib/auth.test.ts
```

Expected: All 6 tests PASS

- [ ] **Step 5: Implement API client**

Create `frontend/src/lib/api.ts`:

```ts
import { API_BASE } from "./constants";
import { getToken, clearToken } from "./auth";

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) {
    clearToken();
    window.location.href = "/login";
    throw new ApiError(401, "Session expired");
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new ApiError(res.status, body.detail || res.statusText);
  }

  return res.json();
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined }),
  delete: <T>(path: string) => request<T>(path, { method: "DELETE" }),
};

export { ApiError };
```

- [ ] **Step 6: Implement useAuth hook**

Create `frontend/src/hooks/useAuth.ts`:

```ts
import { useCallback, useSyncExternalStore } from "react";
import { getToken, setToken, clearToken, getCustomerId, isTokenExpired } from "../lib/auth";
import { api } from "../lib/api";
import { TOKEN_KEY } from "../lib/constants";

function subscribe(callback: () => void) {
  const handler = (e: StorageEvent) => {
    if (e.key === TOKEN_KEY) callback();
  };
  window.addEventListener("storage", handler);
  return () => window.removeEventListener("storage", handler);
}

let tokenSnapshot = getToken();

function getSnapshot() {
  const current = getToken();
  if (current !== tokenSnapshot) {
    tokenSnapshot = current;
  }
  return tokenSnapshot;
}

export function useAuth() {
  const token = useSyncExternalStore(subscribe, getSnapshot);
  const customerId = getCustomerId();
  const isAuthenticated = !!token && !isTokenExpired();

  const login = useCallback(async (customerId: string) => {
    const data = await api.post<{ token: string }>(`/dev/token?customer_id=${encodeURIComponent(customerId)}&role=admin`);
    setToken(data.token);
    tokenSnapshot = data.token;
  }, []);

  const logout = useCallback(() => {
    clearToken();
    tokenSnapshot = null;
    window.location.href = "/login";
  }, []);

  return { token, customerId, isAuthenticated, login, logout };
}
```

- [ ] **Step 7: Implement Login page**

Create `frontend/src/pages/Login.tsx`:

```tsx
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Button, Input } from "../components/ui";
import { useAuth } from "../hooks/useAuth";

export default function Login() {
  const [customerId, setCustomerId] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!customerId.trim()) {
      setError("Customer ID is required");
      return;
    }
    setError("");
    setLoading(true);
    try {
      await login(customerId.trim());
      navigate("/", { replace: true });
    } catch {
      setError("Failed to sign in. Check your Customer ID.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex items-center justify-center min-h-screen bg-bg">
      <div className="w-full max-w-sm">
        <div className="bg-surface rounded-lg p-xl shadow-md">
          <h1 className="font-heading text-2xl font-bold text-navy mb-2">Support Chat</h1>
          <p className="text-sm text-slate mb-xl">Sign in with your Customer ID</p>
          <form onSubmit={handleSubmit} className="flex flex-col gap-md">
            <Input
              label="Customer ID"
              placeholder="e.g. cust_001"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              error={error}
              disabled={loading}
            />
            <Button type="submit" disabled={loading}>
              {loading ? "Signing in..." : "Sign In"}
            </Button>
          </form>
        </div>
      </div>
    </div>
  );
}
```

- [ ] **Step 8: Write Login page test**

Create `frontend/src/tests/pages/Login.test.tsx`:

```tsx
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
```

- [ ] **Step 9: Run all tests**

```bash
cd frontend && npx vitest run
```

Expected: All tests PASS (15 total)

- [ ] **Step 10: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/lib/ frontend/src/hooks/useAuth.ts frontend/src/pages/Login.tsx frontend/src/tests/
git commit -m "feat: add auth layer, API client, and Login page"
```

---

### Task 4: App Shell — Router, Layout, Sidebar

**Files:**
- Modify: `frontend/src/App.tsx`
- Create: `frontend/src/components/layout/Sidebar.tsx`
- Create: `frontend/src/components/layout/Layout.tsx`
- Create: `frontend/src/pages/Chat.tsx` (placeholder)
- Create: `frontend/src/pages/History.tsx` (placeholder)
- Create: `frontend/src/pages/Profile.tsx` (placeholder)

**Interfaces:**
- Consumes: `useAuth` hook from Task 3, `Avatar`, `Button` from Task 2
- Produces: Full app shell with sidebar navigation, auth-guarded routes, and placeholder pages at `/`, `/history`, `/profile`

- [ ] **Step 1: Create Layout + Sidebar**

Create `frontend/src/components/layout/Sidebar.tsx`:

```tsx
import { NavLink } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";
import { Avatar } from "../ui";

const navItems = [
  { to: "/", label: "Chat", icon: "💬" },
  { to: "/history", label: "History", icon: "📋" },
  { to: "/profile", label: "Profile", icon: "👤" },
];

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { customerId, logout } = useAuth();

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 bg-navy/30 z-40 md:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`fixed md:static z-50 top-0 left-0 h-full w-64 bg-surface border-r border-border
          flex flex-col transition-transform duration-200
          ${open ? "translate-x-0" : "-translate-x-full md:translate-x-0"}`}
      >
        <div className="p-lg border-b border-border">
          <h2 className="font-heading text-lg font-bold text-navy">Support Chat</h2>
        </div>

        <nav className="flex-1 p-sm">
          {navItems.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-sm px-md py-sm rounded-DEFAULT text-sm transition-colors
                ${isActive ? "bg-bg text-navy font-medium" : "text-slate hover:bg-bg"}`
              }
            >
              <span>{icon}</span>
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="p-lg border-t border-border">
          <div className="flex items-center gap-sm mb-md">
            <Avatar name={customerId ?? "User"} size={32} />
            <span className="text-sm text-navy truncate">{customerId}</span>
          </div>
          <button
            onClick={logout}
            className="text-sm text-slate hover:text-navy transition-colors cursor-pointer"
          >
            Sign out
          </button>
        </div>
      </aside>
    </>
  );
}
```

Create `frontend/src/components/layout/Layout.tsx`:

```tsx
import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "./Sidebar";

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex h-screen bg-bg">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="flex-1 flex flex-col min-w-0">
        <header className="md:hidden flex items-center p-md border-b border-border bg-surface">
          <button
            onClick={() => setSidebarOpen(true)}
            className="text-navy text-xl cursor-pointer"
            aria-label="Open menu"
          >
            ☰
          </button>
          <span className="ml-md font-heading font-semibold text-navy">Support Chat</span>
        </header>
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Create placeholder pages**

Create `frontend/src/pages/Chat.tsx`:

```tsx
export default function Chat() {
  return (
    <div className="flex items-center justify-center h-full">
      <p className="text-slate">Chat page — coming next</p>
    </div>
  );
}
```

Create `frontend/src/pages/History.tsx`:

```tsx
export default function History() {
  return (
    <div className="p-xl">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Conversation History</h1>
      <p className="text-slate">No conversations yet. Start one!</p>
    </div>
  );
}
```

Create `frontend/src/pages/Profile.tsx`:

```tsx
export default function Profile() {
  return (
    <div className="p-xl">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Memory Profile</h1>
      <p className="text-slate">No memory profile available.</p>
    </div>
  );
}
```

- [ ] **Step 3: Wire up App router with auth guard**

Replace `frontend/src/App.tsx`:

```tsx
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./hooks/useAuth";
import { Layout } from "./components/layout/Layout";
import Login from "./pages/Login";
import Chat from "./pages/Chat";
import History from "./pages/History";
import Profile from "./pages/Profile";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth();
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route path="/" element={<Chat />} />
          <Route path="/history" element={<History />} />
          <Route path="/history/:id" element={<History />} />
          <Route path="/profile" element={<Profile />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
```

- [ ] **Step 4: Verify the app runs**

```bash
cd frontend && npm run dev
```

Expected: Login page renders. After entering a customer ID (with the backend running), the app shows the sidebar + Chat placeholder.

- [ ] **Step 5: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/App.tsx frontend/src/components/layout/ frontend/src/pages/
git commit -m "feat: add app shell with router, sidebar layout, and auth guard"
```

---

### Task 5: Chat Components (MessageBubble, ChatInput, TypingIndicator, FeedbackCard)

**Files:**
- Create: `frontend/src/components/chat/MessageBubble.tsx`
- Create: `frontend/src/components/chat/ChatInput.tsx`
- Create: `frontend/src/components/chat/TypingIndicator.tsx`
- Create: `frontend/src/components/chat/FeedbackCard.tsx`
- Create: `frontend/src/components/chat/ConnectionBanner.tsx`
- Create: `frontend/src/components/chat/index.ts`
- Create: `frontend/src/tests/components/chat/ChatInput.test.tsx`

**Interfaces:**
- Consumes: `Button`, `Card`, `Avatar` from Task 2
- Produces:
  - `MessageBubble({ content, role, agent?, timestamp? })` — renders a single chat message
  - `ChatInput({ onSend, disabled? })` — multi-line input with Enter-to-send
  - `TypingIndicator({ agent? })` — animated dots
  - `FeedbackCard({ onSubmit })` — 1-5 star rating + comment
  - `ConnectionBanner({ status })` — connection state banner

- [ ] **Step 1: Write ChatInput test**

Create `frontend/src/tests/components/chat/ChatInput.test.tsx`:

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";
import { ChatInput } from "../../../components/chat";

describe("ChatInput", () => {
  it("renders textarea and send button", () => {
    render(<ChatInput onSend={vi.fn()} />);
    expect(screen.getByPlaceholderText("Type a message...")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Send" })).toBeInTheDocument();
  });

  it("calls onSend with message and clears input on Enter", async () => {
    const onSend = vi.fn();
    render(<ChatInput onSend={onSend} />);
    const textarea = screen.getByPlaceholderText("Type a message...");
    await userEvent.type(textarea, "Hello{Enter}");
    expect(onSend).toHaveBeenCalledWith("Hello");
  });

  it("does not send empty messages", async () => {
    const onSend = vi.fn();
    render(<ChatInput onSend={onSend} />);
    await userEvent.click(screen.getByRole("button", { name: "Send" }));
    expect(onSend).not.toHaveBeenCalled();
  });

  it("allows newline with Shift+Enter", async () => {
    const onSend = vi.fn();
    render(<ChatInput onSend={onSend} />);
    const textarea = screen.getByPlaceholderText("Type a message...");
    await userEvent.type(textarea, "line1{Shift>}{Enter}{/Shift}line2");
    expect(onSend).not.toHaveBeenCalled();
    expect(textarea).toHaveValue("line1\nline2");
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd frontend && npx vitest run src/tests/components/chat/ChatInput.test.tsx
```

Expected: FAIL

- [ ] **Step 3: Implement chat components**

Create `frontend/src/components/chat/MessageBubble.tsx`:

```tsx
import { Avatar } from "../ui";

interface MessageBubbleProps {
  content: string;
  role: "user" | "assistant";
  agent?: string;
  timestamp?: string;
  error?: boolean;
  onRetry?: () => void;
}

export function MessageBubble({ content, role, agent, timestamp, error, onRetry }: MessageBubbleProps) {
  const isUser = role === "user";

  return (
    <div className={`flex gap-sm ${isUser ? "flex-row-reverse" : "flex-row"} mb-md`}>
      {!isUser && <Avatar name={agent ?? "Agent"} size={32} />}
      <div className={`max-w-[70%] flex flex-col ${isUser ? "items-end" : "items-start"}`}>
        {!isUser && agent && (
          <span className="text-xs text-slate mb-1 capitalize">{agent} agent</span>
        )}
        <div
          className={`px-md py-sm rounded-md text-sm whitespace-pre-wrap break-words
            ${isUser ? "bg-teal text-surface" : "bg-surface border border-border text-navy"}
            ${error ? "border-error" : ""}`}
        >
          {content}
        </div>
        <div className="flex items-center gap-xs mt-1">
          {timestamp && <span className="text-xs text-slate">{timestamp}</span>}
          {error && onRetry && (
            <button
              onClick={onRetry}
              className="text-xs text-error hover:text-error-text cursor-pointer"
            >
              Retry
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
```

Create `frontend/src/components/chat/ChatInput.tsx`:

```tsx
import { useState, useRef, type KeyboardEvent } from "react";
import { Button } from "../ui";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  function send() {
    const trimmed = value.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setValue("");
    textareaRef.current?.focus();
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="flex gap-sm items-end p-md border-t border-border bg-surface">
      <textarea
        ref={textareaRef}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a message..."
        disabled={disabled}
        rows={1}
        className="flex-1 resize-none rounded-DEFAULT border border-border px-md py-sm text-sm
          focus:outline-none focus:border-navy focus:shadow-[0_0_0_3px_var(--color-focus-ring)]
          disabled:bg-disabled-bg"
      />
      <Button onClick={send} disabled={disabled || !value.trim()} size="md">
        Send
      </Button>
    </div>
  );
}
```

Create `frontend/src/components/chat/TypingIndicator.tsx`:

```tsx
export function TypingIndicator({ agent }: { agent?: string }) {
  return (
    <div className="flex items-center gap-sm mb-md ml-10">
      <div className="flex gap-1 px-md py-sm bg-surface border border-border rounded-md">
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:0ms]" />
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:150ms]" />
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:300ms]" />
      </div>
      {agent && <span className="text-xs text-slate capitalize">{agent} is typing</span>}
    </div>
  );
}
```

Create `frontend/src/components/chat/FeedbackCard.tsx`:

```tsx
import { useState } from "react";
import { Button, Card } from "../ui";

interface FeedbackCardProps {
  onSubmit: (score: number, comment: string) => void;
}

export function FeedbackCard({ onSubmit }: FeedbackCardProps) {
  const [score, setScore] = useState(0);
  const [comment, setComment] = useState("");
  const [submitted, setSubmitted] = useState(false);

  function handleSubmit() {
    if (score === 0) return;
    onSubmit(score, comment);
    setSubmitted(true);
  }

  if (submitted) {
    return (
      <Card className="text-center">
        <p className="text-sm text-navy font-medium">Thanks for your feedback!</p>
      </Card>
    );
  }

  return (
    <Card className="animate-[slideUp_200ms_ease-out]">
      <p className="text-sm font-medium text-navy mb-sm">How was your experience?</p>
      <div className="flex gap-xs mb-md">
        {[1, 2, 3, 4, 5].map((n) => (
          <button
            key={n}
            onClick={() => setScore(n)}
            className={`text-2xl cursor-pointer transition-transform hover:scale-110
              ${n <= score ? "grayscale-0" : "grayscale opacity-40"}`}
          >
            ⭐
          </button>
        ))}
      </div>
      <textarea
        value={comment}
        onChange={(e) => setComment(e.target.value)}
        placeholder="Any additional comments? (optional)"
        rows={2}
        className="w-full resize-none rounded-DEFAULT border border-border px-md py-sm text-sm mb-md
          focus:outline-none focus:border-navy"
      />
      <Button onClick={handleSubmit} disabled={score === 0} size="sm">
        Submit Feedback
      </Button>
    </Card>
  );
}
```

Create `frontend/src/components/chat/ConnectionBanner.tsx`:

```tsx
export type ConnectionStatus = "connected" | "reconnecting" | "disconnected";

const statusConfig: Record<ConnectionStatus, { dot: string; text: string; bg: string }> = {
  connected: { dot: "bg-success", text: "", bg: "" },
  reconnecting: { dot: "bg-warning", text: "Reconnecting...", bg: "bg-warning-bg" },
  disconnected: { dot: "bg-error", text: "Connection lost. Using limited connectivity.", bg: "bg-error-bg" },
};

export function ConnectionBanner({ status }: { status: ConnectionStatus }) {
  const config = statusConfig[status];
  if (status === "connected") return null;

  return (
    <div className={`flex items-center gap-sm px-md py-sm text-sm ${config.bg}`}>
      <span className={`w-2 h-2 rounded-full ${config.dot}`} />
      <span>{config.text}</span>
    </div>
  );
}
```

Create `frontend/src/components/chat/index.ts`:

```ts
export { MessageBubble } from "./MessageBubble";
export { ChatInput } from "./ChatInput";
export { TypingIndicator } from "./TypingIndicator";
export { FeedbackCard } from "./FeedbackCard";
export { ConnectionBanner } from "./ConnectionBanner";
export type { ConnectionStatus } from "./ConnectionBanner";
```

- [ ] **Step 4: Run all tests**

```bash
cd frontend && npx vitest run
```

Expected: All tests PASS (including 4 new ChatInput tests)

- [ ] **Step 5: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/components/chat/ frontend/src/tests/components/chat/
git commit -m "feat: add chat components (MessageBubble, ChatInput, TypingIndicator, FeedbackCard, ConnectionBanner)"
```

---

### Task 6: WebSocket Hook with REST Fallback

**Files:**
- Create: `frontend/src/hooks/useWebSocket.ts`
- Create: `frontend/src/tests/hooks/useWebSocket.test.ts`

**Interfaces:**
- Consumes: `getToken` from `lib/auth`, `api` from `lib/api`
- Produces:
  - `useWebSocket(convId: string | null)` returning:
    - `status: ConnectionStatus` — "connected" | "reconnecting" | "disconnected"
    - `messages: ChatMessage[]` — accumulated messages
    - `sendMessage(content: string): void` — sends via WS or REST fallback
    - `isTyping: boolean` — whether agent is typing
    - `typingAgent: string | null` — which agent is typing
  - `ChatMessage` type: `{ id: string, content: string, role: "user" | "assistant", agent?: string, timestamp: string, error?: boolean }`

- [ ] **Step 1: Write WebSocket hook test**

Create `frontend/src/tests/hooks/useWebSocket.test.ts`:

```ts
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useWebSocket } from "../../hooks/useWebSocket";

// Mock auth
vi.mock("../../lib/auth", () => ({
  getToken: () => "mock-token",
}));

// Mock WebSocket
class MockWebSocket {
  static instances: MockWebSocket[] = [];
  onopen: (() => void) | null = null;
  onmessage: ((e: { data: string }) => void) | null = null;
  onclose: (() => void) | null = null;
  onerror: (() => void) | null = null;
  readyState = 0;
  sent: string[] = [];

  constructor(public url: string) {
    MockWebSocket.instances.push(this);
    setTimeout(() => {
      this.readyState = 1;
      this.onopen?.();
    }, 0);
  }

  send(data: string) {
    this.sent.push(data);
  }

  close() {
    this.readyState = 3;
    this.onclose?.();
  }
}

beforeEach(() => {
  MockWebSocket.instances = [];
  vi.stubGlobal("WebSocket", MockWebSocket);
});

describe("useWebSocket", () => {
  it("does not connect when convId is null", () => {
    renderHook(() => useWebSocket(null));
    expect(MockWebSocket.instances).toHaveLength(0);
  });

  it("connects to correct URL with token", async () => {
    renderHook(() => useWebSocket("conv123"));
    await vi.waitFor(() => expect(MockWebSocket.instances).toHaveLength(1));
    expect(MockWebSocket.instances[0].url).toContain("conv123");
    expect(MockWebSocket.instances[0].url).toContain("token=mock-token");
  });

  it("sends message as JSON", async () => {
    const { result } = renderHook(() => useWebSocket("conv123"));
    await vi.waitFor(() => expect(MockWebSocket.instances).toHaveLength(1));

    const ws = MockWebSocket.instances[0];
    ws.readyState = 1;
    ws.onopen?.();

    act(() => {
      result.current.sendMessage("Hello");
    });

    expect(ws.sent).toHaveLength(1);
    expect(JSON.parse(ws.sent[0])).toEqual({ type: "message", content: "Hello" });
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd frontend && npx vitest run src/tests/hooks/useWebSocket.test.ts
```

Expected: FAIL

- [ ] **Step 3: Implement useWebSocket hook**

Create `frontend/src/hooks/useWebSocket.ts`:

```ts
import { useCallback, useEffect, useRef, useState } from "react";
import { getToken } from "../lib/auth";
import { api } from "../lib/api";
import type { ConnectionStatus } from "../components/chat";

export interface ChatMessage {
  id: string;
  content: string;
  role: "user" | "assistant";
  agent?: string;
  timestamp: string;
  error?: boolean;
}

export function useWebSocket(convId: string | null) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [status, setStatus] = useState<ConnectionStatus>("disconnected");
  const [isTyping, setIsTyping] = useState(false);
  const [typingAgent, setTypingAgent] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout>>();
  const reconnectDelay = useRef(1000);
  const chunkBuffer = useRef("");

  const connect = useCallback(() => {
    if (!convId) return;

    const token = getToken();
    if (!token) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const host = window.location.host;
    const ws = new WebSocket(`${protocol}//${host}/ws/v1/conversations/${convId}?token=${token}`);

    ws.onopen = () => {
      setStatus("connected");
      reconnectDelay.current = 1000;
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      switch (data.type) {
        case "typing":
          setIsTyping(true);
          setTypingAgent(data.agent ?? null);
          break;

        case "chunk":
          chunkBuffer.current += (chunkBuffer.current ? " " : "") + data.content;
          break;

        case "done": {
          setIsTyping(false);
          setTypingAgent(null);
          const fullContent = chunkBuffer.current;
          chunkBuffer.current = "";
          setMessages((prev) => [
            ...prev,
            {
              id: data.message_id,
              content: fullContent,
              role: "assistant",
              agent: data.metadata?.agent,
              timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
            },
          ]);
          break;
        }

        case "error":
          setIsTyping(false);
          setTypingAgent(null);
          break;
      }
    };

    ws.onclose = () => {
      setStatus("reconnecting");
      reconnectTimer.current = setTimeout(() => {
        reconnectDelay.current = Math.min(reconnectDelay.current * 2, 30000);
        connect();
      }, reconnectDelay.current);
    };

    ws.onerror = () => {
      ws.close();
    };

    wsRef.current = ws;
  }, [convId]);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!convId) return;

      const userMsg: ChatMessage = {
        id: crypto.randomUUID(),
        content,
        role: "user",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      };
      setMessages((prev) => [...prev, userMsg]);

      // Try WebSocket first
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "message", content }));
        return;
      }

      // REST fallback
      setStatus("disconnected");
      setIsTyping(true);
      try {
        const res = await api.post<{
          message_id: string;
          content: string;
          agent: string;
        }>(`/conversations/${convId}/messages`, { content });

        setMessages((prev) => [
          ...prev,
          {
            id: res.message_id,
            content: res.content,
            role: "assistant",
            agent: res.agent,
            timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          },
        ]);
      } catch {
        setMessages((prev) =>
          prev.map((m) => (m.id === userMsg.id ? { ...m, error: true } : m)),
        );
      } finally {
        setIsTyping(false);
      }
    },
    [convId],
  );

  return { messages, status, isTyping, typingAgent, sendMessage, setMessages };
}
```

- [ ] **Step 4: Run tests**

```bash
cd frontend && npx vitest run
```

Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/hooks/useWebSocket.ts frontend/src/tests/hooks/
git commit -m "feat: add useWebSocket hook with REST fallback and reconnection"
```

---

### Task 7: Chat Page — Full Implementation

**Files:**
- Modify: `frontend/src/pages/Chat.tsx`
- Create: `frontend/src/hooks/useConversations.ts`

**Interfaces:**
- Consumes: `useWebSocket` + `ChatMessage` from Task 6, all chat components from Task 5, `useAuth` from Task 3, `api` from Task 3, `Spinner`, `Toast` from Task 2
- Produces: Fully functional Chat page that creates conversations and sends/receives messages

- [ ] **Step 1: Implement useConversations hook**

Create `frontend/src/hooks/useConversations.ts`:

```ts
import { useCallback, useState } from "react";
import { api } from "../lib/api";

interface Conversation {
  conversation_id: string;
  customer_id: string;
  channel: string;
}

export function useConversations() {
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startConversation = useCallback(async (customerId: string) => {
    setLoading(true);
    setError(null);
    try {
      const conv = await api.post<Conversation>("/conversations/", {
        customer_id: customerId,
        channel: "websocket",
      });
      setActiveConvId(conv.conversation_id);
      return conv.conversation_id;
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start conversation");
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const submitFeedback = useCallback(
    async (score: number, comment: string) => {
      if (!activeConvId) return;
      await api.post(`/conversations/${activeConvId}/feedback`, { score, comment });
    },
    [activeConvId],
  );

  return { activeConvId, setActiveConvId, loading, error, startConversation, submitFeedback };
}
```

- [ ] **Step 2: Implement full Chat page**

Replace `frontend/src/pages/Chat.tsx`:

```tsx
import { useEffect, useRef, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { useConversations } from "../hooks/useConversations";
import { useWebSocket } from "../hooks/useWebSocket";
import {
  MessageBubble,
  ChatInput,
  TypingIndicator,
  FeedbackCard,
  ConnectionBanner,
} from "../components/chat";
import { Spinner, Toast } from "../components/ui";

export default function Chat() {
  const { customerId } = useAuth();
  const { activeConvId, loading, error, startConversation, submitFeedback } = useConversations();
  const { messages, status, isTyping, typingAgent, sendMessage } = useWebSocket(activeConvId);
  const [showFeedback, setShowFeedback] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-start conversation
  useEffect(() => {
    if (customerId && !activeConvId && !loading) {
      startConversation(customerId);
    }
  }, [customerId, activeConvId, loading, startConversation]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  // Show error as toast
  useEffect(() => {
    if (error) setToast(error);
  }, [error]);

  function handleRetry(messageId: string) {
    const msg = messages.find((m) => m.id === messageId);
    if (msg) sendMessage(msg.content);
  }

  async function handleFeedback(score: number, comment: string) {
    try {
      await submitFeedback(score, comment);
    } catch {
      setToast("Failed to submit feedback");
    }
  }

  if (loading || !activeConvId) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-md">
        <Spinner size={32} />
        <p className="text-sm text-slate">Starting conversation...</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Top bar */}
      <div className="flex items-center justify-between px-lg py-md border-b border-border bg-surface">
        <div className="flex items-center gap-sm">
          <span
            className={`w-2 h-2 rounded-full ${
              status === "connected"
                ? "bg-success"
                : status === "reconnecting"
                  ? "bg-warning"
                  : "bg-error"
            }`}
          />
          <h2 className="font-heading text-base font-semibold text-navy">Support Chat</h2>
        </div>
        <button
          onClick={() => setShowFeedback(true)}
          className="text-sm text-slate hover:text-navy transition-colors cursor-pointer"
        >
          End conversation
        </button>
      </div>

      <ConnectionBanner status={status} />

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-lg">
        {messages.length === 0 && !isTyping && (
          <div className="flex items-center justify-center h-full">
            <p className="text-slate text-sm">Send a message to get started.</p>
          </div>
        )}

        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            content={msg.content}
            role={msg.role}
            agent={msg.agent}
            timestamp={msg.timestamp}
            error={msg.error}
            onRetry={msg.error ? () => handleRetry(msg.id) : undefined}
          />
        ))}

        {isTyping && <TypingIndicator agent={typingAgent ?? undefined} />}

        {showFeedback && <FeedbackCard onSubmit={handleFeedback} />}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={sendMessage} disabled={showFeedback} />

      {toast && <Toast message={toast} onClose={() => setToast(null)} />}
    </div>
  );
}
```

- [ ] **Step 3: Verify the app builds**

```bash
cd frontend && npm run build
```

Expected: Build succeeds with no TypeScript errors

- [ ] **Step 4: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/pages/Chat.tsx frontend/src/hooks/useConversations.ts
git commit -m "feat: implement Chat page with WebSocket messaging, typing indicators, and CSAT feedback"
```

---

### Task 8: History Page — Conversation List + Transcript View

**Files:**
- Modify: `frontend/src/pages/History.tsx`
- Modify: `frontend/src/App.tsx` (add route for `/history/:id`)

**Interfaces:**
- Consumes: `api` from Task 3, `Card`, `Chip`, `Spinner` from Task 2, `MessageBubble` from Task 5
- Produces: History page with conversation list and read-only transcript view

- [ ] **Step 1: Implement History page**

Replace `frontend/src/pages/History.tsx`:

```tsx
import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../lib/api";
import { useAuth } from "../hooks/useAuth";
import { Card, Chip, Spinner } from "../components/ui";
import { MessageBubble } from "../components/chat";

interface ConversationSummary {
  conversation_id: string;
  customer_id: string;
  messages: Array<{ role: string; content: string }>;
}

export default function History() {
  const { id } = useParams();

  if (id) return <TranscriptView convId={id} />;
  return <ConversationList />;
}

function ConversationList() {
  const { customerId } = useAuth();
  const navigate = useNavigate();
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!customerId) return;

    async function load() {
      setLoading(true);
      try {
        // The backend doesn't have a list-all endpoint, so we show a helpful empty state.
        // In a real app, you'd have GET /conversations?customer_id={id}
        setConversations([]);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [customerId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  return (
    <div className="p-xl max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Conversation History</h1>

      {error && <p className="text-sm text-error mb-md">{error}</p>}

      {conversations.length === 0 ? (
        <Card>
          <p className="text-slate text-sm text-center">
            No conversations yet. Start one from the Chat page!
          </p>
        </Card>
      ) : (
        <div className="flex flex-col gap-md">
          {conversations.map((conv) => (
            <Card
              key={conv.conversation_id}
              className="cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => navigate(`/history/${conv.conversation_id}`)}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-navy font-medium truncate">
                    {conv.messages[0]?.content ?? "Empty conversation"}
                  </p>
                  <p className="text-xs text-slate mt-1">
                    {conv.messages.length} messages
                  </p>
                </div>
                <Chip variant={conv.messages.length > 0 ? "success" : "filter"}>
                  {conv.messages.length > 0 ? "Active" : "Empty"}
                </Chip>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

function TranscriptView({ convId }: { convId: string }) {
  const navigate = useNavigate();
  const [conversation, setConversation] = useState<ConversationSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const data = await api.get<ConversationSummary>(`/conversations/${convId}`);
        setConversation(data);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load conversation");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [convId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  if (error || !conversation) {
    return (
      <div className="p-xl">
        <p className="text-error text-sm">{error ?? "Conversation not found"}</p>
        <button onClick={() => navigate("/history")} className="text-sm text-teal mt-md cursor-pointer">
          Back to history
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-sm px-lg py-md border-b border-border bg-surface">
        <button
          onClick={() => navigate("/history")}
          className="text-sm text-teal hover:text-teal-hover cursor-pointer"
        >
          ← Back
        </button>
        <h2 className="font-heading text-base font-semibold text-navy">
          Conversation {convId.slice(0, 8)}...
        </h2>
      </div>
      <div className="flex-1 overflow-y-auto p-lg">
        {conversation.messages.map((msg, i) => (
          <MessageBubble
            key={i}
            content={msg.content}
            role={msg.role as "user" | "assistant"}
          />
        ))}
        {conversation.messages.length === 0 && (
          <p className="text-slate text-sm text-center">No messages in this conversation.</p>
        )}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Verify the app builds**

```bash
cd frontend && npm run build
```

Expected: Build succeeds

- [ ] **Step 3: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/pages/History.tsx
git commit -m "feat: implement History page with conversation list and transcript view"
```

---

### Task 9: Profile Page — Customer Memory View

**Files:**
- Modify: `frontend/src/pages/Profile.tsx`

**Interfaces:**
- Consumes: `api` from Task 3, `useAuth` from Task 3, `Card`, `Chip`, `Spinner` from Task 2
- Produces: Profile page displaying customer memory data in card layout

- [ ] **Step 1: Implement Profile page**

Replace `frontend/src/pages/Profile.tsx`:

```tsx
import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { api } from "../lib/api";
import { Card, Chip, Spinner } from "../components/ui";

interface MemoryProfile {
  customer_id: string;
  memory: {
    customer?: { trust_score?: number; lifecycle_stage?: string; churn_risk?: number };
    preferences?: { tone?: string; verbosity?: string; language?: string };
    sentiment?: { current?: string; trend?: string; micro_frustrations?: number };
    recent_issues_count?: number;
    self_corrections_count?: number;
  };
}

export default function Profile() {
  const { customerId } = useAuth();
  const [profile, setProfile] = useState<MemoryProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!customerId) return;

    async function load() {
      setLoading(true);
      try {
        const data = await api.get<MemoryProfile>(`/customers/${customerId}/memory`);
        setProfile(data);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load profile");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [customerId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-xl">
        <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Memory Profile</h1>
        <Card>
          <p className="text-slate text-sm text-center">
            {error.includes("403") ? "Memory profile requires admin access." : error}
          </p>
        </Card>
      </div>
    );
  }

  const mem = profile?.memory;

  return (
    <div className="p-xl max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Memory Profile</h1>
      <p className="text-sm text-slate mb-xl">Customer: {customerId}</p>

      {!mem ? (
        <Card>
          <p className="text-slate text-sm text-center">No memory profile available.</p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-md">
          {/* Trust & Lifecycle */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Customer Overview</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Trust Score</span>
                <span className="font-mono text-sm font-medium text-navy">
                  {mem.customer?.trust_score?.toFixed(1) ?? "N/A"}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Lifecycle Stage</span>
                <Chip variant="filter-active">{mem.customer?.lifecycle_stage ?? "Unknown"}</Chip>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Churn Risk</span>
                <Chip
                  variant={
                    (mem.customer?.churn_risk ?? 0) > 0.7
                      ? "error"
                      : (mem.customer?.churn_risk ?? 0) > 0.4
                        ? "warning"
                        : "success"
                  }
                >
                  {mem.customer?.churn_risk != null
                    ? `${(mem.customer.churn_risk * 100).toFixed(0)}%`
                    : "N/A"}
                </Chip>
              </div>
            </div>
          </Card>

          {/* Preferences */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Preferences</h3>
            <div className="flex flex-wrap gap-sm">
              {mem.preferences?.tone && (
                <Chip>Tone: {mem.preferences.tone}</Chip>
              )}
              {mem.preferences?.verbosity && (
                <Chip>Verbosity: {mem.preferences.verbosity}</Chip>
              )}
              {mem.preferences?.language && (
                <Chip>Language: {mem.preferences.language}</Chip>
              )}
            </div>
          </Card>

          {/* Sentiment */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Sentiment</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Current</span>
                <Chip
                  variant={
                    mem.sentiment?.current === "positive"
                      ? "success"
                      : mem.sentiment?.current === "negative"
                        ? "error"
                        : "filter"
                  }
                >
                  {mem.sentiment?.current ?? "Neutral"}
                </Chip>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Trend</span>
                <span className="text-sm text-navy">{mem.sentiment?.trend ?? "Stable"}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Micro-frustrations</span>
                <span className="font-mono text-sm text-navy">
                  {mem.sentiment?.micro_frustrations ?? 0}
                </span>
              </div>
            </div>
          </Card>

          {/* Interaction Stats */}
          <Card>
            <h3 className="font-heading text-base font-semibold text-navy mb-md">Interaction History</h3>
            <div className="flex flex-col gap-sm">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Recent Issues</span>
                <span className="font-mono text-sm text-navy">
                  {mem.recent_issues_count ?? 0}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate">Self-corrections</span>
                <span className="font-mono text-sm text-navy">
                  {mem.self_corrections_count ?? 0}
                </span>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 2: Verify the app builds**

```bash
cd frontend && npm run build
```

Expected: Build succeeds

- [ ] **Step 3: Commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/src/pages/Profile.tsx
git commit -m "feat: implement Profile page with customer memory display"
```

---

### Task 10: Final Integration — Build Verification + Cleanup

**Files:**
- Modify: `frontend/src/styles/index.css` (add slideUp animation)
- Possible tweaks to any file from earlier tasks

**Interfaces:**
- Consumes: everything from Tasks 1-9
- Produces: A fully building, tested, runnable frontend app

- [ ] **Step 1: Add slideUp keyframe animation**

Add to the end of `frontend/src/styles/index.css` (before the closing of the file):

```css
@keyframes slideUp {
  from {
    transform: translateY(16px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}
```

- [ ] **Step 2: Run all tests**

```bash
cd frontend && npx vitest run
```

Expected: All tests PASS

- [ ] **Step 3: Run production build**

```bash
cd frontend && npm run build
```

Expected: Build succeeds, output in `frontend/dist/`

- [ ] **Step 4: Run type check**

```bash
cd frontend && npx tsc --noEmit
```

Expected: No TypeScript errors

- [ ] **Step 5: Verify dev server with backend proxy**

```bash
cd frontend && npm run dev
```

Test manually:
1. Navigate to `http://localhost:5173` — should redirect to `/login`
2. Enter `cust_001` and click Sign In — should navigate to Chat page
3. Sidebar should show Chat, History, Profile links
4. Send a message (if backend is running) — should see agent response
5. Navigate to History — should show empty state
6. Navigate to Profile — should show memory profile cards (or 403 message)

- [ ] **Step 6: Final commit**

```bash
cd D:/Garage/rushdb-sample
git add frontend/
git commit -m "feat: finalize frontend build with animations and integration verification"
```
