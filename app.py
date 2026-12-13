import html
from datetime import datetime

import streamlit as st

from src.rag import LegalRAG

from dotenv import load_dotenv

load_dotenv()


st.set_page_config(
    page_title="ميزان — المستشار القانوني",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&family=Amiri:wght@400;700&display=swap');

* {
    box-sizing: border-box;
}

html, body, [data-testid="stAppViewContainer"] {
    background: #0B0F1A;
    color: #E8E4DC;
    font-family: 'Cairo', sans-serif;
    direction: rtl;
}

#MainMenu, footer, header {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    background: #0E1320 !important;
    border-left: 1px solid #1E2A3A;
}

.block-container {
    padding: 2rem 3rem !important;
    max-width: 1100px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 28px 0;
    border-bottom: 1px solid #1E2A3A;
    margin-bottom: 28px;
}

.logo {
    width: 54px;
    height: 54px;
    background: linear-gradient(135deg, #C9A84C, #8B6914);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 27px;
}

.brand h1 {
    font-family: 'Amiri', serif;
    font-size: 30px;
    margin: 0;
}

.brand p {
    color: #6A7888;
    margin: 4px 0 0;
    font-size: 13px;
}

.answer {
    background: #0E1320;
    border: 1px solid #1E2A3A;
    border-top: 3px solid #C9A84C;
    border-radius: 12px;
    padding: 26px 30px;
    margin: 22px 0;
    direction: rtl;
}

.answer-title {
    color: #C9A84C;
    font-weight: 700;
    font-size: 12px;
    margin-bottom: 14px;
}

.answer-text {
    font-size: 16px;
    line-height: 2;
    color: #E8E4DC;
    white-space: pre-wrap;
}

.source {
    background: #0B0F1A;
    border: 1px solid #1A2438;
    border-right: 3px solid #1E3A5A;
    border-radius: 8px;
    padding: 16px 20px;
    margin: 8px 0;
    direction: rtl;
}

.source-title {
    color: #6A9AC4;
    font-weight: 700;
    font-size: 13px;
}

.source-meta {
    color: #68798B;
    font-size: 11px;
    margin: 5px 0;
}

.source-text {
    color: #A8B4C0;
    font-size: 12px;
    line-height: 1.8;
}

.warning {
    color: #5A6A7A;
    font-size: 11px;
    text-align: right;
    direction: rtl;
    margin-top: 22px;
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="تحميل نماذج المستشار القانوني...")
def load_rag():
    return LegalRAG()


rag = load_rag()


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "suggested_q" not in st.session_state:
    st.session_state.suggested_q = ""


with st.sidebar:

    st.markdown("### ⚙️ إعدادات")

    language = st.selectbox(
        "لغة الإجابة",
        ["عربي فصيح", "عامية مصرية", "English"]
    )

    show_sources = st.toggle(
        "عرض المواد المصدر",
        value=True
    )

    show_scores = st.toggle(
        "عرض نسبة التطابق",
        value=True
    )

    st.markdown("---")

    st.markdown("### 💡 أسئلة مقترحة")

    suggestions = [
        "ما هي مدة الإجازة السنوية؟",
        "ما حقوقي عند الفصل من العمل؟",
        "كم ساعة العمل اليومي؟",
        "ما هي إجازة الوضع للمرأة؟",
        "هل يجوز خصم من الراتب؟",
        "ما هو تعريف العامل في القانون؟",
        "متى بدأ العمل بهذا القانون؟",
    ]

    for s in suggestions:
        if st.button(
            s,
            key=f"suggestion_{s}",
            use_container_width=True
        ):
            st.session_state.suggested_q = s
            st.rerun()

    st.markdown("---")

    # عدد الـ chunks / vectors الموجودة داخل FAISS
    st.metric(
        "المقاطع المفهرسة",
        rag.retriever.vectordb.index.ntotal
    )

    st.metric(
        "الأسئلة",
        len(st.session_state.chat_history)
    )

    if st.button(
        "🗑️ مسح المحادثة",
        use_container_width=True
    ):
        st.session_state.chat_history = []
        st.rerun()


st.markdown("""
<div class="brand">
  <div class="logo">⚖️</div>
  <div>
    <h1>ميزان</h1>
    <p>
        المستشار القانوني المصري — Hybrid Retrieval + Reranking + Mistral Nemo
    </p>
  </div>
</div>
""", unsafe_allow_html=True)


if st.session_state.chat_history:

    st.markdown("### المحادثة")

    for item in st.session_state.chat_history:

        st.markdown(
            f"**السؤال:** {html.escape(item['question'])}"
        )

        st.markdown(
            f"{item['answer']}"
        )

        st.caption(item["time"])

        st.divider()


question = st.text_area(
    "السؤال القانوني",
    value=st.session_state.suggested_q,
    height=120,
    placeholder="مثال: ما هي حقوقي إذا تم فصلي من العمل بدون سبب؟",
)

st.session_state.suggested_q = ""


col1, col2 = st.columns([3, 1])


with col1:
    ask = st.button(
        "ابحث في القانون ⚖️",
        type="primary",
        use_container_width=True
    )


with col2:
    clear = st.button(
        "مسح",
        use_container_width=True
    )


if clear:
    st.rerun()


if ask and question.strip():

    with st.spinner(
        "البحث في النصوص القانونية وإعادة ترتيب النتائج..."
    ):

        answer, results = rag.ask(
            question.strip(),
            language=language,
            k=7
        )

    if not results:

        st.error(
            "لم يتم العثور على نصوص ذات صلة بهذا السؤال."
        )

    else:

        st.html(
            f"""
            <div class="answer">
                <div class="answer-title">
                    ⚖️ الإجابة القانونية
                </div>

                <div class="answer-text">
                    {html.escape(answer)}
                </div>
            </div>
            """
        )


        st.session_state.chat_history.append({
            "question": question.strip(),
            "answer": answer,
            "time": datetime.now().strftime("%H:%M"),
        })


        if show_sources:

            st.markdown(
                "### المواد القانونية المستخدمة"
            )

            for doc, score in results:

                meta = doc.metadata

                article = (
                    meta.get("article_label")
                    or meta.get("article")
                )

                title = (
                    f"المادة {article} — "
                    f"{meta['law_name']} "
                    f"(قانون {meta['law_number']}/{meta['year']})"
                )

                preview = (
                    doc.page_content[:400]
                    + (
                        "..."
                        if len(doc.page_content) > 400
                        else ""
                    )
                )

                score_text = (
                    f"درجة إعادة الترتيب: {score:.3f}"
                    if show_scores
                    else ""
                )

                st.html(
                    f"""
                    <div class="source">

                        <div class="source-title">
                            {html.escape(title)}
                        </div>

                        <div class="source-meta">
                            {html.escape(
                                str(
                                    meta.get("book")
                                    or meta.get("chapter")
                                    or ""
                                )
                            )}
                            {html.escape(score_text)}
                        </div>

                        <div class="source-text">
                            {html.escape(preview)}
                        </div>

                    </div>
                    """
                )


st.markdown(
    """
    <div class="warning">
        ⚠️ هذا النظام للاسترشاد فقط وليس استشارة قانونية رسمية.
    </div>
    """,
    unsafe_allow_html=True,
)