"""Bảng kết quả cuối kỳ (kế hoạch cuối kỳ, mục 6): đọc các lượt đã chạy, ghi RESULTS.md và 3 hình.

Chạy:  python eval/summarize_final.py                 # test2 -> results/final/
       python eval/summarize_final.py --split dev     # thử trên dev -> results/final_dev/
       python eval/summarize_final.py --export-e4     # thêm: xuất câu sai của B1, B3, đầy đủ ra e4_cau_sai.csv

Không gọi API, không cần Neo4j. Chỉ đọc:
- results/runs/<split>/*.json, bỏ oracle và file .partial.json;
- <thư mục ra>/misrepair_*.json (do eval/audit/misrepair.py ghi) cho tỉ lệ sửa nhầm ở T2;
- <thư mục ra>/e4_cau_sai.csv (cột nhan_tay: nhãn nguyên nhân lỗi; ở test2 do LLM (Claude) gán, không có người
  duyệt lại) cho bảng E4.

Bảng: T1 EX trên câu thường · T2 câu rỗng/0 và sửa nhầm · T3 chi phí · T4 bậc thang (E2) · T5 McNemar ·
T6 E3 (120b) · T7 phân bố nhãn · T8 test cũ so với test2 (chỉ khi --split test2) · E4 nếu đã gán nhãn.
EX của một cấu hình = trung bình qua các lượt ± độ lệch chuẩn mẫu (ghi số lượt). McNemar: đúng/sai mỗi câu = đúng ở
đa số lượt (số lượt đúng > nửa số lượt); p chính xác hai phía = min(1, 2·Σ_{i≤min(b,c)} C(b+c, i) / 2^(b+c)).
"""
import argparse
import csv
import hashlib
import json
import math
import statistics
import subprocess
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "results" / "runs"
QDIR = ROOT / "eval" / "questions"
TYPES = ["lookup", "aggregation", "multi_hop", "path", "temporal"]
VERDICTS = ["correct", "wrong_result", "empty_result", "execution_error", "timeout", "no_cypher", "llm_error"]
M20, M120 = "openai/gpt-oss-20b", "openai/gpt-oss-120b"
FREEZE_TAG = "freeze-cuoi-ky"

# (tên hiển thị, baseline, model, nhóm, có (D)). Thứ tự = thứ tự trong bảng. Cấu hình lạ được thêm vào cuối.
CONFIGS = [
    ("B0 rule-based", "b0_rulebased", "none", "baseline", False),
    ("B1 zero-shot (20b)", "b1_zeroshot", M20, "baseline", False),
    ("B2 LangChain (20b)", "b2_langchain", M20, "baseline", False),
    ("B3 zero-shot (120b)", "b1_zeroshot", M120, "baseline", False),
    ("B1 + (A) (20b)", "proposed_a", M20, "proposed", False),
    ("A + B (20b)", "proposed_ab", M20, "proposed", False),
    ("A + B + C (20b)", "proposed_abc", M20, "proposed", False),
    ("Đầy đủ A+B+C+D (20b)", "proposed", M20, "proposed", True),
    ("B + C + D, không A (20b)", "proposed_no_a", M20, "proposed", True),
    ("Đầy đủ A+B+C+D (120b)", "proposed", M120, "proposed", True),
    ("A + D (20b, chỉ dev)", "proposed_ad", M20, "proposed", True),
    ("A + B + D (20b, chỉ dev)", "proposed_abd", M20, "proposed", True),
    ("Proposed v0 (20b, giữa kỳ)", "proposed_v0", M20, "proposed", True),
]
LADDER = ["B1 zero-shot (20b)", "B1 + (A) (20b)", "A + B (20b)", "A + B + C (20b)", "Đầy đủ A+B+C+D (20b)"]
LADDER_SHORT = ["B1", "+ (A)", "+ (B)", "+ (C)", "+ (D)"]
MCNEMAR_PAIRS = [
    ("Đầy đủ A+B+C+D (20b)", "B1 zero-shot (20b)"),
    ("Đầy đủ A+B+C+D (20b)", "B1 + (A) (20b)"),
    ("Đầy đủ A+B+C+D (20b)", "B3 zero-shot (120b)"),
    ("B1 + (A) (20b)", "B1 zero-shot (20b)"),
    ("A + B (20b)", "B1 + (A) (20b)"),
    ("A + B + C (20b)", "A + B (20b)"),
    ("Đầy đủ A+B+C+D (20b)", "A + B + C (20b)"),
    ("Đầy đủ A+B+C+D (20b)", "B + C + D, không A (20b)"),
    ("Đầy đủ A+B+C+D (120b)", "B3 zero-shot (120b)"),
]
E4_CONFIGS = ["B1 zero-shot (20b)", "B3 zero-shot (120b)", "Đầy đủ A+B+C+D (20b)"]
E4_LABELS = ["model_sai", "mo_ho", "gold_sai", "cham_qua_chat", "be_mat"]

# Màu (dataviz, bảng tham chiếu, đã chạy validate_palette.js): baseline = cam, đề xuất = xanh;
# bậc thang = dải xanh một sắc độ nhạt -> đậm (ordinal). Chữ dùng màu chữ, không dùng màu chuỗi.
GROUP_COLORS = {"baseline": "#f47230", "proposed": "#257de0"}
LADDER_COLORS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#bdbdbd"


# ---------- đọc dữ liệu ----------

def load_runs(split):
    """{tên hiển thị: {lượt: dữ liệu}} của mọi lượt đã chạy xong (bỏ oracle, bỏ .partial.json)."""
    known = {(b, m): name for name, b, m, _, _ in CONFIGS}
    runs = {}
    for f in sorted((RUNS_DIR / split).glob("*.json")):
        if f.name.endswith(".partial.json"):
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        meta = data["meta"]
        if meta["baseline"] == "oracle":
            continue
        name = known.get((meta["baseline"], meta["model"]), f"{meta['baseline']} ({meta['model']})")
        data["file"] = f.relative_to(ROOT).as_posix()
        runs.setdefault(name, {})[meta["run"]] = data
    order = [c[0] for c in CONFIGS]
    return dict(sorted(runs.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)))


def group_of(name):
    return next((g for n, _, _, g, _ in CONFIGS if n == name), "proposed")


def has_d(name):
    return next((d for n, _, _, _, d in CONFIGS if n == name), False)


def regular(results):
    return [r for r in results if r.get("subset") != "zero"]


def zero(results):
    return [r for r in results if r.get("subset") == "zero"]


def ex(results, t=None):
    rs = [r for r in results if t is None or r["type"] == t]
    return 100 * sum(r["verdict"] == "correct" for r in rs) / len(rs) if rs else None


def vi(x, digits=1):
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{digits}f}".replace(".", ",")


def cell(values):
    values = [v for v in values if v is not None]
    if not values:
        return "–"
    if len(values) == 1:
        return vi(values[0])
    return f"{vi(statistics.mean(values))} ± {vi(statistics.stdev(values))}"


def mean_or_none(values):
    values = [v for v in values if v is not None]
    return statistics.mean(values) if values else None


def rel(path):
    """Đường dẫn tương đối so với DoAn/ nếu được, không thì đường dẫn đầy đủ (thư mục ra ở ngoài repo)."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def majority(runs_of_config, subset_filter=regular):
    """{id: đúng ở đa số lượt} trên các câu qua subset_filter."""
    votes = {}
    for data in runs_of_config.values():
        for r in subset_filter(data["results"]):
            votes.setdefault(r["id"], []).append(r["verdict"] == "correct")
    return {qid: sum(v) > len(v) / 2 for qid, v in votes.items()}


def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


# ---------- các bảng ----------

def same_file(raw, rec):
    """File khớp bản ghi nguồn gốc: khớp mã băm thô, hoặc khớp mã băm sau khi đổi CRLF thành LF (Git trên Windows đổi
    kiểu xuống dòng khi commit và checkout, nên bản clone trên Linux/macOS có byte khác máy đã chạy)."""
    return (hashlib.sha256(raw).hexdigest() == rec.get("file_sha256")
            or hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == rec.get("file_sha256_lf"))


def provenance_line(split, runs):
    """Đối chiếu từng file kết quả với results/audit/<split>_provenance.json (do scripts/run_test2.py ghi)."""
    path = ROOT / "results" / "audit" / f"{split}_provenance.json"
    note = "`run_eval.py` ở tag không ghi commit vào `meta`"
    if not path.exists():
        return f"- Nguồn gốc lượt chạy: {note}; không có `{path.relative_to(ROOT).as_posix()}`."
    prov = json.loads(path.read_text(encoding="utf-8"))
    files = [ROOT / d["file"] for rs in runs.values() for d in rs.values()]
    missing, changed, bad, checkouts = [], [], [], Counter()
    for f in files:
        rec = prov.get(f.name)
        if rec is None:
            missing.append(f.name)
        elif not same_file(f.read_bytes(), rec):
            changed.append(f.name)
        else:
            checkouts[rec["checkout_commit"][:7]] += 1
            if not (rec["pipeline_same_as_tag"] and rec["eval_clean"] and rec["tag_is_ancestor_of_checkout"]):
                bad.append(f.name)
    ok = sum(checkouts.values())
    text = (f"- Nguồn gốc lượt chạy ({note}; xem `{path.relative_to(ROOT).as_posix()}`): {ok}/{len(files)} file "
            f"khớp mã băm với bản ghi, chạy từ commit {', '.join(f'`{c}` ({n})' for c, n in checkouts.items()) or '–'}"
            + ("; code pipeline giống tag và `eval/` sạch ở mọi file này" if ok and not bad else ""))
    if bad:
        text += f"; **code khác tag hoặc eval/ không sạch**: {', '.join(bad)}"
    if missing:
        text += f"; **chưa có bản ghi**: {', '.join(missing)}"
    if changed:
        text += f"; **file khác bản ghi**: {', '.join(changed)}"
    return text


def header(split, runs, out):
    lines = [f"# Kết quả cuối kỳ – tập `{split}`", "",
             "Sinh tự động bởi `eval/summarize_final.py` từ các file trong "
             f"`results/runs/{split}/`; không sửa tay. Số liệu chỉ lấy từ các file đó.", ""]
    hashes = Counter(d["meta"].get("questions_sha256") for rs in runs.values() for d in rs.values())
    info = json.loads((QDIR / "split_info.json").read_text(encoding="utf-8"))
    expected = (info.get(split) or {}).get("sha256") if split != "test" else info.get("test_sha256")
    tag_commit = git("rev-parse", f"{FREEZE_TAG}^{{commit}}")
    models = sorted({d["meta"]["model"] for rs in runs.values() for d in rs.values()})
    lines += ["## Thông tin chung", "",
              f"- Mã băm câu hỏi trong các lượt: {', '.join(f'`{h}` ({n} lượt)' for h, n in hashes.items())}"
              + (f"; `split_info.json`: `{expected}` → {'khớp' if set(hashes) == {expected} else '**KHÔNG KHỚP**'}"
                 if expected else ""),
              f"- Tag `{FREEZE_TAG}`: commit `{tag_commit or '?'}`",
              provenance_line(split, runs),
              f"- Model: {', '.join(f'`{m}`' for m in models)}",
              "- Temperature 0, timeout 30 s, Neo4j chỉ đọc (xem `meta` của từng file).", ""]
    pk = Counter(json.dumps(d["meta"].get("packages") or {}, sort_keys=True) for rs in runs.values()
                 for d in rs.values())
    lines += ["Phiên bản thư viện ghi trong các lượt:", ""]
    for p, n in pk.most_common():
        lines.append(f"- {n} lượt: " + ", ".join(f"{k} {v}" for k, v in json.loads(p).items()))
    lines += ["", "<details><summary>Ngày chạy của từng lượt</summary>", "",
              "| Cấu hình | Lượt | File | Gọi LLM từ | đến | Số câu |", "|---|---|---|---|---|---|"]
    for name, rs in runs.items():
        for k, d in sorted(rs.items()):
            m = d["meta"]
            lines.append(f"| {name} | {k} | `{Path(d['file']).name}` | {(m.get('llm_first_call_at') or '–')[:16]} | "
                         f"{(m.get('llm_last_call_at') or '–')[:16]} | {len(d['results'])} |")
    lines += ["", "</details>", ""]
    return lines


def t1(runs, n_reg_by_type, n_reg):
    lines = ["## T1 – EX trên câu thường (%)", "",
             f"Câu thường = mọi câu trừ subset `zero` ({n_reg} câu). Ô = trung bình ± độ lệch chuẩn qua các lượt.", "",
             "| Cấu hình | " + " | ".join(f"{t} ({n_reg_by_type[t]})" for t in TYPES) + f" | **Tổng ({n_reg})** | Lượt |",
             "|---|" + "---|" * (len(TYPES) + 2)]
    for name, rs in runs.items():
        per = [cell([ex(regular(d["results"]), t) for d in rs.values()]) for t in TYPES]
        tot = cell([ex(regular(d["results"])) for d in rs.values()])
        lines.append(f"| {name} | " + " | ".join(per) + f" | **{tot}** | {len(rs)} |")
    return lines + [""]


def load_misrepair(out_dir, split):
    """{tên cấu hình: {lượt: summary theo nhóm}} từ các file misrepair_*.json."""
    known = {(b, m): name for name, b, m, _, _ in CONFIGS}
    found = {}
    for f in sorted(out_dir.glob("misrepair_*.json")):
        for path, entry in json.loads(f.read_text(encoding="utf-8")).items():
            m = entry["meta"]
            if m.get("split") != split:
                continue
            name = known.get((m["baseline"], m["model"]), f"{m['baseline']} ({m['model']})")
            found.setdefault(name, {})[m["run"]] = entry["summary"]
    return found


def t2(runs, misrepair, n_zero):
    lines = ["## T2 – Câu có đáp án rỗng/0 và tỉ lệ sửa nhầm của (D)", ""]
    if not n_zero:
        return lines + ["Tập này không có câu subset `zero`.", ""]
    lines += [f"EX trên {n_zero} câu subset `zero` (%). Tỉ lệ sửa nhầm = số câu (D) làm hỏng / số câu có Cypher ban đầu "
              "đúng (eval/audit/misrepair.py); \"được cứu\" = sai thành đúng. Cột sửa nhầm và được cứu cộng qua các lượt.",
              "", "| Cấu hình | EX câu zero | Lượt | Sửa nhầm (zero) | Sửa nhầm (mọi câu) | Được cứu (mọi câu) |",
              "|---|---|---|---|---|---|"]
    for name, rs in runs.items():
        ez = cell([ex(zero(d["results"])) for d in rs.values()])
        if not has_d(name):
            mz = ma = rescued = "– (không có D)"
        elif name not in misrepair:
            mz = ma = rescued = "chưa chạy misrepair.py"
        else:
            def agg(key):
                ss = [s[key] for s in misrepair[name].values() if key in s]
                broken = sum(len(s["broken"]) for s in ss)
                base = sum(s["first_correct"] for s in ss)
                return f"{broken}/{base}" + (f" = {vi(100 * broken / base)}%" if base else ""), ss
            mz, _ = agg("zero")
            ma, ss = agg("tất cả")
            rescued = str(sum(len(s["rescued"]) for s in ss))
            mz += f" ({len(misrepair[name])} lượt)"
        lines.append(f"| {name} | {ez} | {len(rs)} | {mz} | {ma} | {rescued} |")
    return lines + [""]


def t3(runs):
    lines = ["## T3 – Chi phí", "",
             "Độ trễ = thời gian sinh Cypher mỗi câu (`seconds`, gồm cả vòng sửa của (D) và thời gian chờ giới hạn "
             "theo phút của Groq khi bị 429), trên mọi câu và mọi lượt. Số lần gọi LLM lấy từ `info.llm_calls`; B1, B3 "
             "và B2 gọi đúng 1 lần mỗi câu (B2 chỉ gọi chuỗi sinh Cypher của GraphCypherQAChain), B0 không gọi.", "",
             "| Cấu hình | Độ trễ TB (s) | Trung vị (s) | Gọi LLM TB/câu | Số câu × lượt |", "|---|---|---|---|---|"]
    for name, rs in runs.items():
        res = [r for d in rs.values() for r in d["results"]]
        secs = [r["seconds"] for r in res if isinstance(r.get("seconds"), (int, float))]
        calls = [(r.get("info") or {}).get("llm_calls") for r in res]
        if any(c is not None for c in calls):
            c = vi(statistics.mean(c for c in calls if c is not None), 2)
        else:
            c = "0" if name.startswith("B0") else "1"
        lines.append(f"| {name} | {vi(statistics.mean(secs)) if secs else '–'} | "
                     f"{vi(statistics.median(secs)) if secs else '–'} | {c} | {len(res)} |")
    return lines + [""]


def ladder_values(runs):
    """{bước: {loại|'Tổng': EX trung bình trên các lượt chung}} hoặc None nếu thiếu cấu hình."""
    if any(n not in runs for n in LADDER):
        return None, []
    common = sorted(set.intersection(*(set(runs[n]) for n in LADDER)))
    if not common:
        return None, []
    vals = {}
    for n in LADDER:
        vals[n] = {t: mean_or_none([ex(regular(runs[n][k]["results"]), t) for k in common]) for t in TYPES}
        vals[n]["Tổng"] = mean_or_none([ex(regular(runs[n][k]["results"])) for k in common])
    return vals, common


def t4(runs):
    lines = ["## T4 – Bậc thang (E2): thêm từng thành phần trên gpt-oss-20b (%)", ""]
    vals, common = ladder_values(runs)
    if vals is None:
        missing = [n for n in LADDER if n not in runs]
        return lines + [f"Chưa đủ lượt chung cho mọi bậc (thiếu: {', '.join(missing) or 'lượt chung'}).", ""]
    lines += [f"EX trên câu thường, trung bình trên các lượt có ở mọi bậc (lượt {', '.join(map(str, common))}). "
              "Trong ngoặc: mức tăng so với bậc trước (điểm %).", "",
              "| Bậc | " + " | ".join(TYPES) + " | **Tổng** |", "|---|" + "---|" * (len(TYPES) + 1)]
    prev = None
    for short, n in zip(LADDER_SHORT, LADDER):
        row = []
        for t in TYPES + ["Tổng"]:
            v = vals[n][t]
            d = "" if prev is None else f" ({'+' if v - vals[prev][t] >= 0 else ''}{vi(v - vals[prev][t])})"
            row.append(f"{vi(v)}{d}")
        lines.append(f"| {short} ({n}) | " + " | ".join(row[:-1]) + f" | **{row[-1]}** |")
        prev = n
    return lines + [""]


def t5(runs):
    lines = ["## T5 – Kiểm định McNemar (câu thường)", "",
             "Mỗi câu tính là đúng nếu đúng ở đa số lượt của cấu hình đó. b = câu chỉ cấu hình thứ nhất đúng, c = câu "
             "chỉ cấu hình thứ hai đúng. \"Có ý nghĩa\" khi p < 0,05; còn lại ghi \"chưa đủ bằng chứng\".", "",
             "| So sánh | Số câu | Cả hai đúng | b | c | Cả hai sai | Chênh EX (điểm %) | p | Kết luận |",
             "|---|---|---|---|---|---|---|---|---|"]
    for a, b in MCNEMAR_PAIRS:
        if a not in runs or b not in runs:
            lines.append(f"| {a} vs {b} | – | – | – | – | – | – | – | chưa chạy |")
            continue
        ma, mb = majority(runs[a]), majority(runs[b])
        ids = sorted(set(ma) & set(mb))
        both = sum(ma[i] and mb[i] for i in ids)
        only_a = sum(ma[i] and not mb[i] for i in ids)
        only_b = sum(mb[i] and not ma[i] for i in ids)
        none_ = len(ids) - both - only_a - only_b
        p = mcnemar_p(only_a, only_b)
        diff = 100 * (only_a - only_b) / len(ids)
        verdict = "có ý nghĩa" if p < 0.05 else "chưa đủ bằng chứng"
        p_text = "< 0,0001" if p < 0.0001 else vi(p, 4)
        lines.append(f"| {a} vs {b} | {len(ids)} | {both} | {only_a} | {only_b} | {none_} | "
                     f"{'+' if diff >= 0 else ''}{vi(diff)} | {p_text} | {verdict} |")
    return lines + [""]


def t6(runs, n_reg):
    names = ["B3 zero-shot (120b)", "Đầy đủ A+B+C+D (120b)", "B1 zero-shot (20b)", "Đầy đủ A+B+C+D (20b)"]
    lines = ["## T6 – E3: pipeline trên model mạnh (gpt-oss-120b), câu thường (%)", "",
             "| Cấu hình | " + " | ".join(TYPES) + f" | **Tổng ({n_reg})** | Lượt |", "|---|" + "---|" * (len(TYPES) + 2)]
    for n in names:
        if n not in runs:
            lines.append(f"| {n} | " + " | ".join("–" for _ in TYPES) + " | – | chưa chạy |")
            continue
        rs = runs[n]
        lines.append(f"| {n} | " + " | ".join(cell([ex(regular(d['results']), t) for d in rs.values()]) for t in TYPES)
                     + f" | **{cell([ex(regular(d['results'])) for d in rs.values()])}** | {len(rs)} |")
    if all(n in runs for n in names[:2]):
        a = {t: mean_or_none([ex(regular(d["results"]), t) for d in runs[names[1]].values()]) for t in TYPES + [None]}
        b = {t: mean_or_none([ex(regular(d["results"]), t) for d in runs[names[0]].values()]) for t in TYPES + [None]}
        lines.append("| Chênh (đầy đủ 120b − B3) | " + " | ".join(vi(a[t] - b[t]) for t in TYPES)
                     + f" | **{vi(a[None] - b[None])}** | |")
    return lines + [""]


def t7(runs):
    lines = ["## T7 – Phân bố nhãn (lượt 1, mọi câu)", "",
             "| Cấu hình | " + " | ".join(VERDICTS) + " | Số câu |", "|---|" + "---|" * (len(VERDICTS) + 1)]
    for name, rs in runs.items():
        d = rs.get(1) or rs[min(rs)]
        cnt = Counter(r["verdict"] for r in d["results"])
        lines.append(f"| {name}{'' if 1 in rs else f' (lượt {min(rs)})'} | "
                     + " | ".join(str(cnt[v]) for v in VERDICTS) + f" | {len(d['results'])} |")
    return lines + [""]


def t8(runs):
    old = load_runs("test")
    lines = ["## T8 – Chẩn đoán: test cũ (giữa kỳ) so với test2 (%)", "",
             "Test cũ không còn độc lập nên chỉ dùng để chẩn đoán độ khó, không dùng để kết luận. EX trên toàn bộ "
             "150 câu test cũ và 150 câu thường của test2.", "",
             "| Cấu hình | Test cũ | Lượt | test2 | Lượt |", "|---|---|---|---|---|"]
    for n in ["B1 zero-shot (20b)", "B3 zero-shot (120b)", "B2 LangChain (20b)", "B0 rule-based"]:
        o = old.get(n, {})
        t = runs.get(n, {})
        lines.append(f"| {n} | {cell([ex(d['results']) for d in o.values()])} | {len(o) or '–'} | "
                     f"{cell([ex(regular(d['results'])) for d in t.values()])} | {len(t) or '–'} |")
    return lines + [""]


# ---------- E4 ----------

def export_e4(runs, out_dir):
    """Ghi e4_cau_sai.csv: mỗi dòng = (cấu hình, câu sai ở đa số lượt). Giữ nhãn đã gán nếu file đã có."""
    path = out_dir / "e4_cau_sai.csv"
    kept = {}
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                kept[(row["cau_hinh"], row["id"])] = (row.get("nhan_tay", ""), row.get("ghi_chu", ""))
    rows = []
    for name in E4_CONFIGS:
        if name not in runs:
            continue
        maj = majority(runs[name], subset_filter=lambda rs: rs)
        first = runs[name][min(runs[name])]["results"]
        for r in first:
            if maj.get(r["id"]):
                continue
            label, note = kept.get((name, r["id"]), ("", ""))
            rows.append({"cau_hinh": name, "id": r["id"], "type": r["type"], "subset": r.get("subset", ""),
                         "question": r["question"], "gold": r["gold"], "cypher_luot_dau": r["cypher"],
                         "nhan_tu_dong": r["verdict"], "nhan_tay": label, "ghi_chu": note})
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["cau_hinh", "id"])
        w.writeheader()
        w.writerows(rows)
    print(f"Đã ghi {rel(path)} ({len(rows)} dòng; nhãn: {', '.join(E4_LABELS)})")


def e4_table(out_dir):
    path = out_dir / "e4_cau_sai.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    labelled = [r for r in rows if r.get("nhan_tay")]
    lines = ["## E4 – Nguyên nhân lỗi (nhãn do LLM gán)", "",
             f"Từ `{rel(path)}`: {len(labelled)}/{len(rows)} dòng đã gán nhãn. Mỗi dòng là "
             "một câu sai (ở đa số lượt) của một cấu hình. Nhãn do một LLM (Claude) gán theo định nghĩa nhãn của "
             "nhóm (T57), không phải do người gán tay và không có người duyệt lại, nên bảng chỉ dùng để mô tả xu "
             "hướng: `be_mat` = logic đúng nhưng viết sai giá trị (dấu `_`, tách họ tên); `model_sai` = sai logic "
             "hoặc cú pháp truy vấn; `mo_ho` = câu hỏi có hơn một cách hiểu; `gold_sai` = Cypher gold sai; "
             "`cham_qua_chat` = đúng ý nhưng bị chấm sai vì cách trình bày. Câu có nhiều lỗi lấy một nhãn theo "
             "thứ tự `gold_sai` > `mo_ho` > `cham_qua_chat` > `be_mat` > `model_sai`; khi các lượt sai theo kiểu "
             "khác nhau, nhãn theo lỗi có ở đa số lượt (cột `ghi_chu` ghi rõ, ví dụ \"2/3 lượt\").", ""]
    if not labelled:
        return lines + ["Chưa gán nhãn.", ""]
    configs = [c for c in E4_CONFIGS if any(r["cau_hinh"] == c for r in rows)]
    lines += ["| Nhãn | " + " | ".join(configs) + " |", "|---|" + "---|" * len(configs)]
    for lab in E4_LABELS + sorted({r["nhan_tay"] for r in labelled} - set(E4_LABELS)):
        lines.append(f"| `{lab}` | " + " | ".join(
            str(sum(r["cau_hinh"] == c and r["nhan_tay"] == lab for r in rows)) for c in configs) + " |")
    lines.append("| (chưa gán) | " + " | ".join(
        str(sum(r["cau_hinh"] == c and not r["nhan_tay"] for r in rows)) for c in configs) + " |")
    return lines + [""]


# ---------- hình ----------

def style(ax):
    ax.set_facecolor("white")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_total(runs, split, out_dir):
    names = list(runs)
    means = [mean_or_none([ex(regular(d["results"])) for d in runs[n].values()]) for n in names]
    sds = [statistics.stdev([ex(regular(d["results"])) for d in runs[n].values()]) if len(runs[n]) > 1 else 0
           for n in names]
    fig, ax = plt.subplots(figsize=(8.5, 0.42 * len(names) + 1.4), dpi=150)
    style(ax)
    ax.grid(axis="y", visible=False)
    y = list(range(len(names)))[::-1]
    ax.barh(y, means, height=0.62, color=[GROUP_COLORS[group_of(n)] for n in names], edgecolor="white", linewidth=2)
    for yi, m, s in zip(y, means, sds):   # thanh lỗi chỉ khi có >= 2 lượt
        if s:
            ax.errorbar(m, yi, xerr=s, ecolor=INK2, elinewidth=1, capsize=3, fmt="none")
    for yi, m, s, n in zip(y, means, sds, names):
        ax.text(m + s + 1, yi, f"{vi(m)}%" + (f" ± {vi(s)}" if s else "") + f"  ({len(runs[n])} lượt)",
                va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_yticks(y, names, color=INK, fontsize=9)
    ax.set_xlim(0, 118)
    ax.set_xlabel("EX trên câu thường (%)", color=INK2, fontsize=9)
    ax.set_title(f"EX tổng của các cấu hình – tập {split}", color=INK, fontsize=11, loc="left")
    handles = [plt.Rectangle((0, 0), 1, 1, color=GROUP_COLORS[g]) for g in ("baseline", "proposed")]
    ax.legend(handles, ["Baseline", "Đề xuất (A–D)"], frameon=False, fontsize=8.5, ncols=2, loc="lower right",
              bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    fig.savefig(out_dir / "ex_total.png")
    plt.close(fig)


def fig_ladder(runs, split, out_dir):
    vals, common = ladder_values(runs)
    if vals is None:
        return False
    cats = TYPES + ["Tổng"]
    fig, ax = plt.subplots(figsize=(9, 4), dpi=150)
    style(ax)
    ax.grid(axis="x", visible=False)
    w = 0.16
    for i, (n, short) in enumerate(zip(LADDER, LADDER_SHORT)):
        xs = [j + (i - 2) * w for j in range(len(cats))]
        ax.bar(xs, [vals[n][c] for c in cats], width=w, color=LADDER_COLORS[i], edgecolor="white", linewidth=1.5,
               label=f"{short}" if i == 0 else f"{short} (tích lũy)")
    for j, c in enumerate(cats):   # nhãn trực tiếp chọn lọc: chỉ ghi bậc đầu và bậc cuối
        for i in (0, len(LADDER) - 1):
            v = vals[LADDER[i]][c]
            ax.text(j + (i - 2) * w, v + 1.2, vi(v, 0), ha="center", va="bottom", fontsize=7, color=INK2)
    ax.set_xticks(range(len(cats)), cats, color=INK, fontsize=9)
    ax.set_ylim(0, 110)
    ax.set_ylabel("EX trên câu thường (%)", color=INK2, fontsize=9)
    ax.set_title(f"Bậc thang thêm thành phần trên gpt-oss-20b – tập {split} (lượt {', '.join(map(str, common))})",
                 color=INK, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8, ncols=5, loc="upper left")
    fig.tight_layout()
    fig.savefig(out_dir / "ladder.png")
    plt.close(fig)
    return True


def fig_latency(runs, split, out_dir):
    pts = []
    for n, rs in runs.items():
        secs = [r["seconds"] for d in rs.values() for r in d["results"] if isinstance(r.get("seconds"), (int, float))]
        if n.startswith("B0") or not secs:
            continue
        pts.append((n, statistics.median(secs), mean_or_none([ex(regular(d["results"])) for d in rs.values()])))
    if not pts:
        return False
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
    style(ax)
    ax.set_xlim(0, max(x for _, x, _ in pts) * 1.35 + 0.5)
    ax.set_ylim(0, 105)
    for n, x, y in pts:
        ax.scatter([x], [y], s=60, color=GROUP_COLORS[group_of(n)], edgecolor="white", linewidth=2, zorder=3)
    # nhãn trực tiếp, né nhau: thử lần lượt vài vị trí quanh điểm, lấy vị trí đầu tiên không đè nhãn đã đặt
    fig.canvas.draw()
    renderer, placed = fig.canvas.get_renderer(), []
    offsets = [(6, 3, "left"), (6, -11, "left"), (-6, 3, "right"), (-6, -11, "right"), (6, 12, "left"),
               (6, -20, "left"), (-6, 12, "right"), (-6, -20, "right")]
    for n, x, y in sorted(pts, key=lambda p: -p[2]):
        for dx, dy, ha in offsets:
            t = ax.annotate(n, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7.5, color=INK, ha=ha)
            box = t.get_window_extent(renderer).expanded(1.04, 1.1)
            if not any(box.overlaps(b) for b in placed):
                placed.append(box)
                break
            t.remove()
        else:
            placed.append(ax.annotate(n, (x, y), xytext=(6, 3), textcoords="offset points", fontsize=7.5,
                                      color=INK).get_window_extent(renderer))
    ax.set_xlabel("Độ trễ trung vị mỗi câu (s)", color=INK2, fontsize=9)
    ax.set_ylabel("EX trên câu thường (%)", color=INK2, fontsize=9)
    ax.set_title(f"Độ trễ so với EX – tập {split}", color=INK, fontsize=11, loc="left")
    handles = [plt.Line2D([], [], marker="o", linestyle="", color=GROUP_COLORS[g], markersize=7)
               for g in ("baseline", "proposed")]
    ax.legend(handles, ["Baseline", "Đề xuất (A–D)"], frameon=False, fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(out_dir / "latency_vs_ex.png")
    plt.close(fig)
    return True


def main():
    ap = argparse.ArgumentParser(description="Bảng kết quả cuối kỳ từ results/runs/<split>/.")
    ap.add_argument("--split", default="test2", choices=["test2", "dev", "dev_zero", "dev_para", "test"])
    ap.add_argument("--out", default=None, help="thư mục ra (mặc định results/final cho test2, results/final_<split>)")
    ap.add_argument("--export-e4", action="store_true", help="xuất câu sai của B1, B3, đầy đủ ra e4_cau_sai.csv")
    args = ap.parse_args()
    out_dir = Path(args.out) if args.out else ROOT / "results" / ("final" if args.split == "test2" else
                                                                  f"final_{args.split}")
    out_dir.mkdir(parents=True, exist_ok=True)
    runs = load_runs(args.split)
    if not runs:
        raise SystemExit(f"Chưa có lượt nào trong results/runs/{args.split}/")
    questions = json.loads((QDIR / f"{args.split}.json").read_text(encoding="utf-8"))
    reg = regular(questions)
    n_reg_by_type = Counter(q["type"] for q in reg)
    n_zero = len(zero(questions))

    if args.export_e4:
        export_e4(runs, out_dir)

    lines = header(args.split, runs, out_dir)
    lines += t1(runs, n_reg_by_type, len(reg))
    lines += t2(runs, load_misrepair(out_dir, args.split), n_zero)
    lines += t3(runs)
    lines += t4(runs)
    lines += t5(runs)
    lines += t6(runs, len(reg))
    lines += t7(runs)
    if args.split == "test2":
        lines += t8(runs)
    lines += e4_table(out_dir)

    fig_total(runs, args.split, out_dir)
    figs = ["ex_total.png"]
    if fig_ladder(runs, args.split, out_dir):
        figs.append("ladder.png")
    if fig_latency(runs, args.split, out_dir):
        figs.append("latency_vs_ex.png")
    lines += ["## Hình", ""] + [f"![{f}]({f})" for f in figs] + [""]
    (out_dir / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Đã ghi {rel(out_dir / 'RESULTS.md')} và {len(figs)} hình; "
          f"{len(runs)} cấu hình, {sum(len(r) for r in runs.values())} lượt.")


if __name__ == "__main__":
    main()
