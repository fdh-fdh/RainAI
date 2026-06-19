import { chromium } from "playwright";
import { mkdir } from "node:fs/promises";

const baseUrl = "http://127.0.0.1:5173";
const outputDir = new URL("../demo/", import.meta.url);

await mkdir(outputDir, { recursive: true });
console.log("demo: launching browser");

const browser = await chromium.launch({ headless: true, timeout: 15000 });
console.log("demo: browser ready");

try {
  const desktop = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  desktop.setDefaultTimeout(10000);
  await desktop.goto(baseUrl, { waitUntil: "domcontentloaded", timeout: 15000 });
  console.log("demo: desktop loaded");
  await desktop.screenshot({ path: new URL("desktop-hero.png", outputDir).pathname });

  await desktop.getByRole("button", { name: "Engine" }).click();
  await desktop.getByRole("tab", { name: "Drought" }).click();
  await desktop.waitForTimeout(700);
  await desktop.screenshot({ path: new URL("desktop-engine.png", outputDir).pathname });

  await desktop.getByRole("button", { name: "System" }).click();
  const systemSection = desktop.locator('[data-chapter="3"]');
  const graphViewport = systemSection.locator(".react-flow__viewport");
  const zoomBefore = await graphViewport.getAttribute("style");
  await systemSection.locator(".react-flow__pane").hover();
  await desktop.mouse.wheel(0, -420);
  await desktop.waitForTimeout(250);
  const zoomAfter = await graphViewport.getAttribute("style");
  await systemSection.screenshot({ path: new URL("desktop-system.png", outputDir).pathname });

  await desktop.getByRole("button", { name: "RainPoints" }).click();
  await desktop.locator('[data-chapter="4"]').evaluate((section) => section.scrollIntoView({ behavior: "auto", block: "start" }));
  const range = desktop.getByRole("slider", { name: "Water contribution in liters" });
  await range.fill("1800");
  await desktop.getByRole("button", { name: "Verify contribution" }).click();
  await desktop.waitForTimeout(1200);
  await desktop.screenshot({ path: new URL("desktop-rainpoints.png", outputDir).pathname });
  console.log("demo: desktop states captured");

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  mobile.setDefaultTimeout(10000);
  await mobile.goto(baseUrl, { waitUntil: "domcontentloaded", timeout: 15000 });
  await mobile.screenshot({ path: new URL("mobile-hero.png", outputDir).pathname });
  await mobile.getByRole("button", { name: "Menu" }).click();
  await mobile.waitForTimeout(450);
  await mobile.screenshot({ path: new URL("mobile-menu.png", outputDir).pathname });
  await mobile.getByRole("button", { name: "Engine" }).click();
  await mobile.waitForTimeout(500);
  await mobile.screenshot({ path: new URL("mobile-engine.png", outputDir).pathname });
  const mobileSystem = mobile.locator('[data-chapter="3"]');
  await mobileSystem.screenshot({ path: new URL("mobile-system.png", outputDir).pathname });
  console.log("demo: mobile states captured");

  const checks = {
    title: await desktop.title(),
    droughtSelected: await desktop.getByRole("tab", { name: "Drought" }).getAttribute("aria-selected"),
    verified: await desktop.getByRole("button", { name: "Contribution verified" }).isVisible(),
    pointsAwarded: await desktop.getByText("900", { exact: true }).isVisible(),
    systemZoomChanged: zoomBefore !== zoomAfter,
    mobileMenuClosedAfterNavigation: await mobile.getByRole("button", { name: "Menu" }).isVisible(),
  };

  console.log(JSON.stringify(checks, null, 2));
} finally {
  await browser.close();
}
