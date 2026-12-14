import { expect, test } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("发送前识别专业判断和隐私风险，预览不会调用模型", async ({ page }) => {
  const origin = "http://127.0.0.1:5174";
  const register = await page.request.post("/api/v1/auth/register", {
    headers: { Origin: origin },
    data: {
      username: "p" + randomUUID().slice(0, 8),
      password: randomUUID(),
      display_name: "预览测试",
    },
  });
  expect(register.status()).toBe(201);
  const record = await page.request.post("/api/v1/records", {
    headers: {
      Origin: origin,
      "X-CSRF-Token": (await register.json()).csrf_token,
    },
    data: {
      request_id: randomUUID(),
      body: "模拟医疗建议，虚构号码 13800000000",
    },
  });
  expect(record.status()).toBe(201);
  let submitted = false;
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().endsWith("/ai/tasks"))
      submitted = true;
  });
  await page.goto(
    "/records/ai/new?kind=record_draft&record=" + (await record.json()).id,
  );
  await expect(page.locator(".picker-results > button").first()).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await page.getByRole("button", { name: "预览发送内容" }).click();
  await expect(page.getByText(/专业判断提醒/)).toBeVisible();
  await expect(page.getByText(/隐私风险/)).toBeVisible();
  await expect(page.getByRole("button", { name: "开始整理" })).toBeDisabled();
  expect(submitted).toBe(false);
});
