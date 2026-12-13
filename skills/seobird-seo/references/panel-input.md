# Score a reviewed answer panel

Use one target brand per file. Pass the exact verified hostnames to include. Domains are compared case-insensitively. Subdomains require their own entry. For redirect links, retain the original in your notes and count the destination only after verifying it. No DNS or URL lookups run.

```sh
python3 "<skill folder>/scripts/score_visibility.py" panel.jsonl --host pine.example --host docs.pine.example
```

Use one JSON object per attempt. Each id must be unique across the file. Use the same panel label only for a fixed set of prompts, market, date window and sampling rules. Change it for a new wave. Set engine to the provider and model version, mode to the search setting, locale to language and market, and segment to branded or discovery. Keep the source transcript privately keyed by id.

```json
{"id":"a1","panel":"week1","engine":"demo","mode":"search","locale":"en-US","segment":"discovery","status":"ok","named":true,"recommended":false,"links":["https://rival.example/docs"]}
{"id":"a2","panel":"week1","engine":"demo","mode":"search","locale":"en-US","segment":"discovery","status":"ok","named":false,"recommended":false,"links":[]}
{"id":"a3","panel":"week1","engine":"demo","mode":"search","locale":"en-US","segment":"discovery","status":"timeout"}
```

For successful answers provide two reviewed booleans for the target and a list of all cited HTTP(S) URLs. Use error, timeout or unusable for missing answers and omit the three evidence fields. Never infer recommendations from the presence of a URL.

This example yields two successful responses, one timeout, one mention and no recommendations or owned links. Rates are fractions. A null rate means no successful answers. Inspect failure counts alongside rates and review any unverified hosts before reporting. Totals describe the supplied sample only.
