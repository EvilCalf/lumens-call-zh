// Syntax-check ES module bundles: node check_js.mjs <dir>  (prints the files that do not parse)
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";

const dir = process.argv[2];
let bad = 0, n = 0;
for (const f of readdirSync(dir)) {
  if (!f.endsWith(".js")) continue;
  n++;
  try {
    new vm.SourceTextModule(readFileSync(join(dir, f), "utf8"), { identifier: f });
  } catch (e) {
    bad++;
    console.log(f, String(e).slice(0, 200));
  }
}
console.log(`checked ${n}, failed ${bad}`);
