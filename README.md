# Monostain

![Monostain specimen](documentation/specimen.png)

Monostain is a free, programmatic monospace font from the [Stain](https://github.com/PlanetRenox/StainFont) family, inspired by JetBrains Mono.

Try it, see every glyph and download it at **[monostain.pages.dev](https://monostain.pages.dev/)**.

Every glyph is written in code as centerlines, which [skia-pathops](https://github.com/fonttools/skia-pathops) strokes at the weight's width and merges into one outline. Arches and bowls (n h m b d p q) are filled bands instead, so they thin where they meet the stem. Bold is the same drawing with a thicker stroke, and the italics lean 10°.

- Regular, Bold, Italic and Bold Italic, every glyph 600 units wide
- 413 characters: ASCII, Latin-1, Latin Extended-A and the rest of Google Fonts' Latin Core, curly quotes, dashes, currency, math, arrows, box drawing and blocks
- Combining accents (U+0300 and up) that sit on any letter, alone or stacked, and take the dot off `i` and `j`
- `0` has a dot, and `1 l I |` all look different

## Usage

To use Monostain in your project without downloading, import it via CDN:

    @font-face {
      font-family: "Monostain";
      src: url("https://cdn.jsdelivr.net/gh/PlanetRenox/MonostainFont@2.0/fonts/webfonts/Monostain-Regular.woff2") format("woff2");
      font-weight: 400;
    }
    @font-face {
      font-family: "Monostain";
      src: url("https://cdn.jsdelivr.net/gh/PlanetRenox/MonostainFont@2.0/fonts/webfonts/Monostain-Bold.woff2") format("woff2");
      font-weight: 700;
    }
    @font-face {
      font-family: "Monostain";
      src: url("https://cdn.jsdelivr.net/gh/PlanetRenox/MonostainFont@2.0/fonts/webfonts/Monostain-Italic.woff2") format("woff2");
      font-weight: 400;
      font-style: italic;
    }
    @font-face {
      font-family: "Monostain";
      src: url("https://cdn.jsdelivr.net/gh/PlanetRenox/MonostainFont@2.0/fonts/webfonts/Monostain-BoldItalic.woff2") format("woff2");
      font-weight: 700;
      font-style: italic;
    }

    code, pre {
      font-family: "Monostain", monospace;
    }

For editors and terminals, download `Monostain.zip` from the [latest release](https://github.com/PlanetRenox/MonostainFont/releases/latest) and install the `.otf` or `.ttf` files. The same files are in [`fonts/`](fonts).

## Build

Needs Python 3.12.

    python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    sh sources/build.sh            # writes fonts/ and out/Monostain.zip, the same bytes every time
    python3 sources/check.py       # flags glyphs whose outlines came out with seams or slivers

The build has two steps, and `sources/build.sh` runs both:

1. `sources/generate.py` draws the glyphs and writes one [UFO](https://unifiedfontobject.org/) per style, `sources/Monostain-*.ufo`. The UFOs are kept in the repository, but they are an output: to change a glyph, change the code and run the build.
2. [gftools builder](https://github.com/googlefonts/gftools) compiles the UFOs with fontmake as set in `sources/config.yaml`, hints the TrueType fonts with ttfautohint and writes `fonts/ttf`, `fonts/otf` and `fonts/webfonts`.

The glyphs live in `sources/glyphs/`: `core.py` is the drawing kit, then `lower.py`, `upper.py`, `figures.py`, `symbols.py` and `marks.py` (accents, the accented letters built from Unicode's decompositions, where combining accents attach, and ligatures).

## Changelog

**2.000**, 7 December 2026

- Licensed under the SIL Open Font License 1.1. Version 1.000 was released under CC0 and stays so.
- 31 new characters: Ș ș Ț ț, Ẁ ẁ Ẃ ẃ Ẅ ẅ Ỳ ỳ, ẞ, ₹, the dotted circle ◌, 14 combining accents with mark positioning, and the line and paragraph separators. This completes Google Fonts' Latin Core set.
- ď moved over, so its caron no longer runs into the stem. The two stems of the bold ¶ now join instead of leaving a hairline.
- The soft hyphen is gone: breaking words is the text engine's job, and it draws the plain hyphen.
- The sources are UFOs, built with gftools builder, and the TrueType fonts are hinted.
- Fonts moved from `dist/` to `fonts/ttf`, `fonts/otf` and `fonts/webfonts`.

**1.000**, 7 November 2026

- First release: 383 characters in Regular, Bold, Italic and Bold Italic.

## Credits

Designed and built by [Planet Renox](https://planetrenox.com/).

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is in this repo, [OFL.txt](OFL.txt), and is also available with a FAQ at https://openfontlicense.org.
