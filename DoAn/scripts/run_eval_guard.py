"""Chạy eval/run_eval.py (đã khóa, không sửa) với đúng tham số, chỉ khác cách xử lý một lỗi của Neo4j khi chấm.

    python scripts/run_eval_guard.py --baseline <module> --model <model> --split test2 --run <k> --interleave

Vì sao cần (15/12/2026, lượt proposed_abc gpt-oss-20b lượt 2, câu PA-12-03): Cypher của model là
`MATCH p = shortestPath((l)-[:KNOWS*]-(x)) WHERE length(p) = 3` với x là mọi Person. Neo4j 5.26.31 gặp
StackOverflowError gần như ngay, nhưng không gửi được lỗi về client (debug.log: "Unable to send error back to the
client. java.lang.NullPointerException: payload cannot be null"). Client chờ hết thời gian nhận 120 s rồi báo
ServiceUnavailable (defunct connection). run_eval.evaluate coi ServiceUnavailable là "Neo4j không chạy" và dừng cả
lượt, nên chạy lại bao nhiêu lần cũng dừng ở đúng câu đó.

Bọc này thay run_eval.run_query trong lúc chấm Cypher DỰ ĐOÁN (Cypher gold giữ nguyên cách cũ):
- gặp ServiceUnavailable hoặc SessionExpired thì chạy lại một lần trên kết nối mới (lỗi mạng thoáng qua sẽ qua);
- lần thứ hai vẫn lỗi thì ném RuntimeError, evaluate() gán `execution_error` và ghi lỗi vào trường `error`.
Như vậy Neo4j vẫn phải trả lời được Cypher gold của câu đó (chứng tỏ Neo4j đang chạy), nếu không lượt vẫn dừng như cũ.
Mọi phần khác (sinh Cypher, cache, chấm, file kết quả, meta) là code của run_eval.py ở tag freeze-cuoi-ky.
Mỗi câu bị gán theo cách này được ghi thêm vào results/audit/judge_guard_test2.json.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))   # như khi chạy `python eval/run_eval.py`

import run_eval  # noqa: E402
from neo4j.exceptions import ServiceUnavailable, SessionExpired  # noqa: E402

LOG = ROOT / "results" / "audit" / "judge_guard_test2.json"
_run_query, _evaluate = run_eval.run_query, run_eval.evaluate
GUARD_NOTE = ("Neo4j bỏ kết nối 2 lần khi chạy Cypher này (lỗi của Neo4j 5.26: không gửi được lỗi về client); "
              "gán execution_error bằng scripts/run_eval_guard.py")


def _log(q, cypher, error):
    data = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    argv = sys.argv[1:]
    arg = lambda flag, default=None: argv[argv.index(flag) + 1] if flag in argv[:-1] else default  # noqa: E731
    data.append({"at": datetime.now().astimezone().isoformat(timespec="seconds"),
                 "file": run_eval.file_name(arg("--baseline"), arg("--model"), arg("--run", "1")),
                 "id": q["id"], "cypher": cypher, "error": error})
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def evaluate(session, q, entry):
    predicted = entry.get("cypher")

    def run_query(sess, cypher):
        if cypher != predicted:   # Cypher gold: như cũ, lỗi kết nối thì dừng cả lượt
            return _run_query(sess, cypher)
        errors = []
        for _ in range(2):
            try:
                return _run_query(sess, cypher)
            except (ServiceUnavailable, SessionExpired) as e:
                errors.append(f"{type(e).__name__}: {str(e)[:150]}")
                print(f"{q['id']}: {errors[-1]}", flush=True)
        _log(q, cypher, errors[-1])
        raise RuntimeError(f"{GUARD_NOTE}. {errors[-1]}")

    run_eval.run_query = run_query
    try:
        return _evaluate(session, q, entry)
    finally:
        run_eval.run_query = _run_query


run_eval.evaluate = evaluate

if __name__ == "__main__":
    sys.argv[0] = str(ROOT / "eval" / "run_eval.py")
    run_eval.main()
