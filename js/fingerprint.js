import { normalize } from "./norm.js";
import { extractXml, parseXml } from "./extract.js";
import { PROFILES } from "./profiles.js";

export const PREFIX = "sha256:";

function profileRules(name) {
  const profile = PROFILES[name];
  if (!profile) {
    throw new Error(`unknown profile ${name}; known: ${Object.keys(PROFILES).join(", ")}`);
  }
  if (!profile.xml) throw new Error(`profile ${name} has no XML rules`);
  return profile.xml;
}

function toHex(buffer) {
  return Array.from(new Uint8Array(buffer), (b) => b.toString(16).padStart(2, "0")).join("");
}

/** The fingerprint of a string that is already canonical. */
export async function digest(canonical) {
  const bytes = new TextEncoder().encode(canonical);
  return PREFIX + toHex(await globalThis.crypto.subtle.digest("SHA-256", bytes));
}

/** The canonical text of XML (a string, an element or a document) under a profile. */
export function canonicalXml(source, profile = "usc-text-v1", options = {}) {
  const node = typeof source === "string" ? parseXml(source, options.DOMParser) : source;
  return normalize(extractXml(node, profileRules(profile)));
}

/** The fingerprint of XML under a profile. */
export async function fingerprintXml(source, profile = "usc-text-v1", options = {}) {
  return digest(canonicalXml(source, profile, options));
}

/** The canonical form of plain text, such as text copied from a page. */
export function canonicalText(text) {
  return normalize(text);
}

/** The fingerprint of plain text. */
export async function fingerprintText(text) {
  return digest(normalize(text));
}
