#!/usr/bin/env python3
"""Validate and add Laudo Cards entries to site/data/cards.json.

Only the standard library is needed, except for uploading local images, which
uses the `cloudinary` package (run with `uv run --with cloudinary`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_ENV_FILE = REPO_ROOT / ".env"
DEFAULT_CARDS_FILE = REPO_ROOT / "site" / "data" / "cards.json"

# Key order of a card in cards.json.
CARD_FIELDS = (
    "id",
    "name",
    "number",
    "full_name",
    "set_name",
    "year",
    "rarity",
    "pokemon_type",
    "language",
    "illustrator_name",
    "acquisition_price",
    "added_date",
    "available_for_trade",
    "grading_company",
    "certificate_number",
    "grading_year",
    "cert_link",
    "image_front_url",
    "image_back_url",
    "grade",
    "links",
    "history_markdown",
    "grader_notes_markdown",
    "card_history",
    "created_at",
    "tcgplayer",
)
# Key order used in cards.json.
GRADE_FIELDS = ("edges", "final", "corners", "surface", "centering", "description")
OPTIONAL_GRADE_FIELDS = {"stars"}
LINK_FIELDS = ("ebay", "myp_cards", "tcg_player", "liga_pokemon", "price_charting")
TCGPLAYER_FIELDS = (
    "category_id",
    "group_id",
    "product_id",
    "sub_type",
    "reference",
    "note",
)
REQUIRED_STRINGS = (
    "name",
    "number",
    "full_name",
    "set_name",
    "grading_company",
    "certificate_number",
)
OPTIONAL_STRINGS = (
    "rarity",
    "pokemon_type",
    "language",
    "illustrator_name",
    "history_markdown",
    "grader_notes_markdown",
    "card_history",
)
URL_FIELDS = ("cert_link", "image_front_url", "image_back_url")


class CardAdminError(Exception):
    """Expected input, configuration, or integrity error."""


def load_json(path: Path, what: str) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CardAdminError(f"{what} not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise CardAdminError(
            f"invalid JSON in {what} at line {exc.lineno}, column {exc.colno}"
        ) from exc


def load_payload(path: Path) -> dict[str, Any]:
    data = load_json(path, "input file")
    if not isinstance(data, dict):
        raise CardAdminError("the JSON root must be an object")
    return data


def load_cards(path: Path) -> list[dict[str, Any]]:
    cards = load_json(path, "cards file")
    if not isinstance(cards, list):
        raise CardAdminError("cards.json must be an array of cards")
    return cards


def grader_slug(name: str) -> str:
    """Same rule as graderSlug in site/js/common.js."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_url(field: str, value: Any) -> None:
    if value is None:
        return
    if not isinstance(value, str) or not value.strip():
        raise CardAdminError(f"{field} must be a URL or null")
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise CardAdminError(f"{field} must be an absolute HTTP(S) URL")


def reject_unknown(label: str, value: dict[str, Any], allowed: set[str]) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise CardAdminError(f"unknown {label} fields: {', '.join(unknown)}")


def validate_payload(payload: dict[str, Any]) -> None:
    reject_unknown("top-level", payload, set(CARD_FIELDS))

    for field in REQUIRED_STRINGS:
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            raise CardAdminError(f"{field} must be a non-empty string")
    for field in OPTIONAL_STRINGS:
        value = payload.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise CardAdminError(f"{field} must be a non-empty string or null")

    card_id = payload.get("id")
    if card_id is not None and (
        not isinstance(card_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", card_id)
    ):
        raise CardAdminError("id may only use letters, digits, '.', '_' and '-'")

    year = payload.get("year")
    if not isinstance(year, int) or isinstance(year, bool):
        raise CardAdminError("year must be an integer")
    grading_year = payload.get("grading_year")
    if grading_year is not None and (
        not isinstance(grading_year, int) or isinstance(grading_year, bool)
    ):
        raise CardAdminError("grading_year must be an integer or null")

    available = payload.get("available_for_trade", False)
    if not isinstance(available, bool):
        raise CardAdminError("available_for_trade must be true or false")

    price = payload.get("acquisition_price")
    if price is not None and (not is_number(price) or price < 0):
        raise CardAdminError("acquisition_price must be a non-negative number")

    added_date = payload.get("added_date")
    if added_date is not None:
        try:
            date.fromisoformat(added_date)
        except (TypeError, ValueError) as exc:
            raise CardAdminError("added_date must use YYYY-MM-DD") from exc

    created_at = payload.get("created_at")
    if created_at is not None:
        try:
            datetime.fromisoformat(created_at)
        except (TypeError, ValueError) as exc:
            raise CardAdminError("created_at must be an ISO 8601 timestamp") from exc

    validate_grade(payload.get("grade"))
    validate_links(payload.get("links"))
    validate_tcgplayer(payload.get("tcgplayer"))
    for field in URL_FIELDS:
        validate_url(field, payload.get(field))


def validate_grade(grade: Any) -> None:
    if not isinstance(grade, dict):
        raise CardAdminError("grade must be an object")
    reject_unknown("grade", grade, set(GRADE_FIELDS) | OPTIONAL_GRADE_FIELDS)
    if "final" not in grade:
        raise CardAdminError("grade.final is required (use null for authentic-only)")
    for field in ("centering", "corners", "edges", "surface", "final"):
        value = grade.get(field)
        if value is None:
            continue
        if not is_number(value):
            raise CardAdminError(f"grade.{field} must be numeric or null")
        if not 0 <= float(value) <= 10:
            raise CardAdminError(f"grade.{field} must be between 0 and 10")
    description = grade.get("description")
    if description is not None and not isinstance(description, str):
        raise CardAdminError("grade.description must be a string or null")
    stars = grade.get("stars")
    if stars is not None and (
        not isinstance(stars, int) or isinstance(stars, bool) or not 1 <= stars <= 5
    ):
        raise CardAdminError("grade.stars must be an integer between 1 and 5")


def validate_links(links: Any) -> None:
    if not isinstance(links, dict):
        raise CardAdminError("links must be an object; use {} when empty")
    reject_unknown("link", links, set(LINK_FIELDS))
    for field, value in links.items():
        validate_url(f"links.{field}", value)


def validate_tcgplayer(tcgplayer: Any) -> None:
    if tcgplayer is None:
        return
    if not isinstance(tcgplayer, dict):
        raise CardAdminError("tcgplayer must be an object or null")
    reject_unknown("tcgplayer", tcgplayer, set(TCGPLAYER_FIELDS))
    for field in ("category_id", "group_id", "product_id"):
        value = tcgplayer.get(field)
        if not isinstance(value, int) or isinstance(value, bool):
            raise CardAdminError(f"tcgplayer.{field} must be an integer")
    sub_type = tcgplayer.get("sub_type")
    if not isinstance(sub_type, str) or not sub_type.strip():
        raise CardAdminError("tcgplayer.sub_type must be a non-empty string")
    for field in ("reference", "note"):
        value = tcgplayer.get(field)
        if value is not None and not isinstance(value, str):
            raise CardAdminError(f"tcgplayer.{field} must be a string or null")


def card_id_for(payload: dict[str, Any]) -> str:
    if payload.get("id"):
        return payload["id"]
    slug = grader_slug(payload["grading_company"])
    certificate = re.sub(r"[^A-Za-z0-9._-]+", "-", payload["certificate_number"].strip())
    return f"{slug}-{certificate}".strip("-")


def integrity_check(
    cards: list[dict[str, Any]], payload: dict[str, Any], allow_new_grader: bool
) -> str:
    grader = payload["grading_company"].strip()
    certificate = payload["certificate_number"].strip()
    graders = sorted({c.get("grading_company") for c in cards if c.get("grading_company")})
    if grader not in graders and not allow_new_grader:
        raise CardAdminError(
            f"grading company is not in cards.json yet: {grader}. "
            f"Existing: {', '.join(graders)}. Use --allow-new-grader if it is new."
        )

    card_id = card_id_for(payload)
    for card in cards:
        same_cert = (
            card.get("grading_company") == grader
            and str(card.get("certificate_number", "")).strip() == certificate
        )
        if same_cert or str(card.get("id", "")).lower() == card_id.lower():
            raise CardAdminError(
                "duplicate card found: "
                f"id={card.get('id')} name={card.get('name', 'unknown')}"
            )
    return card_id


def build_card(payload: dict[str, Any], card_id: str) -> dict[str, Any]:
    grade = payload["grade"]
    links = payload["links"]
    tcgplayer = payload.get("tcgplayer")
    values = dict(payload)
    values["id"] = card_id
    values["available_for_trade"] = payload.get("available_for_trade", False)
    values["added_date"] = payload.get("added_date") or date.today().isoformat()
    values["created_at"] = payload.get("created_at") or datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")
    values["grade"] = {field: grade.get(field) for field in GRADE_FIELDS}
    if grade.get("stars") is not None:
        values["grade"]["stars"] = grade["stars"]
    values["links"] = {field: links.get(field) for field in LINK_FIELDS}
    values["tcgplayer"] = (
        None
        if tcgplayer is None
        else {field: tcgplayer.get(field) for field in TCGPLAYER_FIELDS}
    )
    return {field: values.get(field) for field in CARD_FIELDS}


def write_cards(path: Path, cards: list[dict[str, Any]]) -> None:
    text = json.dumps(cards, ensure_ascii=False, indent=2)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def load_environment(env_file: Path) -> None:
    """Load KEY=VALUE lines from .env without overriding the environment."""
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


def upload_image(path: Path, env_file: Path, grader: str) -> tuple[str, str]:
    if not path.is_file():
        raise CardAdminError(f"image file not found: {path}")
    load_environment(env_file)
    required = (
        "CLOUDINARY_CLOUD_NAME",
        "CLOUDINARY_API_KEY",
        "CLOUDINARY_API_SECRET",
    )
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise CardAdminError(f"missing Cloudinary settings: {', '.join(missing)}")
    try:
        import cloudinary
        import cloudinary.uploader
    except ImportError as exc:
        raise CardAdminError(
            "cloudinary is unavailable; run with uv run --with cloudinary"
        ) from exc

    cloudinary.config(
        cloud_name=os.environ["CLOUDINARY_CLOUD_NAME"],
        api_key=os.environ["CLOUDINARY_API_KEY"],
        api_secret=os.environ["CLOUDINARY_API_SECRET"],
        secure=True,
    )
    folder = os.getenv("CLOUDINARY_FOLDER", "laudo_cards")
    try:
        result = cloudinary.uploader.upload(
            str(path),
            folder=f"{folder}/{grader_slug(grader)}",
            public_id=uuid.uuid4().hex,
            resource_type="image",
            overwrite=True,
        )
    except Exception as exc:
        raise CardAdminError(f"image upload failed ({type(exc).__name__})") from exc
    secure_url = result.get("secure_url")
    uploaded_public_id = result.get("public_id")
    if not secure_url or not uploaded_public_id:
        raise CardAdminError("Cloudinary did not return secure_url and public_id")
    return secure_url, uploaded_public_id


def cleanup_uploads(public_ids: list[str]) -> None:
    if not public_ids:
        return
    try:
        import cloudinary.uploader

        for public_id in public_ids:
            cloudinary.uploader.destroy(
                public_id, resource_type="image", invalidate=True
            )
    except Exception:
        print(
            "warning: automatic Cloudinary cleanup failed; inspect recent uploads",
            file=sys.stderr,
        )


def print_json(data: dict[str, Any]) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def command_list_graders(args: argparse.Namespace) -> None:
    cards = load_cards(args.cards_file)
    counts: dict[str, int] = {}
    for card in cards:
        name = card.get("grading_company")
        if name:
            counts[name] = counts.get(name, 0) + 1
    print_json({"graders": dict(sorted(counts.items()))})


def command_preflight(args: argparse.Namespace) -> None:
    payload = load_payload(args.input)
    validate_payload(payload)
    card_id = integrity_check(
        load_cards(args.cards_file), payload, args.allow_new_grader
    )
    print_json(
        {
            "status": "ready",
            "id": card_id,
            "name": payload["name"],
            "grading_company": payload["grading_company"],
            "certificate_number": payload["certificate_number"],
        }
    )


def command_create(args: argparse.Namespace) -> None:
    payload = load_payload(args.input)
    validate_payload(payload)
    cards = load_cards(args.cards_file)
    card_id = integrity_check(cards, payload, args.allow_new_grader)

    uploaded_ids: list[str] = []
    try:
        image_sources = (
            ("image_front_url", args.front_image),
            ("image_back_url", args.back_image),
        )
        for field, local_path in image_sources:
            if payload.get(field) and local_path:
                raise CardAdminError(
                    f"provide either {field} or its image file, not both"
                )
            if local_path:
                url, public_id = upload_image(
                    local_path, args.env_file, payload["grading_company"]
                )
                payload[field] = url
                uploaded_ids.append(public_id)
            if not payload.get(field) and not args.allow_missing_images:
                raise CardAdminError(f"{field} or its local image file is required")

        validate_payload(payload)
        card = build_card(payload, card_id)
        write_cards(args.cards_file, [*cards, card])
        if not any(c.get("id") == card_id for c in load_cards(args.cards_file)):
            raise CardAdminError("read-back verification failed; inspect cards.json")
    except CardAdminError:
        cleanup_uploads(uploaded_ids)
        raise
    except Exception as exc:
        cleanup_uploads(uploaded_ids)
        raise CardAdminError(f"cards.json write failed ({type(exc).__name__})") from exc

    print_json(
        {
            "status": "created",
            "id": card_id,
            "name": card["name"],
            "grading_company": card["grading_company"],
            "certificate_number": card["certificate_number"],
            "path": f"laudo.html?id={card_id}",
        }
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cards-file",
        type=Path,
        default=DEFAULT_CARDS_FILE,
        help="collection file (default: site/data/cards.json)",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=DEFAULT_ENV_FILE,
        help="dotenv file with the Cloudinary settings (default: repository .env)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser(
        "list-graders", help="list the graders already in cards.json"
    )
    list_parser.set_defaults(handler=command_list_graders)

    preflight_parser = subparsers.add_parser(
        "preflight", help="validate schema, grader, and duplicate status"
    )
    create_parser = subparsers.add_parser(
        "create", help="upload images and append the card to cards.json"
    )
    for sub in (preflight_parser, create_parser):
        sub.add_argument("--input", type=Path, required=True)
        sub.add_argument(
            "--allow-new-grader",
            action="store_true",
            help="accept a grading company that has no card in cards.json yet",
        )
    preflight_parser.set_defaults(handler=command_preflight)

    create_parser.add_argument("--front-image", type=Path)
    create_parser.add_argument("--back-image", type=Path)
    create_parser.add_argument(
        "--allow-missing-images",
        action="store_true",
        help="allow an incomplete card only when the user explicitly requested it",
    )
    create_parser.set_defaults(handler=command_create)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        args.handler(args)
    except CardAdminError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
