"""Chạy các lượt thí nghiệm trên test2 theo thứ tự ưu tiên của kế hoạch cuối kỳ, tự đổi key Groq khi hết hạn mức ngày.

Chạy từ thư mục DoAn, trên bản checkout sạch có test2 (không sửa gì trong eval/ trong lúc chạy):
    python scripts/run_test2.py                 # hai hàng đợi song song: gpt-oss-20b và gpt-oss-120b
    python scripts/run_test2.py --status        # chỉ in kế hoạch và lượt nào đã xong
    python scripts/run_test2.py --keys <file>   # file key ở chỗ khác (mặc định private/groq_keys.txt)

Mỗi lượt là đúng một lệnh của kế hoạch (mục 5.1):
    python eval/run_eval.py --baseline <module> --model <model> --split test2 --run <k> --interleave
run_eval ghi cache sau từng câu, nên dừng ở đâu thì chạy lại lệnh đó là làm tiếp.
Từ 15/12/2026 lệnh được chạy qua scripts/run_eval_guard.py (cùng tham số, gọi đúng run_eval.py đã khóa): bọc này chỉ
khác khi Neo4j bỏ kết nối 2 lần lúc chạy Cypher của model, xem docstring của nó. Bản ghi nguồn gốc ghi `run_with`.

Key Groq: GROQ_API_KEY trong .env, cộng với các dòng trong file key: "tên=gsk_..." hoặc "gsk_...", bỏ qua dòng trống và
dòng bắt đầu bằng #. Hạn mức của Groq tính theo TÀI KHOẢN, nên các key phải thuộc các tài khoản khác nhau. File key được
đọc lại trước mỗi lần chạy: thêm key không cần khởi động lại. Script không bao giờ in key, chỉ in tên.

Khi run_eval dừng vì hết hạn mức ngày (mã thoát 2), key đó nghỉ REST_HOURS giờ với model đó, rồi chạy lại đúng lệnh với
key kế tiếp. Mọi key đều đang nghỉ thì chờ. Key sai (401) bị bỏ. Sau mỗi lượt kiểm tra (mục 5.3):
- đủ số câu;
- không có llm_error (nếu có thì chạy lại đúng lệnh một lần, vẫn còn thì giữ và ghi lại);
- questions_sha256 khớp split_info.json.
Trước mỗi lần chạy, kiểm tra code pipeline không khác tag freeze-cuoi-ky và eval/ không có thay đổi chưa commit.
Nhật ký: private/test2_runner/ (đã gitignore).

run_eval.py ở tag không ghi commit vào meta, nên nguồn gốc từng file kết quả được ghi riêng vào
results/audit/test2_provenance.json (mã băm SHA-256 của file, commit của bản checkout, commit của tag, kết quả hai
phép kiểm ở trên, lúc ghi). Script tự ghi sau mỗi lượt xong; ghi bù cho mọi file đã có:
    python scripts/run_test2.py --provenance
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "runs"
LOG_DIR = ROOT / "private" / "test2_runner"
FREEZE_TAG = "freeze-cuoi-ky"
RUN_EVAL = "scripts/run_eval_guard.py"   # 15/12: trước đó là "eval/run_eval.py"
FROZEN = ["eval/baselines", "eval/proposed", "eval/pilot_text2cypher.py", "eval/run_eval.py", "eval/llm.py",
          "eval/split_dev_test.py"]
M20, M120 = "openai/gpt-oss-20b", "openai/gpt-oss-120b"
REST_HOURS = 2.0          # key hết hạn mức ngày: nghỉ bấy nhiêu giờ (bucket Groq hồi dần ~8K token/giờ)
MAX_CRASHES = 6           # lỗi không phải hạn mức (Neo4j tắt, mất mạng...) liên tiếp: dừng hàng đợi
CRASH_WAIT_S = 300

# (baseline, model, run): đúng thứ tự mục 5.1 – lượt 1 ưu tiên 1, lượt 1 ưu tiên 2–3, lượt 2–3 ưu tiên 1, lượt 2–3 ưu tiên 2.
P1 = [("b1_zeroshot", M20), ("b2_langchain", M20), ("b1_zeroshot", M120), ("proposed_a", M20), ("proposed", M20)]
P2 = [("proposed_ab", M20), ("proposed_abc", M20), ("proposed", M120)]
P3 = [("proposed_no_a", M20)]
PLAN = ([(b, m, 1) for b, m in P1 + P2 + P3]
        + [(b, m, k) for k in (2, 3) for b, m in P1]
        + [(b, m, k) for k in (2, 3) for b, m in P2])

_print_lock = threading.Lock()


def say(msg, queue="main"):
    line = f"[{datetime.now():%d/%m %H:%M:%S}] [{queue}] {msg}"
    with _print_lock:
        print(line, flush=True)
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with (LOG_DIR / "runner.log").open("a", encoding="utf-8") as f:
            f.write(line + "\n")


def file_name(baseline, model, run):
    return f"{baseline}__{(model or 'none').replace('/', '-').replace(':', '-')}__run{run}.json"


def expected_sha():
    info = json.loads((ROOT / "eval" / "questions" / "split_info.json").read_text(encoding="utf-8"))
    return info["test2"]["sha256"], info["test2"]["n_questions"]


def check_result(baseline, model, run):
    """None nếu file kết quả đạt mục 5.3, ngược lại chuỗi mô tả vấn đề. 'missing' nếu chưa có file."""
    path = RUNS / "test2" / file_name(baseline, model, run)
    if not path.exists():
        return "missing"
    d = json.loads(path.read_text(encoding="utf-8"))
    sha, n = expected_sha()
    meta, res = d["meta"], d["results"]
    problems = []
    if len(res) != n:
        problems.append(f"{len(res)}/{n} câu")
    if meta.get("questions_sha256") != sha:
        problems.append("mã băm câu hỏi không khớp split_info.json")
    errors = sum(r["verdict"] == "llm_error" for r in res)
    if errors:
        problems.append(f"{errors} llm_error")
    return "; ".join(problems) or None


def summary(baseline, model, run):
    d = json.loads((RUNS / "test2" / file_name(baseline, model, run)).read_text(encoding="utf-8"))
    ok = sum(r["verdict"] == "correct" for r in d["results"])
    return f"{ok}/{len(d['results'])} đúng"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip()


_prov_lock = threading.Lock()


def lf_sha256(raw):
    """SHA-256 sau khi đổi CRLF thành LF. Git trên Windows (core.autocrlf) lưu file với LF và lấy ra với CRLF, nên bản
    clone trên Linux/macOS có byte khác máy đã chạy; mã băm này giống nhau trên mọi máy."""
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def provenance():
    """Ghi nguồn gốc mọi file kết quả test2 chưa có bản ghi (hoặc đã đổi nội dung) vào results/audit/."""
    out = ROOT / "results" / "audit" / "test2_provenance.json"
    with _prov_lock:
        data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        head, tag = git("rev-parse", "HEAD"), git("rev-parse", f"{FREEZE_TAG}^{{commit}}")
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", FREEZE_TAG, "HEAD"], cwd=ROOT,
                                  capture_output=True).returncode == 0
        diff = subprocess.run(["git", "diff", "--stat", FREEZE_TAG, "--", *FROZEN], cwd=ROOT, capture_output=True,
                              text=True, encoding="utf-8")
        same = diff.returncode == 0 and not diff.stdout.strip()
        eval_clean = not git("status", "--porcelain", "--", "eval")
        added = 0
        for path in sorted((RUNS / "test2").glob("*.json")):
            if path.name.endswith(".partial.json"):
                continue
            raw = path.read_bytes()
            sha, sha_lf = hashlib.sha256(raw).hexdigest(), lf_sha256(raw)
            old = data.get(path.name) or {}
            if old.get("file_sha256") == sha:   # file không đổi kể từ lúc ghi
                if old.get("file_sha256_lf") != sha_lf:   # bản ghi cũ (trước 12/12 21:00) chưa có mã băm LF
                    old["file_sha256_lf"] = sha_lf
                    added += 1
                continue
            try:
                meta = json.loads(raw)["meta"]
            except ValueError:   # run_eval đang ghi dở file này: lần sau ghi
                continue
            data[path.name] = {
                "file_sha256": sha,
                "file_sha256_lf": sha_lf,
                "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                "checkout_commit": head,
                "freeze_tag_commit": tag,
                "tag_is_ancestor_of_checkout": ancestor,
                "pipeline_same_as_tag": same,
                "eval_clean": eval_clean,
                "started_at": meta.get("started_at"),
                "finished_at": meta.get("finished_at"),
                "questions_sha256": meta.get("questions_sha256"),
                "run_with": RUN_EVAL,
            }
            added += 1
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(dict(sorted(data.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return added


def pipeline_clean():
    """None nếu code pipeline giống tag và eval/ không có thay đổi chưa commit; ngược lại mô tả."""
    diff = subprocess.run(["git", "diff", "--stat", FREEZE_TAG, "--", *FROZEN], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8")
    if diff.returncode != 0:
        return f"không chạy được git diff với tag {FREEZE_TAG}: {diff.stderr.strip()[:200]}"
    if diff.stdout.strip():
        return f"code pipeline khác tag {FREEZE_TAG}:\n{diff.stdout}"
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "eval"], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8").stdout.strip()
    if dirty:
        return f"eval/ có thay đổi chưa commit (kết quả sẽ bị đánh dấu +dirty):\n{dirty}"
    return None


class Keys:
    """Danh sách key (đọc lại từ .env và file key mỗi lần lấy) và thời điểm hết nghỉ của từng (key, model)."""

    def __init__(self, key_file):
        self.key_file = Path(key_file)
        self.rest_until = {}     # (tên, model) -> datetime
        self.invalid = set()     # tên key bị Groq từ chối (401)
        self.lock = threading.Lock()

    def load(self):
        keys, seen = [], set()
        own = dotenv_values(ROOT / ".env").get("GROQ_API_KEY")
        if own:
            keys.append(("bang", own.strip()))
        if self.key_file.exists():
            for i, line in enumerate(self.key_file.read_text(encoding="utf-8-sig").splitlines(), 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                name, _, value = line.rpartition("=") if "=" in line else (f"key{i}", "", line)
                keys.append((name.strip() or f"key{i}", value.strip()))
        out = []
        for name, value in keys:
            if value and value not in seen:
                seen.add(value)
                out.append((name, value))
        return out

    def pick(self, model):
        """(tên, key) dùng được ngay cho model, hoặc (None, thời điểm sớm nhất có key)."""
        with self.lock:
            now, soonest = datetime.now(), None
            for name, value in self.load():
                if name in self.invalid:
                    continue
                until = self.rest_until.get((name, model))
                if until is None or until <= now:
                    return name, value
                soonest = until if soonest is None else min(soonest, until)
            return None, soonest

    def rest(self, name, model, hours=REST_HOURS):
        with self.lock:
            self.rest_until[(name, model)] = datetime.now() + timedelta(hours=hours)

    def drop(self, name):
        with self.lock:
            self.invalid.add(name)


def run_once(baseline, model, run, key, queue):
    """Chạy một lệnh run_eval. Trả về (mã thoát, 60 dòng cuối)."""
    cmd = ([sys.executable, RUN_EVAL, "--baseline", baseline] + (["--model", model] if model else [])
           + ["--split", "test2", "--run", str(run), "--interleave"])
    env = os.environ | {"PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}   # in từng dòng ngay, không đệm
    if key:
        env["GROQ_API_KEY"] = key
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    tail, done = [], 0
    with (LOG_DIR / file_name(baseline, model, run).replace(".json", ".log")).open("a", encoding="utf-8") as log:
        log.write(f"\n===== {datetime.now():%d/%m %H:%M:%S} {' '.join(cmd[1:])}\n")
        p = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace")
        for line in p.stdout:
            log.write(line)
            tail = (tail + [line.rstrip()])[-60:]
            if re.match(r"^[A-Z]{2}-\d{2}-Z?\d+\s", line):   # id câu: LK-11-01, câu zero: LK-12-Z01
                done += 1
                if done % 25 == 0:
                    say(f"{baseline} {model or ''} run{run}: {done} câu đã chấm", queue)
        code = p.wait()
    return code, tail


def run_job(keys, baseline, model, run, queue, retried=False):
    """Chạy một lượt tới khi xong (đổi key, chờ hạn mức). Trả về True nếu có file kết quả."""
    crashes = 0
    while True:
        problem = pipeline_clean()
        if problem:
            say(f"DỪNG: {problem}", queue)
            return False
        name, key = (None, None)
        if model:
            name, key = keys.pick(model)
            if name is None:
                if key is None:
                    say("DỪNG: không có key Groq nào dùng được (.env và file key)", queue)
                    return False
                wait = max(60, (key - datetime.now()).total_seconds())
                say(f"mọi key đang nghỉ với {model}; chờ đến {key:%d/%m %H:%M} (hoặc tới khi thêm key mới)", queue)
                # chờ theo từng phút để nhận key mới thêm vào file
                end = time.time() + wait
                while time.time() < end:
                    time.sleep(60)
                    if keys.pick(model)[0] is not None:
                        break
                continue
        say(f"bắt đầu {baseline} {model or '(không LLM)'} run{run}" + (f" bằng key '{name}'" if name else ""), queue)
        code, tail = run_once(baseline, model, run, key, queue)
        text = "\n".join(tail)
        if code == 0:
            problem = check_result(baseline, model, run)
            if problem and "llm_error" in problem and not retried:
                say(f"{baseline} {model} run{run}: {problem} – chạy lại đúng lệnh một lần", queue)
                return run_job(keys, baseline, model, run, queue, retried=True)
            say(f"XONG {baseline} {model or ''} run{run}: {summary(baseline, model, run)}"
                + (f" | CẦN XEM: {problem}" if problem else ""), queue)
            provenance()
            return True
        if code == 2 and "hạn mức theo ngày" in text:
            keys.rest(name, model)
            say(f"key '{name}' hết hạn mức ngày với {model}, nghỉ {REST_HOURS:g} giờ", queue)
            crashes = 0
            continue
        if code == 2 and ("401" in text or "invalid_api_key" in text.lower() or "AuthenticationError" in text):
            keys.drop(name)
            say(f"key '{name}' bị Groq từ chối (401), bỏ key này", queue)
            continue
        crashes += 1
        last = next((ln for ln in reversed(tail) if ln.strip()), "")
        say(f"lỗi (mã {code}) lần {crashes}/{MAX_CRASHES}: {last[:200]}", queue)
        if crashes >= MAX_CRASHES:
            say(f"DỪNG hàng đợi: {baseline} {model} run{run} lỗi {crashes} lần liên tiếp; xem private/test2_runner/",
                queue)
            return False
        time.sleep(CRASH_WAIT_S)


def usage():
    """In số token tính hạn mức (tổng trừ phần cache) theo ngày và model, từ results/cache/groq_log.jsonl."""
    log = ROOT / "results" / "cache" / "groq_log.jsonl"
    if not log.exists():
        return
    total = {}
    for line in log.open(encoding="utf-8"):
        try:
            r = json.loads(line)
        except ValueError:   # hai tiến trình ghi cùng lúc có thể làm hỏng một dòng
            continue
        u = r.get("usage") or {}
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        key = (r["at"][:10], r["model"])
        calls, tokens = total.get(key, (0, 0))
        total[key] = (calls + 1, tokens + (u.get("total_tokens") or 0) - cached)
    print("\nToken tính hạn mức (B2 gọi qua LangChain nên không có trong log):")
    for (day, model), (calls, tokens) in sorted(total.items()):
        print(f"  {day}  {model:<22} {calls:>5} lần gọi  {tokens:>9,} token")


def worker(keys, jobs, queue):
    for baseline, model, run in jobs:
        if check_result(baseline, model, run) is None:
            continue
        if not run_job(keys, baseline, model, run, queue):
            return
    say("hàng đợi đã chạy hết", queue)


def main():
    ap = argparse.ArgumentParser(description="Chạy các lượt test2 theo mục 5.1, tự đổi key Groq.")
    ap.add_argument("--keys", default=str(ROOT / "private" / "groq_keys.txt"), help="file key Groq")
    ap.add_argument("--status", action="store_true", help="chỉ in trạng thái các lượt")
    ap.add_argument("--provenance", action="store_true",
                    help="chỉ ghi nguồn gốc các file kết quả vào results/audit/test2_provenance.json")
    args = ap.parse_args()

    if args.provenance:
        print(f"Đã ghi {provenance()} bản ghi mới hoặc bổ sung vào results/audit/test2_provenance.json")
        return

    jobs = [("b0_rulebased", None, 1)] + PLAN
    if args.status:
        for b, m, k in jobs:
            st = check_result(b, m, k)
            print(f"{b:<15} {m or '-':<22} run{k}  "
                  + ("xong: " + summary(b, m, k) if st is None else st if st != "missing" else "chưa chạy"))
        names = [n for n, _ in Keys(args.keys).load()]
        print(f"\nKey ({len(names)}): {', '.join(names) or 'không có'}")
        usage()
        return

    problem = pipeline_clean()
    if problem:
        sys.exit(f"Không chạy: {problem}")
    keys = Keys(args.keys)
    say(f"bắt đầu; {len(keys.load())} key: {', '.join(n for n, _ in keys.load())}")
    if check_result("b0_rulebased", None, 1) is not None:
        run_job(keys, "b0_rulebased", None, 1, "b0")
    threads = [threading.Thread(target=worker, args=(keys, [j for j in PLAN if j[1] == m], q))
               for m, q in ((M20, "20b"), (M120, "120b"))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    say("kết thúc")


if __name__ == "__main__":
    main()
