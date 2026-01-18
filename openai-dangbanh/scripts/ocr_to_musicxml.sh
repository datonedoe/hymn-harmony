#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: ocr_to_musicxml.sh INPUT_PDF OUTPUT_MUSICXML [--audiveris /path/to/audiveris] [--tessdata /path/to/tessdata]

Runs Audiveris in batch mode to OCR a PDF into MusicXML.
USAGE
}

audiveris_cmd="audiveris"
tessdata_prefix="${TESSDATA_PREFIX:-}"
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if [[ $# -lt 2 ]]; then
  usage
  exit 1
fi

input_pdf="$1"
output_xml="$2"
shift 2

while [[ $# -gt 0 ]]; do
  case "$1" in
    --audiveris)
      audiveris_cmd="$2"
      shift 2
      ;;
    --tessdata)
      tessdata_prefix="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ ! -f "$input_pdf" ]]; then
  echo "Input PDF not found: $input_pdf" >&2
  exit 1
fi

if ! command -v "$audiveris_cmd" >/dev/null 2>&1; then
  echo "Audiveris not found: $audiveris_cmd" >&2
  exit 1
fi

if [[ -z "$tessdata_prefix" ]]; then
  if [[ -d "/opt/homebrew/share/tessdata" ]]; then
    tessdata_prefix="/opt/homebrew/share/tessdata"
  elif [[ -d "/usr/local/share/tessdata" ]]; then
    tessdata_prefix="/usr/local/share/tessdata"
  fi
fi

tmp_dir="$(mktemp -d)"
cleanup() { rm -rf "$tmp_dir"; }
trap cleanup EXIT

if [[ -n "$tessdata_prefix" ]]; then
  TESSDATA_PREFIX="$tessdata_prefix" "$audiveris_cmd" -batch -export -output "$tmp_dir" "$input_pdf"
else
  "$audiveris_cmd" -batch -export -output "$tmp_dir" "$input_pdf"
fi

# Audiveris typically outputs .mxl or .xml with the PDF basename.
found_xml="$(find "$tmp_dir" -maxdepth 2 -type f \( -name '*.mxl' -o -name '*.xml' \) | head -n 1)"
if [[ -z "$found_xml" ]]; then
  echo "No MusicXML output found from Audiveris." >&2
  exit 1
fi

mkdir -p "$(dirname "$output_xml")"

# If Audiveris outputs .mxl but caller asked for .musicxml, extract the XML.
if [[ "$found_xml" == *.mxl && "$output_xml" == *.musicxml ]]; then
  main_xml="$(zipinfo -1 "$found_xml" | grep -v '^META-INF/' | grep -i '\.xml$' | head -n 1)"
  if [[ -z "$main_xml" ]]; then
    echo "No score XML found inside: $found_xml" >&2
    exit 1
  fi
  unzip -p "$found_xml" "$main_xml" > "$output_xml"
else
  cp "$found_xml" "$output_xml"
fi

echo "Wrote MusicXML: $output_xml"
