# Profile usc-text-v1

`usc-text-v1` defines the canonical text of one section of the United States Code, as published by the Office of the Law Revision Council (OLRC) in USLM XML. The fingerprint of a section is `sha256:` followed by the 64 lowercase hexadecimal digits of the SHA-256 digest of its canonical text, encoded as UTF-8.

The same canonical text can be computed from the XML, from the section's page on a website, or from text copied out of a PDF or e-mail, as long as the copy holds the same words, numbers and punctuation.

This profile is fixed. A change to any rule below is published as a new profile with a new name.

## Input

The input is one `<section>` element as OLRC publishes it, in USLM 1.x (namespace `http://xml.house.gov/schemas/uslm/1.0`) or USLM 2.x (namespace `http://schemas.gpo.gov/xml/uslm`). Elements are matched by local name, so the namespace makes no difference, and XHTML table elements inside a section are read the same way.

Plain text, such as a copy from a web page, goes straight to the normalization steps.

## Step 1: extract the text

Walk the section in document order and join every text node, with these rules.

1. **Left out, with everything inside them:** `sourceCredit`, `notes`, `note`, `footnote`, `toc`, `meta`, `docNumber`, `docPublicationName`, and any `ref` element whose `class` attribute includes `footnoteRef`. The text that follows a left-out element, up to the next element, is kept.
2. **Blocks:** a space is added before and after each of these elements: `section`, `subsection`, `paragraph`, `subparagraph`, `clause`, `subclause`, `item`, `subitem`, `subsubitem`, `level`, `chapeau`, `content`, `continuation`, `proviso`, `p`, `list`, `listItem`, `listContent`, `layout`, `header`, `row`, `table`, `caption`, `tr`, `br`, `quotedContent`, and the structural levels `title`, `subtitle`, `chapter`, `subchapter`, `part`, `subpart`, `division`, `subdivision`, `article`, `subarticle`.
3. **Quotations inside a sentence:** a `quotedContent` element with non-whitespace text directly before or after it is read as part of the sentence, and gets no added spaces.
4. **Spaced elements:** a space is also added before and after `num`, `heading`, `column`, `td` and `th`, so a designator, its heading and the cells of a table stay apart.
5. **Everything else is inline** and adds nothing. A cross reference, an italic letter in a section number (`460<i>l</i>–3`) or a date stays joined to the text around it.

## Step 2: normalize (`norm-v1`)

Apply these rules in order to the extracted text, or to plain text.

1. Map the single quotation marks and primes U+2018 ‘, U+2019 ’, U+201A ‚, U+201B ‛, U+2032 ′ and U+2035 ‵ to the apostrophe `'`, and the double quotation marks and primes U+201C “, U+201D ”, U+201E „, U+201F ‟, U+2033 ″ and U+2036 ‶ to the quotation mark `"`.
2. Apply Unicode Normalization Form KC (NFKC). No-break spaces become spaces, ligatures such as ﬁ become separate letters, full-width forms become ordinary letters, and superscript digits become digits.
3. Delete every format character (Unicode general category Cf), such as the soft hyphen U+00AD, the zero-width space U+200B and the byte-order mark U+FEFF.
4. Map every dash (Unicode general category Pd, including the hyphen U+2010, the non-breaking hyphen U+2011 after NFKC, the en dash U+2013 and the em dash U+2014) and the minus sign U+2212 to the hyphen-minus `-`.
5. Replace each run of whitespace with one space. Whitespace is the Unicode White_Space set: U+0009 to U+000D, U+0020, U+0085, U+00A0, U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000.
6. Replace each run of hyphens and spaces that holds at least one hyphen with a single `-`. `otherwise—words`, `otherwise – words` and `otherwise -- words` all become `otherwise-words`.
7. Remove the spaces at both ends.

Letter case and every other punctuation mark are kept, including commas, periods, semicolons, parentheses and the section sign §.

Rule 1 runs before NFKC because NFKC turns a double prime into two single primes. The tables of Unicode properties are those of Unicode 15.1 or later; the characters these rules touch are the same in every version since Unicode 6.

## Step 3: hash

Encode the canonical text as UTF-8, compute its SHA-256 digest (FIPS 180-4), and write `sha256:` followed by the digest in lowercase hexadecimal.

## Example

1 U.S.C. 1 begins, in the XML, with an em dash and a line break:

```
In determining the meaning of any Act of Congress, unless the context indicates otherwise—
words importing the singular include and apply to several persons, parties, or things;
```

Its canonical text begins:

```
§ 1. Words denoting number, gender, and so forth In determining the meaning of any Act of Congress, unless the context indicates otherwise-words importing the singular include and apply to several persons, parties, or things;
```

The same lead-in copied from a web page with a no-break space and a spaced en dash, or typed with a double hyphen, has the same canonical text and the same fingerprint. The vectors file holds these cases and their fingerprints.

## Copies that fail to match

- A word split across a line break in a PDF (`enforce- ment`) keeps its hyphen and space and gives a different fingerprint. Copy the section from HTML or XML instead.
- A copy that includes footnote numbers, notes or the source credit gives a different fingerprint. Remove them, or copy from a page that leaves them out.
- A copy from a site that prints the section number differently (for example without `§`) gives a different fingerprint.

## Test vectors

`usc-text-v1.vectors.json` lists inputs, their canonical text and their fingerprints. Synthetic cases cover each rule on its own; the cases named `fixture …` are real sections from `usc-text-v1.fixtures/`, published by OLRC and in the public domain. An implementation of this profile passes every vector.
