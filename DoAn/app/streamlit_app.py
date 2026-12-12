"""Demo GraphQA – Nhóm 13. Chạy từ thư mục DoAn:  streamlit run app/streamlit_app.py

Dùng lại đúng code đã khóa (tag freeze-cuoi-ky): module build(model) trong eval/baselines/, chạy Cypher bằng
run_eval.run_query (session chỉ đọc, timeout 30 s), câu trả lời bằng proposed/repair_d.answer.
Câu hỏi mẫu lấy từ dev và dev_para, không lấy từ test2. Cần Neo4j đang chạy và GROQ_API_KEY trong DoAn/.env.
"""
import importlib
import json
import os
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))

from neo4j import READ_ACCESS, GraphDatabase  # noqa: E402
from neo4j.exceptions import AuthError, Neo4jError, ServiceUnavailable  # noqa: E402

from pilot_text2cypher import AUTH, URI  # noqa: E402
from proposed import repair_d  # noqa: E402
from run_eval import MAX_ROWS, run_query  # noqa: E402

CONFIGS = {
    "Pipeline đầy đủ A+B+C+D (gpt-oss-20b)": ("proposed", "openai/gpt-oss-20b"),
    "B1 + (A) (gpt-oss-20b)": ("proposed_a", "openai/gpt-oss-20b"),
    "B1 zero-shot (gpt-oss-20b)": ("b1_zeroshot", "openai/gpt-oss-20b"),
    "B3 zero-shot (gpt-oss-120b)": ("b1_zeroshot", "openai/gpt-oss-120b"),
}
SHOW_ROWS = 20
HINTS_HEADER = "Relevant entities in the graph:"
DECISIONS = {
    "changed": "LLM viết lại truy vấn",
    "kept": "LLM xem lại và giữ nguyên (cho rằng đáp án rỗng/0 là đúng)",
    "same_result": "bản viết lại vẫn ra cùng loại kết quả rỗng/0 nên giữ truy vấn cũ",
    "unchanged": "LLM trả lại đúng truy vấn cũ",
    "no_output": "LLM không trả về truy vấn",
}
PROBLEMS = {
    "no_query": "không có truy vấn", "error": "lỗi cú pháp hoặc lỗi khi chạy", "timeout": "quá 30 giây",
    "graph_object": "trả về nguyên node/quan hệ", "empty": "kết quả rỗng (đáng ngờ)", "zero": "kết quả chỉ có 0/null (đáng ngờ)",
}


@st.cache_resource(show_spinner="Đang dựng cấu hình (đọc schema từ Neo4j)…")
def generator(module, model):
    return importlib.import_module(f"baselines.{module}").build(model)


@st.cache_resource
def driver():
    return GraphDatabase.driver(URI, auth=AUTH, notifications_min_severity="OFF")


@st.cache_data
def sample_questions():
    out = []
    for split in ("dev", "dev_para"):
        qs = json.loads((ROOT / "eval" / "questions" / f"{split}.json").read_text(encoding="utf-8"))
        seen = set()
        for q in qs:   # một câu cho mỗi loại
            if q["type"] not in seen:
                seen.add(q["type"])
                out.append(q["question"])
    return out


def check_setup():
    """Danh sách lỗi cấu hình (rỗng nếu ổn): thiếu key Groq, Neo4j không chạy hoặc sai mật khẩu."""
    problems = []
    if not os.environ.get("GROQ_API_KEY"):
        problems.append("Thiếu GROQ_API_KEY: điền key vào DoAn/.env (xem .env.example) rồi chạy lại demo.")
    try:
        driver().verify_connectivity()
    except ServiceUnavailable:
        problems.append(f"Không kết nối được Neo4j ở {URI}: chạy `docker start graphqa-neo4j` rồi bấm Hỏi lại.")
    except AuthError:
        problems.append("Neo4j từ chối đăng nhập: kiểm tra NEO4J_USER / NEO4J_PASSWORD trong DoAn/.env.")
    return problems


def split_extra(extra):
    """prompt_extra = ví dụ của (C) rồi gợi ý thực thể của (B) -> (ví dụ, gợi ý)."""
    extra = (extra or "").strip()
    if HINTS_HEADER in extra:
        examples, hints = extra.split(HINTS_HEADER, 1)
        return examples.strip(), (HINTS_HEADER + hints).strip()
    return extra, ""


st.set_page_config(page_title="GraphQA – Nhóm 13", layout="wide")
st.title("Hỏi đáp trên đồ thị mạng xã hội LDBC SNB")
st.caption("Text-to-Cypher trên Neo4j (LDBC SF0.1: 327.588 node, 1.477.965 cạnh) – IS353, Nhóm 13. "
           "Demo chỉ đọc dữ liệu.")

choice = st.selectbox("Cấu hình", list(CONFIGS))
example = st.selectbox("Câu hỏi mẫu (từ tập dev và dev_para)", [""] + sample_questions())
question = st.text_input("Câu hỏi tiếng Anh", value=example, placeholder="Which city does ... live in?")

if st.button("Hỏi", type="primary") and question.strip():
    setup = check_setup()
    if setup:
        for p in setup:
            st.error(p)
        st.stop()
    module, model = CONFIGS[choice]
    try:
        gen = generator(module, model)
        t0 = time.time()
        cypher = gen(question.strip())
        t_gen = time.time() - t0
    except KeyError as e:
        st.error(f"Thiếu cấu hình: {e}. Kiểm tra GROQ_API_KEY trong DoAn/.env.")
        st.stop()
    except ServiceUnavailable:
        st.error("Neo4j không chạy: `docker start graphqa-neo4j` rồi thử lại.")
        st.stop()
    except Exception as e:   # lỗi Groq (hết hạn mức, mất mạng…)
        st.error(f"Lỗi khi sinh Cypher: {type(e).__name__}: {str(e)[:500]}")
        st.stop()
    info = getattr(gen, "last_info", None) or {}

    # 1. Gợi ý thực thể của (B) và ví dụ của (C)
    examples, hints = split_extra(info.get("prompt_extra"))
    if module.startswith("proposed"):
        st.subheader("1. Thông tin thêm vào prompt")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**(B) Gợi ý thực thể**")
            st.code(hints or "(không tìm thấy thực thể nào trong câu hỏi)", language=None)
        with c2:
            st.markdown(f"**(C) {len(info.get('examples_c') or [])} ví dụ few-shot** "
                        f"({', '.join(info.get('examples_c') or []) or 'không có'})")
            st.code(examples or "(cấu hình này không dùng ví dụ)", language=None)

    # 2. Cypher ban đầu, các quyết định của (D), Cypher cuối
    st.subheader("2. Truy vấn Cypher")
    first = info.get("first_cypher")
    if first is not None and info.get("problems"):
        st.markdown("**Cypher ban đầu** (trước khi (D) sửa)")
        st.code(first or "(không sinh được)", language="cypher")
        steps = [f"lần {i + 1}: {PROBLEMS.get(p, p)} → {DECISIONS.get(d, d)}"
                 for i, (p, d) in enumerate(zip(info.get("problems", []), info.get("decisions", []) + [""] * 3))]
        st.markdown("**(D) tự sửa lỗi:** " + "; ".join(steps))
        if info.get("final_problem"):
            st.warning(f"Truy vấn được chọn vẫn còn: {PROBLEMS.get(info['final_problem'], info['final_problem'])}")
    elif module == "proposed":   # cấu hình duy nhất trong demo có (D)
        st.caption("(D) chạy thử truy vấn: không thấy vấn đề nên không cần sửa.")
    st.markdown("**Cypher cuối**")
    st.code(cypher or "(không sinh được)", language="cypher")

    # 3. Kết quả từ Neo4j
    st.subheader("3. Kết quả từ Neo4j")
    rows, t_query = [], 0.0
    if cypher:
        try:
            t1 = time.time()
            with driver().session(default_access_mode=READ_ACCESS) as s:
                rows = run_query(s, cypher)
            t_query = time.time() - t1
        except Neo4jError as e:
            st.error(f"Truy vấn lỗi khi chạy: {e.code}: {str(e.message).splitlines()[0][:300]}")
        except ServiceUnavailable:
            st.error("Neo4j không chạy: `docker start graphqa-neo4j` rồi thử lại.")
            st.stop()
    more = f" (hiện {SHOW_ROWS} dòng đầu)" if len(rows) > SHOW_ROWS else ""
    st.caption(f"{len(rows) if len(rows) <= MAX_ROWS else f'>{MAX_ROWS}'} dòng{more}")
    if rows:
        st.dataframe([{k: json.dumps(repair_d.plain(v), ensure_ascii=False) if isinstance(v, (dict, list))
                       or hasattr(v, "items") else repair_d.plain(v) for k, v in r.items()} for r in rows[:SHOW_ROWS]],
                     use_container_width=True)

    # 4. Câu trả lời tiếng Anh
    st.subheader("4. Câu trả lời")
    t_ans, answer_calls = 0.0, 0
    try:
        t2 = time.time()
        reply = repair_d.answer(model, question.strip(), rows)
        t_ans = time.time() - t2
        answer_calls = 1 if rows else 0
        st.success(reply)
    except Exception as e:
        st.error(f"Lỗi khi sinh câu trả lời: {type(e).__name__}: {str(e)[:300]}")

    # 5. Thời gian và số lần gọi LLM
    st.subheader("5. Chi phí")
    gen_calls = info.get("llm_calls", 1)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Sinh Cypher (gồm (D))", f"{t_gen:.1f} s")
    m2.metric("Chạy truy vấn", f"{t_query:.2f} s")
    m3.metric("Sinh câu trả lời", f"{t_ans:.1f} s")
    m4.metric("Số lần gọi LLM", gen_calls + answer_calls,
              help=f"{gen_calls} lần sinh/sửa Cypher + {answer_calls} lần sinh câu trả lời")
