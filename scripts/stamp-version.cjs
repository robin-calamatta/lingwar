// Runs automatically before every `firebase deploy` (see firebase.json "predeploy").
// Gives each deploy a new version so installed apps know to update.
const fs = require("fs"), path = require("path");
const pub = path.join(__dirname, "..", "public");
const d = new Date(), p = n => String(n).padStart(2, "0");
const v = `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
const edit = (file, re, to) => {
  const f = path.join(pub, file), s = fs.readFileSync(f, "utf8");
  if (!re.test(s)) throw new Error(`Couldn't find the version marker in ${file}`);
  fs.writeFileSync(f, s.replace(re, to));
};
edit("index.html", /window\.APP_VERSION="[^"]*"/, `window.APP_VERSION="${v}"`);
edit("sw.js", /const VERSION = "[^"]*";/, `const VERSION = "${v}";`);
fs.writeFileSync(path.join(pub, "version.json"), JSON.stringify({ v }) + "\n");
console.log("Lingwar version", v);
