export declare const NORM: "norm-v1";
export declare const PREFIX: "sha256:";

export interface XmlRules {
  skip: Set<string>;
  /** "element class" pairs, such as "ref footnoteRef". */
  skipClasses: Set<string>;
  blocks: Set<string>;
  contextual: Set<string>;
  spaced: Set<string>;
}

export interface Profile {
  name: string;
  norm: string;
  spec: string;
  xml: XmlRules | null;
}

export declare const PROFILES: Record<string, Profile>;

/** A DOM node with the members the extractor reads. */
export type XmlNode = {
  nodeType: number;
  localName?: string | null;
  nodeName: string;
  firstChild: XmlNode | null;
  nextSibling: XmlNode | null;
  previousSibling: XmlNode | null;
  documentElement?: XmlNode;
  data?: string;
  getAttribute?(name: string): string | null;
};

export interface XmlOptions {
  /** A DOMParser class, for Node, where there is no global one. */
  DOMParser?: new () => { parseFromString(text: string, type: string): unknown };
}

export declare function normalize(text: string): string;
export declare function extractXml(node: XmlNode, rules: XmlRules): string;
export declare function parseXml(text: string, DOMParserClass?: XmlOptions["DOMParser"]): XmlNode;
export declare function digest(canonical: string): Promise<string>;
export declare function canonicalText(text: string): string;
export declare function fingerprintText(text: string): Promise<string>;
export declare function canonicalXml(
  source: string | XmlNode,
  profile?: string,
  options?: XmlOptions,
): string;
export declare function fingerprintXml(
  source: string | XmlNode,
  profile?: string,
  options?: XmlOptions,
): Promise<string>;
