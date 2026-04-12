from __future__ import annotations

import argparse
import json

from chicago_crimes_lab.service.image_service import get_record_images


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch whitelisted record images")
    parser.add_argument("crime_id", type=int, help="Crime ID to fetch images for")
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignore cached metadata and refresh from remote sources",
    )
    args = parser.parse_args()
    payload = get_record_images(args.crime_id, refresh=args.refresh)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
