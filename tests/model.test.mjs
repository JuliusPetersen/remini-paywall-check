import { test } from "node:test";
import assert from "node:assert/strict";
import { compare, sampleSizeTwoProportions, DEFAULTS } from "../public/js/model.js";

test("defaults reproduce the RevenueCat gap", () => {
  const r = compare({});
  assert.equal(r.free, 0.38);
  assert.equal(r.hard, 3.09);
  assert.ok(Math.abs(r.breakEvenAd - (3.09 - 0.38) / (1 - 0.021)) < 1e-12);
  assert.ok(Math.abs(r.breakEvenInstallLoss - (1 - 0.38 / 3.09)) < 1e-12);
});

test("at the break-even ad revenue both paths earn the same", () => {
  const be = compare({ installLoss: 0.2 }).breakEvenAd;
  const r = compare({ installLoss: 0.2, adRevPerFreeInstall: be });
  assert.ok(Math.abs(r.diff) < 1e-9);
});

test("at the break-even install loss both paths earn the same", () => {
  const be = compare({ adRevPerFreeInstall: 0.5 }).breakEvenInstallLoss;
  const r = compare({ adRevPerFreeInstall: 0.5, installLoss: be });
  assert.ok(Math.abs(r.diff) < 1e-9);
});

test("bad input is rejected with a readable message", () => {
  assert.throws(() => compare({ installLoss: 1.2 }), /installLoss/);
  assert.throws(() => compare({ adRevPerFreeInstall: -1 }), /adRevPerFreeInstall/);
  assert.throws(() => compare({ subRevPerInstallHard: NaN }), /subRevPerInstallHard/);
});

test("sample size matches the textbook value", () => {
  // 10% vs 12%, alpha 0.05, power 0.8 -> about 3,839 per arm
  const n = sampleSizeTwoProportions(0.10, 0.12);
  assert.ok(n >= 3830 && n <= 3850, String(n));
  assert.throws(() => sampleSizeTwoProportions(0.1, 0.1));
});

test("defaults are frozen", () => {
  assert.throws(() => { DEFAULTS.convFree = 0.5; });
});
