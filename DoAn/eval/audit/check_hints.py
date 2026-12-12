"""Kiểm tra gợi ý (B) trong các lượt chạy: có câu nào mất gợi ý vì lỗi kết nối Neo4j không.

Chạy:  python eval/audit/check_hints.py                # mặc định split test2
       python eval/audit/check_hints.py --split dev --md results/audit/goi_y_b_dev.md

Lý do: eval/proposed/entity_link.py (đã khóa) bỏ qua mọi lỗi khi truy vấn Neo4j (except Exception: return []), nên
nếu kết nối rớt đúng lúc (B) chạy, câu đó không có gợi ý mà kết quả vẫn được ghi như bình thường. (B) không gọi LLM,
nên cùng một câu hỏi phải cho cùng gợi ý ở mọi lượt. Script tính lại gợi ý của mọi câu bằng format_hints trên một kết
nối mới, rồi so với khối "Relevant entities in the graph:" trong info.prompt_extra của từng lượt có (B)
(meta.components chứa "B"). Câu llm_error không có prompt nên bỏ qua. Chỉ đọc Neo4j.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval"))

from neo4j import READ_ACCESS, GraphDatabase  # noqa: E402

from pilot_text2cypher import AUTH, URI  # noqa: E402
from proposed.entity_link import format_hints  # noqa: E402

MARK = "Relevant entities in the graph:"


def hints_of(text):
    text = text or ""
    return text.split(MARK, 1)[1].strip() if MARK in text else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--split", default="test2")
    ap.add_argument("--md", default=None, help="file báo cáo (mặc định results/audit/goi_y_b_<split>.md)")
    args = ap.parse_args()
    questions = json.loads((ROOT / "eval" / "questions" / f"{args.split}.json").read_text(encoding="utf-8"))
    runs = []
    for f in sorted((ROOT / "results" / "runs" / args.split).glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        if "B" in (data["meta"].get("components") or []) and not data["meta"].get("partial"):
            runs.append((f.name, data["results"]))
    if not runs:
        raise SystemExit(f"Chưa có lượt nào có (B) trong results/runs/{args.split}/")

    driver = GraphDatabase.driver(URI, auth=AUTH)
    with driver.session(default_access_mode=READ_ACCESS) as session:
        fresh = {q["id"]: hints_of(format_hints(session, q["question"])) for q in questions}
    driver.close()

    lines = [f"# Kiểm tra gợi ý (B) trên {args.split}", "",
             "Tạo bởi `eval/audit/check_hints.py`. Gợi ý (B) của từng câu được tính lại trên một kết nối Neo4j mới rồi "
             "so với gợi ý đã đưa vào prompt ở từng lượt có (B). Khác nhau nghĩa là lượt đó có thể đã mất gợi ý vì lỗi "
             "kết nối (code (B) bỏ qua lỗi Neo4j).", "",
             f"Số câu: {len(questions)}; {sum(not h for h in fresh.values())} câu không có gợi ý nào khi tính lại.", "",
             "| Lượt | Câu so được | llm_error (bỏ qua) | Gợi ý khác bản tính lại |", "|---|---|---|---|"]
    total_diff = 0
    details = []
    for name, results in runs:
        diff, skipped = [], 0
        for r in results:
            if r["verdict"] == "llm_error":
                skipped += 1
                continue
            got = hints_of((r.get("info") or {}).get("prompt_extra"))
            if got != fresh.get(r["id"], ""):
                diff.append(r["id"])
                details.append(f"- `{name}` {r['id']}: trong lượt {got[:150]!r}; tính lại {fresh.get(r['id'], '')[:150]!r}")
        total_diff += len(diff)
        lines.append(f"| `{name}` | {len(results) - skipped} | {skipped} | {', '.join(diff) or 'không có'} |")
    lines += [""] + (["Chi tiết:", ""] + details + [""] if details else
                     ["Mọi lượt có (B) đều nhận đúng gợi ý như bản tính lại: không câu nào mất gợi ý vì lỗi kết nối.", ""])
    out = Path(args.md) if args.md else ROOT / "results" / "audit" / f"goi_y_b_{args.split}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"Đã ghi {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    sys.exit(1 if total_diff else 0)


if __name__ == "__main__":
    main()
