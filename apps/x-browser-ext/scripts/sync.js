// Copy shared/src and shared/icons into each configured browser target folder.
// Currently targets safari/; add "chrome-based" or "firefox" folders when ready.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(__dirname, "..");
const shared = path.join(root, "shared");
const allTargets = ["safari", "chrome-based", "firefox"];

function copyDir(from, to) {
  if (!fs.existsSync(from)) return;
  fs.mkdirSync(to, { recursive: true });
  for (const entry of fs.readdirSync(from, { withFileTypes: true })) {
    const src = path.join(from, entry.name);
    const dest = path.join(to, entry.name);
    if (entry.isDirectory()) copyDir(src, dest);
    else fs.copyFileSync(src, dest);
  }
}

const activeTargets = allTargets.filter((t) =>
  fs.existsSync(path.join(root, t, "manifest.json"))
);

if (activeTargets.length === 0) {
  console.error("No browser target directories with manifest.json found.");
  process.exit(1);
}

for (const target of activeTargets) {
  copyDir(path.join(shared, "src"), path.join(root, target, "src"));
  copyDir(path.join(shared, "icons"), path.join(root, target, "icons"));
}
