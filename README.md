# Supernote PDF Calendar

Generate high-contrast, hyperlinked annual planners for Ratta Supernote devices.
Each daily page includes ten time-log rows and two side-by-side ruled notes blocks.

## Device profiles

| Profile | Page size | Native resolution |
|---|---:|---:|
| Manta (A5 X2) | 460.8 x 614.4 pt | 1920 x 2560 @ 300 PPI |
| Nomad (A6 X2 / A6 X) | 336.96 x 449.28 pt | 1404 x 1872 @ 300 PPI |
| A5 X / legacy A5 / A6 | 447.3 x 596.4 pt | 1404 x 1872 @ 226 PPI |

The implementation uses ReportLab's coordinate-based PDF API because it provides precise page geometry, fast page generation, and direct support for PDF bookmarks and internal `linkRect` destinations. Typography uses the bundled [Inter](https://github.com/rsms/inter) font family (SIL Open Font License 1.1), included in `fonts/`.

## Setup

Install [Python 3](https://www.python.org/downloads/) before running the commands below.
Verify the installation with `python3 --version`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Usage

```bash
python3 main.py --year 2027 --devices all --week-start monday --output-dir ./output
```

Supported devices: `all`, `manta`, `nomad`, `a5x`.

If `--week-start` is omitted, the application prompts for Monday or Sunday. The default year is the current year, and the default output directory is `./output`.

Generate only one device:

```bash
python3 main.py --year 2027 --devices manta --week-start monday
```

The PDF table of contents groups days under weeks and months. Weeks spanning
two months appear under both. In macOS Preview, choose **View > Table of Contents**
to see it.

## License

Licensed under the [MIT License](LICENSE).
