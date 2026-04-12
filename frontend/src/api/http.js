import axios from "axios";

const http = axios.create({
  baseURL: "/api",
  withCredentials: true,
});

const SAFE_METHODS = new Set(["get", "head", "options", "trace"]);

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) {
    return parts.pop().split(";").shift();
  }
  return "";
}

export async function ensureCsrfCookie() {
  await http.get("/csrf/");
}

http.interceptors.request.use((config) => {
  if (!SAFE_METHODS.has((config.method || "").toLowerCase())) {
    const csrfToken = getCookie("csrftoken");
    if (csrfToken) {
      config.headers["X-CSRFToken"] = csrfToken;
    }
  }
  return config;
});

export default http;
