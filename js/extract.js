// Text extraction from XML, configured by a profile. Works on any DOM that
// gives elements `localName`, `childNodes` and `getAttribute`: the browser's
// DOMParser, or @xmldom/xmldom in Node. See src/verify_law_doc/extract.py.

const ELEMENT = 1;
const TEXT = 3;
const CDATA = 4;

function localName(node) {
  return node.localName ?? String(node.nodeName).split(":").pop();
}

function skipped(el, local, rules) {
  if (rules.skip.has(local)) return true;
  if (rules.skipClasses.size === 0) return false;
  const classes = (el.getAttribute("class") || "").split(/\s+/).filter(Boolean);
  return classes.some((c) => rules.skipClasses.has(`${local} ${c}`));
}

function textBeside(start, step) {
  let text = "";
  for (let n = start; n && n.nodeType !== ELEMENT; n = n[step]) {
    if (n.nodeType === TEXT || n.nodeType === CDATA) text += n.data;
  }
  return text;
}

function besideText(el) {
  return (
    textBeside(el.previousSibling, "previousSibling").trim() !== "" ||
    textBeside(el.nextSibling, "nextSibling").trim() !== ""
  );
}

function walk(el, rules, parts) {
  const local = localName(el);
  if (skipped(el, local, rules)) return;
  const edge =
    rules.spaced.has(local) ||
    (rules.blocks.has(local) && !(rules.contextual.has(local) && besideText(el)));
  if (edge) parts.push(" ");
  for (let n = el.firstChild; n; n = n.nextSibling) {
    if (n.nodeType === ELEMENT) walk(n, rules, parts);
    else if (n.nodeType === TEXT || n.nodeType === CDATA) parts.push(n.data);
  }
  if (edge) parts.push(" ");
}

/** The text of an element (or a document's root) under `rules`, before normalization. */
export function extractXml(node, rules) {
  const root = node.nodeType === 9 ? node.documentElement : node;
  const parts = [];
  walk(root, rules, parts);
  return parts.join("");
}

/** Parse XML text with the given DOMParser class, or the global one. */
export function parseXml(text, DOMParserClass = globalThis.DOMParser) {
  if (!DOMParserClass) {
    throw new Error("no DOMParser: pass one, such as @xmldom/xmldom's, in options.DOMParser");
  }
  const doc = new DOMParserClass().parseFromString(text, "application/xml");
  const error = doc.getElementsByTagName("parsererror")[0];
  if (error) throw new Error(`XML parse error: ${error.textContent}`);
  return doc.documentElement;
}
