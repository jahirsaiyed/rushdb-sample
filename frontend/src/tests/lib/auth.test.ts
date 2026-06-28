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
