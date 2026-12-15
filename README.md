# Systemfehler im Paradies: open test image for vision AI

"Systemfehler im Paradies" ("System Error in Paradise") is a painting by Mike Enenkel
(artist name Mike Coleman), made in the project "Mensch Maschine | UNIT 7".

This repository provides the work as an open test image. Researchers can use it to
check how visual-analysis models (image classifiers, vision-language models and
other systems that analyse images) describe and interpret this kind of structure.
How such models perceive art designed with machine perception in mind is an open
research question. This repository does not claim that any model fails on the image.

## The work

- Title: Systemfehler im Paradies
- Artist: Mike Enenkel (artist name Mike Coleman)
- Technique: print on aluminium Dibond
- Size: 40 x 40 cm
- Status: physical unique piece
- Visual structure: a black and white structure of vertical lines
- The work was selected by Singulart's curators for their collection "Auswahl futuristischer Kunst" (selection of futuristic art).

## Files

| File | Description |
| --- | --- |
| `images/systemfehler-im-paradies-2048.jpg` | Test image, 2048 x 2048 px, JPEG, downscaled from the master with Lanczos resampling |
| `scripts/measure.py` | Measurement script (Python, numpy, Pillow, scipy), output as JSON |
| `results/master.json` | Measurements of the master file |
| `results/image-2048.json` | Measurements of the 2048 px test image |
| `REPORT_TEMPLATE.md` | Template for reporting model results |
| `LICENSE-IMAGE` | Licence for the image (CC BY-NC 4.0) |
| `LICENSE` | Licence for the code (MIT) |
| `CITATION.cff` | Citation metadata |

### Master file

The master file (8000 x 8000 px) is not distributed. It is the reference scan of
the unique physical work. Only its fingerprint is published here:

- Master dimensions: 8000 x 8000 px, JPEG
- Master SHA-256: `f74daf812401916f62dae03b1f0e8bbfc4e0e25626f1be72878c8acb4cc3b0cb`

The measurements in `results/master.json` were computed on this master file.

### Test image

- `images/systemfehler-im-paradies-2048.jpg`: 2048 x 2048 px, JPEG
- SHA-256: `cb1c0a5cf6b395678572916df9fe956781d03805a9909c8b80f9ef57a9c4eff6`

The 2048 px version is a Lanczos downscale of the master, saved as JPEG. It is the
file intended for testing models. Most vision models resize their input to a much
smaller resolution internally, so a 2048 px input is sufficient for model tests.

## Measurements

All values below were computed with `scripts/measure.py`. Grey values are 8-bit
(0 to 255). Periods are in pixels of the respective file.

| Measurement | Master 8000 x 8000 | Test image 2048 x 2048 |
| --- | --- | --- |
| R = G = B for every pixel | yes | yes |
| Dominant vertical period (FFT of column-mean profile) | 90.91 px | 23.27 px |
| Fine band, half of the dominant vertical period (column profile) | 45.45 px | 11.64 px |
| Dominant horizontal band period (FFT of row-mean profile) | 571.43 px | 146.29 px |
| Mean neighbour difference across the stripes (horizontal) | 2.49 | 9.56 |
| Mean neighbour difference along the stripes (vertical) | 1.00 | 3.60 |
| Mirror error left-right | 2.39 | 2.68 |
| Mirror error top-bottom | 33.66 | 33.65 |
| Histogram entropy (8-bit) | 7.21 bits | 7.23 bits |

Scaling test: a crop is taken from the left edge, shifted horizontally, and each
shifted crop is downscaled to 224 x 224 px with Lanczos resampling. The value is
the mean absolute grey difference between the downscaled shifted crop and the
downscaled unshifted crop.

| Shift | Master (crop 7968 x 8000) | Test image 2048 (crop 2040 x 2048) |
| --- | --- | --- |
| 0 px | 0.00 | 0.00 |
| 16 px (2048: 4 px) | 28.28 | 27.65 |
| 32 px (2048: 8 px) | 48.20 | 47.49 |

In short:

- The image is greyscale: all three colour channels are identical.
- The structure is dominated by vertical lines with a dominant period of 90.91 px
  in the master. Neighbouring pixels differ more across the stripes than along them.
- The image is close to symmetric left-right (mirror error 2.39) but not
  top-bottom (mirror error 33.66).
- The neighbour differences are larger in the 2048 px version because each pixel
  there covers more of the structure. Periods scale with the image width
  (factor 2048 / 8000).

### Limits

- These are measurements of pixel values in the digital files. They describe the
  structure of the image, not how it looks on the physical painting under
  different lighting, viewing angles or cameras.
- Periods from the FFT are given at the resolution of the frequency grid
  (for example, 8000 / 88 = 90.91 px). Other peaks are present in the spectra and
  are listed in the JSON files.
- The scaling test shows that the result of downscaling this image to 224 x 224 px
  depends on a small horizontal shift of the crop. It is a property of the
  downscaling step (input sensitivity of downscaling), not a model error, and it
  says nothing by itself about the output of any model.
- No statement is made here about how any particular model responds to the image.
  Such results have to be produced and reported by the researchers running them.

## Reproduce the measurements

```bash
python -m pip install -r requirements.txt
python scripts/measure.py images/systemfehler-im-paradies-2048.jpg
```

Save the output to a file:

```bash
python scripts/measure.py images/systemfehler-im-paradies-2048.jpg --out results/image-2048.json
```

If you have the master file, you can check its fingerprint and run the same
measurements on it:

```bash
sha256sum WERK_Systemfehler-im-Paradies_11534a5f.jpg
python scripts/measure.py WERK_Systemfehler-im-Paradies_11534a5f.jpg --out results/master.json
```

The script works on any input resolution. The scaling test parameters are scaled
relative to the 8000 px master: the crop width is trimmed by 32/8000 of the image
width, and the shifts are 16/8000 and 32/8000 of the image width, rounded to whole
pixels. Use `--scaling-size` to change the 224 px output size.

The script reports:

1. Greyscale check: whether R = G = B for every pixel.
2. Dominant vertical period: dominant peak of the FFT of the column-mean profile, plus the top peaks and the fine band at half the dominant period.
3. Horizontal band period: dominant peak of the FFT of the row-mean profile, plus the top peaks.
4. Mean absolute difference between neighbouring pixels, across the stripes (horizontal) and along the stripes (vertical).
5. Mirror error: mean absolute difference between the image and its left-right and top-bottom mirrors.
6. Histogram entropy of the 8-bit greyscale image, in bits.
7. Scaling test as described above.

Small differences can occur with other library versions because of JPEG decoding
and resampling details.

## Report results

Researchers are invited to test their models on the image and to report what the
models produce. Please use `REPORT_TEMPLATE.md` and include:

- model name
- model version (or API model identifier and date of access)
- date of the test
- exact prompt
- verbatim model output, unedited
- input resolution and any preprocessing or upload path used

Please report observations as they are, including outputs that describe the image
as expected. Comparisons are more useful when the same prompt and settings are
used for several images or models.

## Licence

- Image (`images/`): Creative Commons Attribution-NonCommercial 4.0 International
  (CC BY-NC 4.0). Research and non-commercial use are permitted with attribution:
  "Mike Enenkel (Mike Coleman), Mensch Maschine | UNIT 7". See `LICENSE-IMAGE`.
- Code (`scripts/`): MIT License, copyright Mike Enenkel. See `LICENSE`.

## Contact

X: [@MenschMaschineX](https://x.com/MenschMaschineX)
