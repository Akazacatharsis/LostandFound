import { computed, reactive } from "vue";

import http, { ensureCsrfCookie } from "../api/http";

const state = reactive({
  user: null,
  initialized: false,
});

const isAuthenticated = computed(() => Boolean(state.user));

async function initializeAuth() {
  if (state.initialized) return;

  await ensureCsrfCookie();
  try {
    const { data } = await http.get("/auth/me/");
    state.user = data.user;
  } catch {
    state.user = null;
  } finally {
    state.initialized = true;
  }
}

async function login(payload) {
  await ensureCsrfCookie();
  const { data } = await http.post("/auth/login/", payload);
  await ensureCsrfCookie();
  state.user = data.user;
  return data;
}

async function register(formData) {
  await ensureCsrfCookie();
  const { data } = await http.post("/auth/register/", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  await ensureCsrfCookie();
  state.user = data.user;
  return data;
}

async function logout() {
  await ensureCsrfCookie();
  await http.post("/auth/logout/");
  state.user = null;
}

export function useAuthStore() {
  return {
    state,
    isAuthenticated,
    initializeAuth,
    login,
    register,
    logout,
  };
}
