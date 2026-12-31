python -m data_gen.generate_fmcg_data

<!-- python -m interop.format_converter --day-dir data_gen/sample_landing/2026-12-28 --out-dir data_gen/sample_converted/2026-12-28
python -m interop.format_converter --day-dir data_gen/sample_landing/2026-12-29 --out-dir data_gen/sample_converted/2026-12-29
python -m interop.format_converter --day-dir data_gen/sample_landing/2026-12-30 --out-dir data_gen/sample_converted/2026-12-30 -->

$regions = @("IN", "UK", "US", "LATAM")
$dates = @("2026-12-28", "2026-12-29", "2026-12-30")

foreach ($r in $regions) {
    foreach ($d in $dates) {
        python -m interop.format_converter `
            --day-dir "data_gen/sample_landing/region=$r/batch=$d" `
            --out-dir "data_gen/sample_converted/region=$r/batch=$d"
    }
}

pytest -q 
ruff check data_gen interop tests

<!-- only if the above code doesn't give desired result -->
python -m pytest -q
ruff check --fix data_gen interop tests
ruff check data_gen interop tests