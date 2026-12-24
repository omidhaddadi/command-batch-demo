import argparse
import csv
import json
import random
import re
from pathlib import Path


PORTAL = "https://portal.example.invalid"
BATCH_SIZE = 500
INTERVAL_SECONDS = 300
PREDEFINED = ("DEMO_STATUS", "DEMO_PING")
SERIAL_PATTERN = re.compile(r"DEMO-[0-9]{8}")
CUSTOM_PATTERN = re.compile(r"SIM-[A-Z0-9_-]{1,48}")


def generate_serials(output, count, seed):
    if not 1 <= count <= 100_000_000:
        raise ValueError("Count must be between 1 and 100,000,000.")
    numbers = random.Random(seed).sample(range(100_000_000), count)
    with output.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["serial"])
        writer.writerows((f"DEMO-{number:08d}",) for number in numbers)


def read_serials(source):
    serials = {}
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != ["serial"]:
            raise ValueError("Expected a single CSV column named 'serial'.")
        for line, row in enumerate(reader, start=2):
            if len(row) != 1 or not SERIAL_PATTERN.fullmatch(row[0]):
                raise ValueError(f"CSV line {line}: expected one synthetic DEMO-######## serial.")
            serials[row[0]] = None
    if not serials:
        raise ValueError("The CSV contains no synthetic devices.")
    return list(serials)


def build_log(serials, predefined, custom):
    if custom is not None and not CUSTOM_PATTERN.fullmatch(custom):
        raise ValueError("Custom commands must be fake SIM- names, such as SIM-CHECK.")
    command = {"mode": "custom", "value": custom} if custom else {
        "mode": "predefined", "value": predefined or "DEMO_STATUS"
    }
    return {
        "simulation": True,
        "portal_placeholder": PORTAL,
        "command": command,
        "device_count": len(serials),
        "batches": [
            {
                "batch": index + 1,
                "simulated_offset_seconds": index * INTERVAL_SECONDS,
                "device_count": len(serials[start:start + BATCH_SIZE]),
                "status": "simulated",
            }
            for index, start in enumerate(range(0, len(serials), BATCH_SIZE))
        ],
    }


def main():
    parser = argparse.ArgumentParser(description="Offline simulator for synthetic device batches.")
    commands = parser.add_subparsers(dest="action", required=True)
    generate = commands.add_parser("generate", help="Generate an Excel-editable CSV of fake serials.")
    generate.add_argument("--output", type=Path, required=True)
    generate.add_argument("--count", type=int, default=8)
    generate.add_argument("--seed", type=int, help="Optional seed for a reproducible fake list.")
    run = commands.add_parser("run", help="Simulate command batches and write a JSON log.")
    run.add_argument("--file", type=Path, required=True)
    run.add_argument("--log", type=Path, default=Path("simulation.json"))
    run.add_argument("--dry-run", action="store_true", help="Print batch counts without writing a log.")
    command_modes = run.add_mutually_exclusive_group()
    command_modes.add_argument("--command", choices=PREDEFINED)
    command_modes.add_argument("--custom-command", help="A synthetic name such as SIM-CHECK.")
    args = parser.parse_args()

    try:
        if args.action == "generate":
            generate_serials(args.output, args.count, args.seed)
            print(f"Wrote {args.count} synthetic serials to {args.output}.")
            return

        log = build_log(read_serials(args.file), args.command, args.custom_command)
        if not args.dry_run:
            with args.log.open("x", encoding="utf-8") as stream:
                json.dump(log, stream, indent=2)
                stream.write("\n")
        print(f"{log['device_count']} synthetic devices in {len(log['batches'])} simulated batch(es).")
        if not args.dry_run:
            print(f"JSON log written to {args.log}.")
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
