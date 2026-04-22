import argparse
import json
import subprocess
import sys
import time

from markupsafe import get_implementation_info

#: Benchmark scenarios grouped by category. Each entry is (name, expression).
BENCHMARK_SCENARIOS = {
    "escape": [
        ("short escape", '"<strong>Hello, World!</strong>"'),
        ("long escape", '"Hello, World!" * 1000'),
        ("long suffix", '"<strong>Hello, World!</strong>" + "x" * 100_000'),
    ],
    "plain": [
        ("short plain", '"Hello, World!"'),
        ("long plain", '"Hello, World!" * 1000'),
    ],
    "named": [
        ("short named escape", '"<strong>Hello, World!</strong>"'),
        ("long named escape", '"Hello, World!" * 1000'),
    ],
}


def estimate_scenario_cost(scenarios):
    """Compute escape cost estimates for each benchmark scenario.

    Uses :func:`markupsafe.escape_cost` to count the number of special
    characters in each scenario's input string, which can guide adaptive
    benchmark configuration.

    :param scenarios: List of (name, expression) tuples.
    :return: A dict mapping scenario names to their estimated cost.
    """
    from markupsafe import escape_cost as _escape_cost

    costs = {}
    for name, expr in scenarios:
        # Evaluate the expression to get the actual string value.
        value = eval(expr)  # noqa: S307
        costs[name] = _escape_cost(value)
    return costs


def collect_scenarios(categories=None):
    """Return a flat list of (name, expr) tuples filtered by category.

    :param categories: An iterable of category names to include, or ``None``
        to include all categories.
    """
    if categories is None:
        categories = BENCHMARK_SCENARIOS.keys()
    result = []
    for cat in categories:
        result.extend(BENCHMARK_SCENARIOS.get(cat, []))
    return result


def run_benchmarks(scenarios, implementations=("native", "speedups"),
                   output_format="text"):
    """Run pyperf benchmarks for each scenario and implementation.

    :param scenarios: List of (name, expression) tuples.
    :param implementations: Tuple of implementation names to benchmark.
    :param output_format: Either ``"text"`` or ``"json"``.
    :return: A list of result dicts when *output_format* is ``"json"``,
        otherwise ``None``.
    """
    impl_info = get_implementation_info()
    results = []

    for name, s in scenarios:
        is_named = _category_for(name) == "named"
        for mod in implementations:
            bench_name = f"{name} {mod}"
            escape_func = "_escape_inner_named" if is_named else "_escape_inner"
            started = time.monotonic()
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pyperf",
                    "timeit",
                    "--name",
                    bench_name,
                    "-s",
                    (
                        "import markupsafe\n"
                        f"from markupsafe._{mod} import {escape_func}\n"
                        f"markupsafe._escape_inner = {escape_func}\n"
                        "from markupsafe import escape\n"
                        f"s = {s}"
                    ),
                    "escape(s)",
                ],
                capture_output=(output_format == "json"),
                text=True,
            )
            elapsed = time.monotonic() - started

            if output_format == "json":
                results.append({
                    "name": bench_name,
                    "category": _category_for(name),
                    "implementation": mod,
                    "active_implementation": impl_info["active"],
                    "returncode": proc.returncode,
                    "elapsed_seconds": round(elapsed, 3),
                })

    if output_format == "json":
        return results
    return None


def _category_for(name):
    """Determine the category of a benchmark by its name."""
    for cat, entries in BENCHMARK_SCENARIOS.items():
        for entry_name, _ in entries:
            if entry_name == name:
                return cat
    return "unknown"


def main():
    parser = argparse.ArgumentParser(
        description="Run MarkupSafe escape benchmarks."
    )
    parser.add_argument(
        "--category",
        choices=list(BENCHMARK_SCENARIOS.keys()),
        nargs="*",
        default=None,
        help="Benchmark categories to run. Omit to run all.",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--impl",
        choices=["native", "speedups", "both"],
        default="both",
        help="Which implementation(s) to benchmark (default: both).",
    )
    args = parser.parse_args()

    scenarios = collect_scenarios(args.category)

    if args.impl == "both":
        implementations = ("native", "speedups")
    else:
        implementations = (args.impl,)

    results = run_benchmarks(
        scenarios,
        implementations=implementations,
        output_format=args.format,
    )

    if args.format == "json" and results is not None:
        costs = estimate_scenario_cost(scenarios)
        output = {
            "costs": costs,
            "results": results,
        }
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
