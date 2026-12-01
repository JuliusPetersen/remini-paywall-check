// Break-even model for switching an ad-supported free path to a hard paywall.
// All money per install over the same window (60 days by default). Pure functions, tested in tests/model.test.mjs.

export const DEFAULTS = Object.freeze({
  // RevenueCat, State of Subscription Apps 2026, medians across categories (not Remini's numbers):
  // Day-60 revenue per install from subscriptions: hard paywall $3.09, freemium $0.38.
  subRevPerInstallHard: 3.09,
  subRevPerInstallFree: 0.38,
  convFree: 0.021, // median Day-35 conversion, freemium
  convHard: 0.107, // median Day-35 conversion, hard paywall
  adRevPerFreeInstall: 0, // ad revenue per non-paying install over 60 days: the team's own number
  installLoss: 0, // share of installs lost because the store page or word of mouth gets worse
  extraRefundShare: 0, // extra share of hard-paywall subscription revenue refunded
});

function check(p) {
  for (const k of ["convFree", "installLoss", "extraRefundShare"]) {
    if (!(p[k] >= 0 && p[k] < 1)) throw new RangeError(`${k} must be between 0 and 1 (got ${p[k]})`);
  }
  for (const k of ["subRevPerInstallHard", "subRevPerInstallFree", "adRevPerFreeInstall"]) {
    if (!(Number.isFinite(p[k]) && p[k] >= 0)) throw new RangeError(`${k} must be a non-negative number (got ${p[k]})`);
  }
}

// Revenue per 1 install that would have come under the free path.
export function compare(input) {
  const p = { ...DEFAULTS, ...input };
  check(p);
  const free = p.subRevPerInstallFree + (1 - p.convFree) * p.adRevPerFreeInstall;
  const hard = (1 - p.installLoss) * p.subRevPerInstallHard * (1 - p.extraRefundShare);
  const hardNet = p.subRevPerInstallHard * (1 - p.extraRefundShare);
  return {
    free,
    hard,
    diff: hard - free,
    // ad revenue per non-paying install above which the free path earns more
    breakEvenAd: ((1 - p.installLoss) * hardNet - p.subRevPerInstallFree) / (1 - p.convFree),
    // share of installs the paywall may lose before the free path earns more
    breakEvenInstallLoss: hardNet > 0 ? Math.max(0, 1 - free / hardNet) : 0,
  };
}

// Users per arm to detect p1 vs p2 (two-sided, normal approximation).
export function sampleSizeTwoProportions(p1, p2, alpha = 0.05, power = 0.8) {
  if (!(p1 > 0 && p1 < 1 && p2 > 0 && p2 < 1) || p1 === p2) throw new RangeError("need two different shares between 0 and 1");
  const z = (q) => {
    // inverse standard normal (Acklam), enough precision for sizing
    const a = [-39.6968302866538, 220.946098424521, -275.928510446969, 138.357751867269, -30.6647980661472, 2.50662827745924];
    const b = [-54.4760987982241, 161.585836858041, -155.698979859887, 66.8013118877197, -13.2806815528857];
    const c = [-0.00778489400243029, -0.322396458041136, -2.40075827716184, -2.54973253934373, 4.37466414146497, 2.93816398269878];
    const d = [0.00778469570904146, 0.32246712907004, 2.445134137143, 3.75440866190742];
    const pl = 0.02425;
    if (q < pl) { const t = Math.sqrt(-2 * Math.log(q)); return (((((c[0]*t+c[1])*t+c[2])*t+c[3])*t+c[4])*t+c[5]) / ((((d[0]*t+d[1])*t+d[2])*t+d[3])*t+1); }
    if (q > 1 - pl) return -z(1 - q);
    const t = q - 0.5, r = t * t;
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*t / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1);
  };
  const za = z(1 - alpha / 2), zb = z(power);
  return Math.ceil(((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2))) / (p1 - p2) ** 2);
}
