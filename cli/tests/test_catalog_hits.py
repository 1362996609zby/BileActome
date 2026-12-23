from pathlib import Path
from runpy import run_path

import pytest

scripts = Path(__file__).resolve().parents[1] / "src/bileactome/legacy/catalog"
parse = run_path(str(next(scripts.glob("step2*.py"))))["parse_domtblout"]
read = run_path(str(next(scripts.glob("step5*.py"))))["read_function_map"]


@pytest.mark.parametrize("program,gene", [("hmmscan", "query"), ("hmmsearch", "target")])
def test_domain_fields(tmp_path, program, gene):
    f = tmp_path / "family.txt"
    row = "target - 600 query - 418 5e-10 24.1 0 1 2 1e-12 {} 23.5 0 370 421 3 54 1 88 0.85 -\n"
    f.write_text(row.format("9e-9") + row.format("8e-10"))
    assert parse([f], ".txt", program, None)[gene]["family"] == (5e-10, -24.1, 8e-10, -23.5, 3, 54)


def test_policies(tmp_path):
    p = tmp_path / "map.tsv"
    header = "gene_id\tfunction\tfull_evalue\tfull_score\tdomain_evalue\tdomain_score\n"
    rows = ["g\tBaiCD\t5.9e-10\t24.1\t8.9e-10\t23.5\n",
            "g\tBaiN\t5.6e-197\t640.4\t6.2e-197\t640.3\n"]
    p.write_text(header + "".join(rows))
    assert read(p, "first").loc["g", "function"] == "BaiCD"
    assert len(read(p, "all")) == 2
    for order in (rows, rows[::-1]):
        p.write_text(header + "".join(order))
        result = read(p, "best")
        assert list(result) == ["function"]
        assert result.loc["g", "function"] == "BaiN"
    p.write_text(header + "g\tA\t0\t10\t0\t10\ng\tZ\t0\t20\t0\t10\n")
    assert read(p, "best").loc["g", "function"] == "Z"
    p.write_text("gene_id\tfunction\ng\tA\ng\tB\n")
    with pytest.raises(ValueError, match="Rerun Step 2"):
        read(p, "best")
