import argparse


def cmd_scrape(args):
    from main import run

    run(
        args.query,
        limit_details=args.limit_details,
        min_rating=args.min_rating,
    )


def cmd_send(args):
    from send_campaign import run

    run(limit=args.limit, dry_run=args.dry_run, account=args.account)


def cmd_export_calls(args):
    from export_cold_call_list import main as export_main

    export_main()


def cmd_stats(args):
    from app.database.db import create_tables
    from app.database.manager import DatabaseManager
    from app.utils.phone import is_mobile_number, normalize_phone

    create_tables()
    db = DatabaseManager()
    stats = db.get_stats()
    leads = db.get_uncontacted_leads()
    db.close()

    mobile = sum(1 for row in leads if is_mobile_number(normalize_phone(row[3])))
    landline = len(leads) - mobile

    print(f"Total businesses saved:        {stats['total']}")
    print(f"  with a phone number:         {stats['with_phone']}")
    print(f"  with no website:             {stats['no_website']}")
    print()
    print("Ready to contact (no website, has phone, not contacted):")
    print(f"  WhatsApp (mobile numbers):   {mobile}")
    print(f"  Cold call (landline):        {landline}")
    print()
    print("By status:")
    for status, count in stats["by_status"].items():
        print(f"  {status:<16} {count}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="leadai",
        description="LocalLeadAI - find local businesses and reach out.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("scrape", help="Search Google Maps and save businesses")
    p.add_argument(
        "query", nargs="?", default="Restaurants in Karachi",
        help="e.g. 'Dentists in Lahore'",
    )
    p.add_argument(
        "--min-rating", type=float, default=None,
        help="Only save businesses at or above this rating",
    )
    p.add_argument(
        "--limit-details", type=int, default=None,
        help="Only look up phone/website for the first N businesses (testing)",
    )
    p.set_defaults(func=cmd_scrape)

    p = sub.add_parser("send", help="Send WhatsApp messages to uncontacted leads")
    p.add_argument("--limit", type=int, default=None, help="Message at most N leads")
    p.add_argument("--dry-run", action="store_true", help="Preview only, send nothing")
    p.add_argument("--account", default="main", help="WhatsApp account/session name")
    p.set_defaults(func=cmd_send)

    p = sub.add_parser(
        "export-calls",
        help="Write landline / failed-WhatsApp leads to output/cold_call_list.csv",
    )
    p.set_defaults(func=cmd_export_calls)

    p = sub.add_parser("stats", help="Show lead counts and pipeline status")
    p.set_defaults(func=cmd_stats)

    return parser


def main():
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
