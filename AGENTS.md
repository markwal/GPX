# Repository guide

## Build and tests

GPX uses GNU Autotools. Build out of tree from the repository root:

```sh
mkdir build
cd build
../configure
make
make test
```

`make test` runs the decompiler tests and G-code-to-X3G golden-file checks for both G-code flavors, then checks the `s3gdump` output. The tests compare generated X3G files, logs, and decompiled command text against fixtures under `src/gpx/tests`. The test target requires `python3` and `diff`.

To run one decompiler test from the repository root, use `python3 src/gpx/tests/test_decompiler.py DecompilerTest.test_string_commands_and_offsets`.

To run just the `lint` fixture from the configured build directory after building:

```sh
./src/gpx/gpx -I -p -m r2x ../src/gpx/tests/lint.gcode src/gpx/lint.x3g > src/gpx/lint.log 2>&1
python3 ../scripts/s3g-decompiler.py src/gpx/lint.x3g > src/gpx/lint.txt 2>&1
diff -b ../src/gpx/tests/lint.x3g src/gpx/lint.x3g
diff -b ../src/gpx/tests/lint.log src/gpx/lint.log
diff -b ../src/gpx/tests/lint.txt src/gpx/lint.txt
```

## Architecture

- `src/gpx/gpx-main.c` owns the command-line interface, file/serial setup, and process lifecycle. The reusable conversion state and G-code parsing/translation logic live in `src/gpx/gpx.c`, with public state and callback definitions in `gpx.h`; `vector.c` provides coordinate/vector helpers.
- Machine-specific behavior is supplied by the `Machine` model and built-in tables in `src/shared/machine.h`, `std_machines.h`, and related machine headers. `machine_config.c` and `opt.c` load and apply INI configuration; `src/utils/machines.c` exports machine definitions as INI files.
- The shared S3G/X3G protocol reader/writer and command descriptions are in `src/shared/s3g.*` and `s3g_commands.h`. `src/utils/s3gdump.c` uses this layer to decode X3G files; `scripts/s3g-decompiler.py` provides the readable dump used by the conversion golden tests.
- `src/pymodule/` builds an optional Python extension around the GPX conversion code. The Cura plugin and scripts are separate integrations that consume the command-line tool or conversion output.

## Repository conventions

- Make build-system changes in `configure.ac` and the relevant `Makefile.am`; `configure` and `Makefile.in` are generated Autotools outputs.
- Conversion regressions are verified with paired checked-in inputs and golden outputs in `src/gpx/tests`. When behavior changes, update or add the relevant fixture outputs intentionally and run `make test`.
- Machine defaults and aliases are represented in the shared machine tables and configuration model, rather than duplicated in the CLI. Keep machine configuration parsing and exported INI behavior consistent with those tables.
- The test fixture invocations use `-I` to ignore ambient machine INI files, making expected conversions independent of local configuration.
