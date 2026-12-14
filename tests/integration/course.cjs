const { chromium } = require("../../frontend/node_modules/playwright");
const { readFile } = require("node:fs/promises");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const { resolve } = require("node:path");
const base =
  process.env.COURSE_URL ||
  pathToFileURL(resolve(__dirname, "../../frontend/.cache/course/assets"))
    .href + "/";
async function download(page, selector) {
  const pending = page.waitForEvent("download");
  await page.locator(selector).click();
  return readFile(await (await pending).path(), "utf8");
}
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH,
  });
  try {
    for (const width of [1366, 375]) {
      const page = await browser.newPage({
        viewport: { width, height: width === 375 ? 812 : 768 },
      });
      page.setDefaultTimeout(6000);
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      await page.goto(base + "user-test.html");
      assert.equal(await page.locator("article").count(), 33);
      assert.equal(await page.locator("progress").getAttribute("value"), "0");
      await page.locator("#P1").selectOption("通过");
      await page.locator("#P1_0").fill("S01 | 示例\n第二行");
      await page.locator("#A10").selectOption("未覆盖");
      await page.getByRole("button", { name: "智能体专项" }).click();
      assert.equal(await page.locator("article:visible").count(), 11);
      await page.locator("#next").click();
      assert.equal(await page.evaluate(() => document.activeElement.id), "P2");
      const draft = await download(page, "#save");
      await page.reload();
      await page.locator("#file").setInputFiles({
        name: "draft.json",
        mimeType: "application/json",
        buffer: Buffer.from(draft),
      });
      await page.getByText("草稿已导入。").waitFor();
      assert.equal(await page.locator("#P1").inputValue(), "通过");
      const text = await download(page, "#export");
      assert.match(text, /合计 \| 31 \| 1 \| 0 \| 0 \| 1/);
      assert.equal(
        text.split("\n").filter((s) => /^\| [PIHVA]\d+ \|/.test(s)).length,
        33,
      );
      assert.ok(text.includes("S01 \\| 示例<br>第二行"));
      assert.match(text, /> 草稿/);
      const file = page.locator("#file");
      await file.setInputFiles({
        name: "incomplete.json",
        mimeType: "application/json",
        buffer: Buffer.from('{"version":1,"data":{}}'),
      });
      await page.getByText(/无法导入/).waitFor();
      assert.equal(await page.locator("#P1").inputValue(), "通过");
      const full = JSON.parse(draft);
      for (const key of Object.keys(full.data)) {
        full.data[key] = /^[PIVHA]\d+$/.test(key)
          ? "未覆盖"
          : key === "m3"
            ? "2026-12-14"
            : "虚构内容";
      }
      await file.setInputFiles({
        name: "completed.json",
        mimeType: "application/json",
        buffer: Buffer.from(JSON.stringify(full)),
      });
      await page.getByText("草稿已导入。").waitFor();
      const complete = await download(page, "#finish");
      assert.match(complete, /合计 \| 0 \| 0 \| 0 \| 0 \| 33/);
      assert.doesNotMatch(complete, /> 草稿/);
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await page.goto(base + "defense.html");
      for (let n = 1; n <= 8; n++) {
        assert.equal(await page.locator("#number").textContent(), n + " / 8");
        assert.equal(await page.locator("section:visible").count(), 1);
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        if (width > 1000)
          assert.ok(
            await page.evaluate(
              () => document.documentElement.scrollHeight <= innerHeight + 1,
            ),
            "overflow on slide " + n,
          );
        await page.keyboard.press("ArrowRight");
      }
      await page.keyboard.press("Home");
      assert.equal(await page.locator("#number").textContent(), "1 / 8");
      if (process.env.DEFENSE_PDF && width > 1000)
        await page.pdf({
          path: process.env.DEFENSE_PDF,
          preferCSSPageSize: true,
          printBackground: true,
        });
      assert.deepEqual(errors, []);
      console.log(
        width,
        "passed: 33 questions, draft, counts, Markdown, 8 slides",
      );
      await page.close();
    }
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
