// Text normalization `norm-v1`. The rules are written out in
// src/verify_law_doc/norm.py and profiles/usc-text-v1.md; this file applies
// the same rules in the same order.

export const NAME = "norm-v1";

const QUOTES = new Map([
  ..."\u2018\u2019\u201a\u201b\u2032\u2035".split("").map((c) => [c, "'"]),
  ..."\u201c\u201d\u201e\u201f\u2033\u2036".split("").map((c) => [c, '"']),
]);
const QUOTE_CHARS = /[\u2018\u2019\u201a\u201b\u2032\u2035\u201c\u201d\u201e\u201f\u2033\u2036]/g;
const FORMAT = /\p{Cf}/gu;
const DASH = /[\p{Pd}\u2212]/gu;
const WS_RUN =
  /[\t\n\u000b\u000c\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+/g;
const DASH_RUN = /[ -]*-[ -]*/g;

/** `text` under the rules of `norm-v1`. */
export function normalize(text) {
  let t = text.replace(QUOTE_CHARS, (c) => QUOTES.get(c));
  t = t.normalize("NFKC");
  t = t.replace(FORMAT, "");
  t = t.replace(DASH, "-");
  t = t.replace(WS_RUN, " ");
  t = t.replace(DASH_RUN, "-");
  return t.replace(/^ +| +$/g, "");
}
