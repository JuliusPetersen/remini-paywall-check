# Codebook for Remini App Store reviews

Each review gets exactly one `main` code (what the reviewer is mainly unhappy about) and any number of `flags`.
Read title and text together. Reviews are in many languages; code the meaning, not keywords.

## main (pick one)
- `forced_pay`: the app can no longer be used, or a core action is blocked, unless the user pays or subscribes. Includes: free version removed, "watch an ad" option removed, subscription screen that cannot be closed or skipped, "you have to pay to even open/edit". Also "they made it paid for everyone".
- `ads`: the free version works but ads are the problem: too many, too long, ads that freeze, ads that do not give the promised result, offensive ads (gambling and so on).
- `billing`: money was taken in a way the user did not expect: charged after a trial, annual plan charged by mistake, cannot cancel, refund refused, double charge, paid but features locked.
- `price`: the price itself is too high, without saying the app is blocked or that a charge was unexpected.
- `quality`: results look bad, fake, cartoonish, change the face, low resolution, wrong output.
- `bugs`: crashes, does not load, stuck rendering, login or upload errors, slow. Use `forced_pay` instead if the "stuck" screen is the subscription screen.
- `other`: anything else, including empty or meaningless text and praise.

## flags (zero or more)
- `ai_alt`: names a general AI tool or another app as an alternative or as better (ChatGPT, Gemini, Nano Banana, Meta AI, Grok, Google Photos, CapCut, Picsart, "other apps do it free").
- `long_time_user`: says they used the app for a long time or "used to love it".
- `account_required`: complains about having to register or log in.

## Output
One JSON object per line: `{"id": "...", "main": "...", "flags": ["..."]}`. No other text.
