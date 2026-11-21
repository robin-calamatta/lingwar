// Prints every course's words and sentences (read from public/index.html) as JSON.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "public", "index.html"), "utf8");
const parts = html.split("<script>"), js = parts[parts.length - 1].split("</script>")[0];
const pre = js.split("/* ================== STATE")[0];
const d = new Function("location", pre + ";return {LANGS}")({ origin: "", pathname: "/" });
const out = {};
for (const [k, L] of Object.entries(d.LANGS)) out[k] = { words: L.w.split("|"), sents: L.s };
process.stdout.write(JSON.stringify(out));
