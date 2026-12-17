import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { DOMParser } from "@xmldom/xmldom";
import { canonicalText, canonicalXml, digest, fingerprintText } from "../index.js";

const profiles = new URL("../../profiles/", import.meta.url);
const vectors = JSON.parse(readFileSync(new URL("usc-text-v1.vectors.json", profiles), "utf8"));

for (const v of vectors.vectors) {
  test(v.name, async () => {
    const input = v.file ? readFileSync(new URL(v.file, profiles), "utf8") : v.input;
    const canonical =
      v.kind === "text" ? canonicalText(input) : canonicalXml(input, vectors.profile, { DOMParser });
    assert.equal(canonical, v.canonical);
    assert.equal(await digest(canonical), v.fingerprint);
  });
}

test("fingerprintText equals the vector of a text case", async () => {
  const v = vectors.vectors.find((x) => x.kind === "text" && x.input);
  assert.equal(await fingerprintText(v.input), v.fingerprint);
});

test("an unknown profile is refused", () => {
  assert.throws(() => canonicalXml("<a/>", "nope", { DOMParser }), /unknown profile/);
});
