import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import process from "node:process";

export function resolveNpmCommand() {
  if (process.platform !== "win32") {
    return "npm";
  }
  const siblingNpm = join(dirname(process.execPath), "npm.cmd");
  if (existsSync(siblingNpm)) {
    return siblingNpm;
  }
  return "npm.cmd";
}

export function resolvePythonCommand() {
  const candidates = [
    { cmd: "python", baseArgs: [] },
    { cmd: "py", baseArgs: ["-3"] },
  ];
  for (const candidate of candidates) {
    const probe = spawnSync(candidate.cmd, [...candidate.baseArgs, "--version"], {
      stdio: "ignore",
      shell: false,
    });
    if (probe.status === 0) {
      return candidate;
    }
  }
  throw new Error("Python is not available. Install Python 3.11+ and retry.");
}

export function runOrFail(command, args, options = {}) {
  const result = spawnSync(command, args, {
    stdio: "inherit",
    shell: false,
    ...options,
  });
  if (result.status !== 0) {
    throw new Error(`Command failed: ${command} ${args.join(" ")}`);
  }
}

export function withNodeInPath(extraEnv = {}) {
  const nodeDir = dirname(process.execPath);
  const env = { ...process.env, ...extraEnv };
  const pathKey = Object.keys(env).find((key) => key.toLowerCase() === "path") || "Path";
  const existing = env[pathKey] || "";
  if (!existing.toLowerCase().includes(nodeDir.toLowerCase())) {
    env[pathKey] = `${nodeDir};${existing}`;
  }
  return env;
}
