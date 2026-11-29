// node check.js <repo> <photos dir> <out dir> <pdf-lib.min.js> ["js run in the page before building"]
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const [repo, photos, out, pdflib, setup = ""] = process.argv.slice(2);
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1500, height: 950 } });
  page.on("pageerror", (e) => console.log("PAGE ERROR", e.message));
  await page.route("**/*", (r) => {
    const u = r.request().url();
    if (u.includes("pdf-lib")) return r.fulfill({ path: pdflib, contentType: "text/javascript" });
    return /^(file|blob|data):/.test(u) ? r.continue() : r.abort();
  });
  await page.goto("file://" + path.resolve(repo, "index.html"));
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  const files = fs.readdirSync(photos).sort().map((f) => path.join(photos, f));
  await page.setInputFiles("#file", files);
  await page.waitForFunction((n) => document.querySelectorAll(".prow").length === n && !document.querySelector("#busy").textContent, files.length);
  await page.evaluate(`(() => { ${setup}; st.overlay = false; update(); })()`);
  console.log(await page.evaluate(() => [...document.querySelectorAll("#stats .chip, #warns li")].map((e) => e.textContent).join("\n")));
  const n = await page.evaluate(() => S.plan.sheets.length);
  for (let k = 0; k < n; k++) {
    const url = await page.evaluate((k) => { S.face = k; drawSheet(); return document.querySelector("#cv").toDataURL(); }, k);
    fs.writeFileSync(`${out}/prev-${k + 1}.png`, Buffer.from(url.split(",")[1], "base64"));
  }
  const b64 = await page.evaluate(async () => {
    const bytes = await buildPdf(S.plan, () => {}, () => false);
    let s = ""; for (let i = 0; i < bytes.length; i += 32768) s += String.fromCharCode(...bytes.subarray(i, i + 32768));
    return btoa(s);
  });
  fs.writeFileSync(`${out}/out.pdf`, Buffer.from(b64, "base64"));
  await page.screenshot({ path: `${out}/ui.png` });
  await browser.close();
})();
