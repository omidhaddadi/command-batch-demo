# Command Batch Demo

An offline Python demo for batching fictional devices and recording simulated
command results. It has no network client and never sends commands. The
reserved host `https://portal.example.invalid` appears only as a label in the
JSON log. No account or credentials are needed.

## Try it

Requires Python 3.9 or later and no third-party packages. From this directory:

```shell
python send_command.py run --file example_serials.csv --command DEMO_STATUS --dry-run
python send_command.py run --file example_serials.csv --custom-command SIM-CHECK --log simulation.json
```

`DEMO_STATUS` and `DEMO_PING` are fictional predefined commands. Custom names
must start with `SIM-`. Each batch contains up to 500 devices. Log entries
show offsets five minutes apart without making you wait. Repeated serials
within one input are counted only once.

[`example_log.json`](example_log.json) shows the generated
JSON format. Pick a new log filename for another run; existing files are never
overwritten.

## Generate a fake device list

```shell
python send_command.py generate --output serials.csv --count 501 --seed 42
python send_command.py run --file serials.csv --log two-batches.json
```

Open the CSV in Excel to edit the list. Keep the `serial` header and use only
fictional `DEMO-########` identifiers. Omit `--seed` to generate a different list.

Run the local tests with `python -m unittest -v`.
