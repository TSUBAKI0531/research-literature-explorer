"""Local literature browser. Uploaded text is rendered as plain text."""
import hashlib
from datetime import date
from calendar import monthrange
from itertools import groupby
import streamlit as st
from src.core import parse_index, filter_papers, matching, first, export_csv

st.set_page_config(page_title="Research Literature Explorer", page_icon="📚", layout="wide")
s = st.session_state


def clear_filters():
    s.update(f_q="", f_t=None, f_j=None, f_c=False, f_a=None, f_b=None)
    reset_pages()


def reset_pages():
    for key in ("list_page", "day_page"):
        s[key] = 1


def toggle(pmid):
    s.selected.symmetric_difference_update({pmid})


def page(items, key, size):
    total = len(items)
    pages = max(1, (total + size - 1) // size)
    if pages == 1:
        return items
    def move(diff):
        s[key] = min(pages, max(1, s[key] + diff))
    current = min(pages, max(1, s.get(key, 1)))
    if s.get(key) != current:
        s[key] = current
    prev, num, nxt = st.columns([1, 1.4, 1], vertical_alignment="bottom")
    prev.button("前へ", key=key+"_prev", disabled=current <= 1,
                on_click=move, args=(-1,), width="stretch")
    current = num.number_input(f"ページ（全 {pages:,}）", min_value=1, step=1, key=key,
                               on_change=move, args=(0,))
    nxt.button("次へ", key=key+"_next", disabled=current >= pages,
               on_click=move, args=(1,), width="stretch")
    return items[(current-1)*size:current*size]


def show(p, key):
    i = p["pmid"]
    with st.container(border=True):
        st.text(p["title"])
        st.text(f"{p['journal']}  ·  初回 {first(p)}  ·  PMID {i}")
        with st.container(horizontal=True, vertical_alignment="center"):
            selected = i in s.selected
            st.button("解除" if selected else "選択", key=key+i,
                      type="primary" if selected else "secondary",
                      on_click=toggle, args=(i,))
            st.button("詳細", key="detail"+key+i, on_click=s.update, args=({"focus":i},))
            st.text("  /  ".join(sorted(set(p["themes"]))))


with st.sidebar:
    st.subheader("文献ライブラリ")
    upload = st.file_uploader("月別索引（JSON・20 MiBまで）", type="json", key="upload",
                              max_upload_size=20)
raw = upload.getvalue() if upload is not None else None
digest = hashlib.sha256(raw).hexdigest() if raw is not None else None
if digest != s.get("digest"):
    for k in list(s):
        if k != "upload":
            del s[k]
    clear_filters()
    s.digest = digest
    s.selected = set()

st.title("Research Literature Explorer")
if raw is None:
    st.subheader("月別索引から、読み返したい論文を探す")
    st.info("左側の「文献ライブラリ」で index.json を選択してください。小さい画面では左上から開けます。")
    for col, title, hint in zip(st.columns(3),
            ("01　絞り込む", "02　出典を確認", "03　CSVに保存"),
            ("掲載誌・テーマ・収録日と検索語を組み合わせます。",
             "日付別に読み返し、複数テーマでの収録を比較します。",
             "選択した論文の全出典を、1出典につき1行で保存します。")):
        with col.container(border=True):
            st.markdown("**"+title+"**")
            st.caption(hint)
    st.caption("初めての方は同梱の example.json をお試しください。選択内容はこのセッション内でのみ保持されます。")
    st.stop()

if "data" not in s:
    try:
        s.data = parse_index(raw)
    except ValueError as exc:
        st.error("月別索引を読み込めません。入力形式と次の項目を確認してください。")
        st.text(str(exc))
        st.stop()
    s.papers = {p["pmid"]: p for p in s.data["papers"]}
    s.journals = sorted({p["journal"] for p in s.papers.values()}, key=str.casefold)
    s.themes = sorted({t for p in s.papers.values() for t in p["themes"]})

with st.sidebar:
    st.divider()
    st.subheader("絞り込み")
    q = st.text_input("検索語", placeholder="題名・誌名・PMID・DOI", key="f_q")
    t = st.selectbox("テーマ", s.themes, index=None, placeholder="すべてのテーマ", key="f_t")
    j = st.selectbox("掲載誌", s.journals, index=None, placeholder="すべての掲載誌", key="f_j")
    c = st.checkbox("複数テーマの論文のみ", key="f_c")
    first_day = date.fromisoformat(s.data["month"] + "-01")
    last_day = first_day.replace(day=monthrange(first_day.year, first_day.month)[1])
    with st.expander("収録日の範囲", expanded=False):
        st.caption(f"{first_day} ～ {last_day}")
        a = st.date_input("開始日", None, min_value=first_day, max_value=last_day, key="f_a")
        b = st.date_input("終了日", None, min_value=first_day, max_value=last_day, key="f_b")
    st.button("条件解除", on_click=clear_filters, width="stretch")
    size = st.selectbox("1ページの件数", [10, 20, 50], key="size")
    st.caption("条件を変更しても選択は残ります。索引の差し替えでリセットされます。")

invalid_range = bool(a and b and a > b)
if invalid_range:
    st.warning("終了日は開始日以降にしてください。")
f = dict(q=q, journal=j, theme=t, cross_only=c, start_date=a and str(a), end_date=b and str(b))
if s.get("filters") != f or s.get("limit") != size:
    reset_pages()
    s.limit = size
if s.get("filters") != f:
    ps = [] if invalid_range else filter_papers(s.data, f)
    s.matches = ps
    s.visible = {p["pmid"] for p in ps}
    s.stats = (len({p["journal"] for p in ps}), sum(len(set(p["themes"])) > 1 for p in ps))
    days = {}
    for p in ps:
        for day in {r["day"] for r in matching(p, f)}:
            days.setdefault(day, []).append(p)
    s.day_counts = {day:len(group) for day, group in days.items()}
    s.daily = [(day,p) for day in sorted(days) for p in days[day]]
    s.filters = f

st.info(f"{s.data['month']}　｜　表示 {len(s.matches)} / {len(s.papers)} 件　｜　{s.stats[0]} 誌　｜　横断 {s.stats[1]} 件　｜　収録 {len(s.day_counts)} 日")
left, right = st.columns([1.75, 1], gap="medium")
with left:
    tab, days = st.tabs(["文献一覧", "日付別"])
    with tab:
        if not s.matches:
            st.caption("一致する論文がありません。条件を解除するか索引を確認してください。")
        batch = page(s.matches, "list_page", size)
        if batch:
            st.button("このページを選択", on_click=s.selected.update,
                      args=([p["pmid"] for p in batch],))
        for p in batch:
            show(p, "list")
    with days:
        st.caption(f"延べ {len(s.daily):,} 件。同じ論文は収録日ごとに1回表示します。")
        batch = page(s.daily, "day_page", size)
        if batch:
            st.button("この日付別ページを選択", key="day_select", on_click=s.selected.update,
                      args=([p["pmid"] for _, p in batch],))
        offset = (s.get("day_page", 1) - 1) * size
        for day, entries in groupby(batch, key=lambda item:item[0]):
            continued = offset and s.daily[offset-1][0] == day
            st.text(f"{day}　全 {s.day_counts[day]} 件" + ("（続き）" if continued else ""))
            for _, p in entries:
                show(p, day)
with right:
    with st.container(border=True):
        st.subheader("選択と出力")
        hidden = s.selected - s.visible
        n = sum(len(s.papers[i]["references"]) for i in s.selected)
        st.text(f"選択 {len(s.selected)} 件 ｜ 非表示 {len(hidden)} 件 ｜ CSV {n} 行")
        if not s.selected:
            s.pop("csv_cache", None)
        if s.selected:
            if hidden and not invalid_range:
                st.warning("条件外の選択も保存対象です。")
            with st.expander("選択したPMID"):
                st.text(", ".join(sorted(s.selected)))
            if invalid_range:
                st.caption("選択は保持中です。日付を修正すると保存できます。")
            else:
                selection = frozenset(s.selected)
                if "csv_cache" not in s or s.csv_cache[0] != selection:
                    s.csv_cache = (selection, export_csv(s.data, selection))
                st.caption("Excelでは「データ → テキストまたはCSVから」で全列を文字列として取り込んでください。")
                st.download_button("CSV保存", s.csv_cache[1],
                               f"literature_{s.data['month']}.csv","text/csv",
                               type="primary", width="stretch", on_click="ignore")
            st.button("全解除", on_click=s.selected.clear)
        else:
            st.caption("論文を選択すると、出典を含むCSVを保存できます。")
    with st.container(border=True):
        st.subheader("文献の詳細")
        if s.get("focus"):
            p = s.papers[s.focus]
            if s.focus not in s.visible:
                st.caption("この論文は現在の絞り込み条件外です。")
            st.text(p["title"])
            st.text(f"{p['journal']} ｜ 発表日 {p['publication_date']} ｜ {p['source']}")
            st.text(" / ".join(p["ids"]+p["themes"]))
            st.divider()
            st.caption("収録した日報とレコード番号")
            for r in sorted(p["references"],key=lambda r:(r["day"],r["file"],r["row"])):
                st.text(f"{r['day']} ｜ {'旧月報' if r['in_original'] else '追加'} ｜ {r['file']} 行 {r['row']}")
            st.button("戻る", on_click=s.update, args=({"focus":None},))
        else:
            st.caption("「詳細」で書誌情報とすべての出典を確認できます。")
