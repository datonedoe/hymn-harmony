#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: render.sh INPUT_MUSICXML OUTPUT_DIR [--musescore /path/to/mscore]

Exports PDF, MIDI, and audio (WAV) using MuseScore CLI.
USAGE
}

musescore_cmd="mscore"
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

if [[ $# -lt 2 ]]; then
  usage
  exit 1
fi

input_xml="$1"
output_dir="$2"
shift 2

while [[ $# -gt 0 ]]; do
  case "$1" in
    --musescore)
      musescore_cmd="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ ! -f "$input_xml" ]]; then
  echo "Input MusicXML not found: $input_xml" >&2
  exit 1
fi

if ! command -v "$musescore_cmd" >/dev/null 2>&1; then
  echo "MuseScore CLI not found: $musescore_cmd" >&2
  exit 1
fi

mkdir -p "$output_dir"
base_name="$(basename "$input_xml")"
base_name="${base_name%.*}"

"$musescore_cmd" -o "$output_dir/$base_name.pdf" "$input_xml"
"$musescore_cmd" -o "$output_dir/$base_name.mid" "$input_xml"
"$musescore_cmd" -o "$output_dir/$base_name.wav" "$input_xml"

echo "Wrote outputs to: $output_dir"
