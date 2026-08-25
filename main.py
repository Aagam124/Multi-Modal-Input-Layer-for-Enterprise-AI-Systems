#!/usr/bin/env python3
"""
CLI demo for the Multi-Modal Input Layer.

Usage:
    python main.py --text "What's the status of my order?"
    python main.py --file sample_voice.wav
    python main.py --file sample_image.jpg
    python main.py --file sample_document.pdf
    python main.py --file sample.wav --type voice   # force modality

Prints the standardized schema produced by the router, then the
agent's response to it — demonstrating the full flow described in
Section 5.4 of the internship report.
"""
import argparse
import json
import sys

from mm_input_layer.router import route
from mm_input_layer.agent import respond


def main():
    parser = argparse.ArgumentParser(description="Multi-Modal Input Layer demo")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Plain text input")
    group.add_argument("--file", help="Path to a voice/image/document/other file")
    parser.add_argument(
        "--type",
        dest="input_type",
        choices=["text", "voice", "image", "document", "other"],
        help="Force a specific modality instead of auto-detecting from the file extension",
    )
    args = parser.parse_args()

    schema_instance = route(
        text=args.text,
        file_path=args.file,
        input_type=args.input_type,
    )

    print("=== Standardized Schema ===")
    print(json.dumps(schema_instance, indent=2))

    print("\n=== Agent Response ===")
    print(respond(schema_instance))


if __name__ == "__main__":
    sys.exit(main())
