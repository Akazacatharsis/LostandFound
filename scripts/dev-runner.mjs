import { spawn } from "node:child_process";
import { resolve } from "node:path";
import process from "node:process";

import {
  resolveNpmCommand,
  resolvePythonCommand,
  runOrFail,
  withNodeInPath,
} from "./common.mjs";

const rootDir = resolve(process.cwd());
const backendDir = resolve(rootDir, "backend");
const frontendDir = resolve(rootDir, "frontend");
const dryRun = process.argv.includes("--dry-run");

const python = resolvePythonCommand();
const npmCommand = resolveNpmCommand();

console.log("[dev] Root:", rootDir);
console.log("[dev] Backend:", backendDir);
console.log("[dev] Frontend:", frontendDir);

console.log("[dev] Running migrations...");
runOrFail(
  python.cmd,
  [...python.baseArgs, "manage.py", "migrate"],
  { cwd: backendDir }
);

if (dryRun) {
  console.log("[dev] Dry run complete.");
  process.exit(0);
}

const backendProc = spawn(
  python.cmd,
  [...python.baseArgs, "manage.py", "runserver", "127.0.0.1:8000"],
  {
    cwd: backendDir,
    stdio: "inherit",
    shell: false,
  }
);

const frontendProc =
  process.platform === "win32"
    ? spawn("cmd.exe", ["/d", "/c", npmCommand, "run", "dev"], {
        cwd: frontendDir,
        stdio: "inherit",
        shell: false,
        env: withNodeInPath(),
      })
    : spawn(npmCommand, ["run", "dev"], {
        cwd: frontendDir,
        stdio: "inherit",
        shell: false,
        env: withNodeInPath(),
      });

let shuttingDown = false;

function shutdown(exitCode = 0) {
  if (shuttingDown) return;
  shuttingDown = true;
  if (!backendProc.killed) backendProc.kill("SIGTERM");
  if (!frontendProc.killed) frontendProc.kill("SIGTERM");
  setTimeout(() => process.exit(exitCode), 250);
}

backendProc.on("exit", (code) => {
  if (!shuttingDown) {
    console.error(`[dev] Backend exited with code ${code ?? 0}`);
    shutdown(code ?? 1);
  }
});

frontendProc.on("exit", (code) => {
  if (!shuttingDown) {
    console.error(`[dev] Frontend exited with code ${code ?? 0}`);
    shutdown(code ?? 1);
  }
});

process.on("SIGINT", () => shutdown(0));
process.on("SIGTERM", () => shutdown(0));
