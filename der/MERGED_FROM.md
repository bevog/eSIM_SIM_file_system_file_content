# Merged into eUICC Profile Workbench

Source: `bevog/eSIM_DER_parsing` @ `5966b54`

`go` directive in `app/go.mod` / `third_party/sim_reader/go.mod` may be relaxed to match the local toolchain.
Build:

```bash
./der/build.sh
```

Shared TS.48 workbook lives at `vendor/TS.48 v7.0 eSIM_GTP_Profile_Structure.xlsx` (not duplicated under `der/`).
