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

const args = new Set(process.argv.slice(2));
const skipPip = args.has("--skip-pip");
const skipNpm = args.has("--skip-npm");
const skipMigrate = args.has("--skip-migrate");

const python = resolvePythonCommand();
const npmCommand = resolveNpmCommand();

console.log("[setup] Root:", rootDir);
console.log("[setup] Backend:", backendDir);
console.log("[setup] Frontend:", frontendDir);

if (!skipPip) {
  console.log("[setup] Installing backend dependencies...");
  runOrFail(
    python.cmd,
    [...python.baseArgs, "-m", "pip", "install", "-r", "requirements.txt"],
    { cwd: backendDir }
  );
}

if (!skipMigrate) {
  console.log("[setup] Applying Django migrations...");
  runOrFail(
    python.cmd,
    [...python.baseArgs, "manage.py", "migrate"],
    { cwd: backendDir }
  );
}

if (!skipNpm) {
  console.log("[setup] Installing frontend dependencies...");
  if (process.platform === "win32") {
    runOrFail("cmd.exe", ["/d", "/c", npmCommand, "install"], {
      cwd: frontendDir,
      env: withNodeInPath(),
    });
  } else {
    runOrFail(npmCommand, ["install"], {
      cwd: frontendDir,
      env: withNodeInPath(),
    });
  }
}

console.log("[setup] Done.");
