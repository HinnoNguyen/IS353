"""Kiểm tra demo Streamlit (kế hoạch cuối kỳ, mục 8.3) bằng streamlit.testing.v1.AppTest, không cần trình duyệt.

Chạy từ thư mục DoAn:
    python scripts/check_demo.py                      # 9 câu (khoảng 18 lần gọi Groq) + 2 ca lỗi
    python scripts/check_demo.py --errors-only        # chỉ 2 ca lỗi, không gọi Groq
    python scripts/check_demo.py --out results/audit/kiem_tra_demo.json

Dùng key trong .env giống demo. Ca "Neo4j không chạy" được giả lập bằng NEO4J_URI trỏ vào một cổng không có Neo4j,
để không phải tắt container khi đang chạy thí nghiệm. Mỗi ca lỗi chạy trong một tiến trình riêng vì cấu hình
Neo4j và key được đọc lúc import.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app" / "streamlit_app.py")
FULL = "Pipeline đầy đủ A+B+C+D (gpt-oss-20b)"
B1 = "B1 zero-shot (gpt-oss-20b)"
CASES = [   # (loại, cấu hình, câu hỏi): 5 câu mẫu của dev (mỗi loại một câu), 3 câu tự đặt, 1 câu so sánh với B1
    ("mau", FULL, "What university does John Ahmad attend?"),
    ("mau", FULL, "How many people live in Hong Kong?"),
    ("mau", FULL, "Which country does Wilson Agudelo live in?"),
    ("mau", FULL, "What is the length of the shortest friendship path between Ayesha Butt and Hồ Chí Loan?"),
    ("mau", FULL, "How many people joined the network in March 2011?"),
    ("tu_dat", FULL, "Which city does Bang Pham Ba live in?"),
    ("tu_dat", FULL, "How many people live in Vietnam?"),
    ("tu_dat", FULL, "Who are the friends of Hồ Chí Loan?"),
    ("so_sanh", B1, "How many people live in Hong Kong?"),
]
ERRORS = {"nokey": {"GROQ_API_KEY": ""}, "noneo4j": {"NEO4J_URI": "bolt://localhost:7699"}}


def ask(config, question):
    from streamlit.testing.v1 import AppTest
    t0 = time.time()
    at = AppTest.from_file(APP, default_timeout=600)
    at.run()
    at.selectbox[0].select(config)
    at.text_input[0].input(question)
    at.button[0].click()
    at.run()
    return {
        "config": config, "question": question, "wall_s": round(time.time() - t0, 1),
        "exceptions": [e.value for e in at.exception], "errors": [e.value for e in at.error],
        "warnings": [w.value for w in at.warning], "subheaders": [h.value for h in at.subheader],
        "code": [c.value for c in at.code], "markdown": [m.value for m in at.markdown],
        "captions": [c.value for c in at.caption], "success": [s.value for s in at.success],
        "metrics": [(m.label, m.value) for m in at.metric],
        "rows": [d.value.to_dict(orient="records") if hasattr(d.value, "to_dict") else str(d.value)
                 for d in at.dataframe],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--errors-only", action="store_true")
    ap.add_argument("--out", help="ghi toàn bộ kết quả ra file JSON")
    ap.add_argument("--_error", choices=sorted(ERRORS), help=argparse.SUPPRESS)
    args = ap.parse_args()
    os.chdir(ROOT)

    if args._error:   # tiến trình con của một ca lỗi
        os.environ.update(ERRORS[args._error])
        print(json.dumps(ask(FULL, CASES[0][2]), ensure_ascii=False, default=str))
        return

    out = {"cases": [], "errors": {}}
    if not args.errors_only:
        for kind, config, question in CASES:
            rec = ask(config, question)
            rec["kind"] = kind
            out["cases"].append(rec)
            print(f"{kind:8} {config[:24]:24} {rec['wall_s']:6.1f}s lỗi={len(rec['errors']) + len(rec['exceptions'])} "
                  f"trả lời={(rec['success'] or ['-'])[0][:80]!r}", flush=True)
    for name in ERRORS:
        p = subprocess.run([sys.executable, __file__, "--_error", name], capture_output=True, text=True,
                           encoding="utf-8", timeout=600)
        rec = json.loads(p.stdout.strip().splitlines()[-1])
        out["errors"][name] = rec
        calls = [m for m in rec["metrics"] if m[0] == "Số lần gọi LLM"]
        print(f"{name:8} báo lỗi: {rec['errors']} | exception: {rec['exceptions']} | gọi LLM: {calls or 0}", flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        print("Đã ghi", args.out)


if __name__ == "__main__":
    main()
