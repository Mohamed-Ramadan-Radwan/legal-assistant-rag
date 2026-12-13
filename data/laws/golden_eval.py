# golden_eval.py
# Golden evaluation set + retrieval/generation metrics for the multi-law legal assistant.
#
# Every entry is pulled directly from the four *_structured.json files and checked
# against the real article text (see validate_golden_dataset()) — nothing invented.
#
# v2 changes:
#   - Added consumer law (181/2018) and personal status law (multi-law bundle) questions.
#   - evaluate_generation() no longer does a blind substring check. Arabic text gets
#     normalized first (diacritics stripped, alef/ya/ta-marbuta unified, Arabic-Indic
#     digits converted to Western digits) so "١٥ يوماً" matches a keyword written as
#     "15 يوم". This alone eliminates a class of false misses that had nothing to do
#     with answer quality.
#   - evaluate_generation() now returns THREE buckets, not two:
#       HIT          — keyword found after normalization. Confident pass.
#       NEEDS_REVIEW — keyword not found, but retrieval DID surface the right article.
#                      The model had the right text and may have answered correctly in
#                      different words — this is exactly the "good answer scored as a
#                      miss" case. It is not silently counted as a failure; it's flagged
#                      for a human to read once and judge.
#       MISS         — keyword not found AND retrieval never surfaced the right article.
#                      This is a real failure — the model never had the right context.
#   - verbose output now shows, per miss: the question, the exact retrieved article
#     text (so you can see what the model actually had to work with), the full
#     generated answer, and which bucket it landed in and why.

import re


golden_dataset = [
    # ---------------- Labor Law 14/2025 ----------------
    {
        "question": "ما هي مدة الإجازة السنوية للعامل في السنة الأولى؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "124",
        "expected_answer_contains": ["خمسة عشر", "15 يوم"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "كم مدة إجازة الوضع المستحقة للعاملة الحامل؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "54",
        "expected_answer_contains": ["أربعة أشهر"],
        "expected_book": "التدريب والتشغيل وتشغيل العمالة غير المنتظمة",
    },
    {
        "question": "هل يجوز فصل العاملة أثناء إجازة الوضع أو بعدها مباشرة؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "55",
        "expected_answer_contains": ["يحظر فصل العاملة"],
        "expected_book": "التدريب والتشغيل وتشغيل العمالة غير المنتظمة",
    },
    {
        "question": "ما هي الحالات التي يعتبر فيها عقد العمل غير محدد المدة؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "88",
        "expected_answer_contains": ["غير مكتوب"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "ما أقصى مدة يمكن أن تحدد بها فترة الاختبار في عقد العمل؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "90",
        "expected_answer_contains": ["ثلاثة أشهر"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "هل يجوز لصاحب العمل تكليف العامل بعمل غير متفق عليه في العقد؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "91",
        "expected_answer_contains": ["لا يجوز"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "من هو العامل بحسب تعريف قانون العمل؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "1",
        "expected_answer_contains": ["كل شخص طبيعى يعمل لقاء أجر"],
        "expected_book": "التعاريف والأحكام العامة",
    },
    {
        "question": "متى يبدأ العمل بأحكام قانون العمل الجديد رقم 14 لسنة 2025؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "الأولى",
        "expected_answer_contains": ["يعمل بأحكام هذا القانون"],
        "expected_book": None,  # issuing law — uses Arabic-ordinal labels ("الأولى"), not digits, unlike the main law
    },
    {
        "question": "هل يجوز لصاحب العمل طلب إغلاق المنشأة أثناء تسوية نزاع عمل جماعي؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "240",
        "expected_answer_contains": ["يحظر على صاحب العمل"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "ما هي إجازة أداء فريضة الحج المستحقة للعامل؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "130",
        "expected_answer_contains": ["خمس سنوات متصلة"],
        "expected_book": "علاقات العمل الفردية",
    },
    {
        "question": "ما أقصى مدة يجوز أن تبرم بها اتفاقية العمل الجماعية؟",
        "expected_law_number": 14, "expected_year": 2025, "expected_article_id": "199",
        "expected_answer_contains": ["ثلاث سنوات"],
        "expected_book": "علاقات العمل الفردية",
    },

    # ---------------- Civil Code 131/1948 ----------------
    {
        "question": "بماذا يحكم القاضي إذا لم يوجد نص تشريعي ينطبق على النزاع؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "1",
        "expected_answer_contains": ["العرف", "مبادئ الشريعة الإسلامية"],
        "expected_book": "أحكام عامـــــــــــة",
    },
    {
        "question": "هل يجوز نقض العقد أو تعديله بإرادة أحد الطرفين فقط؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "147",
        "expected_answer_contains": ["العقد شريعة المتعاقدين"],
        "expected_book": "الكتاب الاول",
    },
    {
        "question": "كيف يجب تنفيذ العقد بحسب القانون المدني؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "148",
        "expected_answer_contains": ["حسن النية"],
        "expected_book": "الكتاب الاول",
    },
    {
        "question": "إذا كان لأحد المتعاقدين حق إبطال العقد، فهل يملك الطرف الآخر هذا الحق أيضًا؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "138",
        "expected_answer_contains": ["فليس للمتعاقد الآخر أن يتمسك بهذا الحق"],
        "expected_book": "الكتاب الاول",
    },
    {
        "question": "ما هي حقوق المالك على ملكه بحسب القانون المدني؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "802",
        "expected_answer_contains": ["استعماله واستغلاله والتصرف فيه"],
        "expected_book": "الكتاب الثالث",
    },
    {
        "question": "بأي شكل يجب أن تكون الهبة حتى تكون صحيحة؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "488",
        "expected_answer_contains": ["بورقة رسمية"],
        "expected_book": "الكتاب الثاني",
    },
    {
        "question": "ما هي سن الرشد في القانون المدني المصري؟",
        "expected_law_number": 131, "expected_year": 1948, "expected_article_id": "44",
        "expected_answer_contains": ["إحدى وعشرون سنة"],
        "expected_book": "أحكام عامـــــــــــة",
    },

    # ---------------- Consumer Protection Law 181/2018 ----------------
    {
        "question": "كم يوما مسموح للمستهلك ليستبدل السلعة ويسترد قيمتها دون إبداء أسباب؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "17",
        "expected_answer_contains": ["أربعة عشر يوما", "14 يوم"],
        "expected_book": "التزامات المورد والمعلن",
    },
    {
        "question": "من هو المستهلك بحسب تعريف قانون حماية المستهلك؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "1",
        "expected_answer_contains": ["كل شخص طبيعي أو اعتباري يقدم إليه أحد المنتجات"],
        "expected_book": "التعريفات",
    },
    {
        "question": "متى يسقط حق المستهلك في العدول عن التعاقد؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "41",
        "expected_answer_contains": ["إذا انتفع كليا بالخدمة"],
        "expected_book": "التزامات المورد والمعلن",
    },
    {
        "question": "ما هي التزامات المورد تجاه المستهلك بخصوص بيانات المنتج؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "4",
        "expected_answer_contains": ["إعلام المستهلك بجميع البيانات الجوهرية"],
        "expected_book": "التزامات المورد والمعلن",
    },
    {
        "question": "ماذا يضمن المورد للمستهلك خلال فترة الضمان؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "20",
        "expected_answer_contains": ["يضمن المورد جودة المنتج"],
        "expected_book": "التزامات المورد والمعلن",
    },
    {
        "question": "ماذا يلتزم به مورد الخدمة في حالة وجود عيب أو نقص بها؟",
        "expected_law_number": 181, "expected_year": 2018, "expected_article_id": "25",
        "expected_answer_contains": ["رد مقابل الخدمة"],
        "expected_book": "التزامات المورد والمعلن",
    },

    # ---------------- Personal Status Law (bundle: 25/1920, 25/1929, 1/2000, 10/2004, 11/2004) ----------------
    {
        "question": "متى تجب النفقة للزوجة على زوجها؟",
        "expected_law_number": 25, "expected_year": 1920, "expected_article_id": "1",
        "expected_answer_contains": ["من تاريخ العقد الصحيح"],
        "expected_book": "الباب الأول في النفقة",
    },
    {
        "question": "متى ينتهي حق حضانة النساء للصغير والصغيرة؟",
        "expected_law_number": 25, "expected_year": 1929, "expected_article_id": "20",
        "expected_answer_contains": ["بلوغ الصغير من العاشرة", "اثنتي عشرة سنة"],
        "expected_book": None,
    },
    {
        "question": "هل يقع طلاق السكران في قانون الأحوال الشخصية؟",
        "expected_law_number": 25, "expected_year": 1929, "expected_article_id": "1",
        "expected_answer_contains": ["لا يقع طلاق السكران والمكره"],
        "expected_book": None,
    },
    {
        "question": "من له أهلية التقاضي في مسائل الأحوال الشخصية للولاية على النفس؟",
        "expected_law_number": 1, "expected_year": 2000, "expected_article_id": "2",
        "expected_answer_contains": ["خمس عشرة سنة"],
        "expected_book": "الباب الأول",
    },
    {
        "question": "ما هي المسائل التي تختص بها محاكم الأسرة؟",
        "expected_law_number": 10, "expected_year": 2004, "expected_article_id": "3",
        "expected_answer_contains": ["تختص محاكم الأسرة دون غيرها"],
        "expected_book": None,
    },
]

print(f"Golden dataset size: {len(golden_dataset)}")
for law_num, year in sorted(set((x["expected_law_number"], x["expected_year"]) for x in golden_dataset)):
    count = sum(1 for x in golden_dataset if x["expected_law_number"] == law_num and x["expected_year"] == year)
    print(f"  law {law_num}/{year}: {count} questions")


# ---------------------------------------------------------------------------
# Arabic-aware normalization — this is what fixes the false-miss problem.
# ---------------------------------------------------------------------------

_DIACRITICS = re.compile(r'[\u064B-\u0652\u0670\u0640]')  # tashkeel + tatweel
_INDIC_TO_WESTERN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def normalize_arabic(text):
    """
    Strips diacritics/tatweel, unifies alef/ya/ta-marbuta variants, converts
    Arabic-Indic digits to Western digits, collapses whitespace. Two strings
    that "mean the same thing" in different surface forms normalize to the
    same thing — e.g. "١٥ يوماً" and "15 يوم" both become "15 يوم" (roughly).
    This is deliberately light-touch: it fixes surface-form mismatches, not
    genuine paraphrase (that's what NEEDS_REVIEW is for, not normalization).
    """
    if not text:
        return ""
    text = _DIACRITICS.sub('', text)
    text = text.translate(_INDIC_TO_WESTERN)
    text = re.sub(r'[إأآا]', 'ا', text)
    text = text.replace('ى', 'ي').replace('ة', 'ه')
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _keyword_hit(answer, expected_answer_contains):
    norm_answer = normalize_arabic(answer)
    return any(normalize_arabic(kw) in norm_answer for kw in expected_answer_contains)


def article_key(article_or_doc, is_metadata=False):
    """
    Builds the (law_number, year, article_id) key used everywhere below.

    Uses article_label when present (normalized), falling back to the plain
    article number as a string. This matters because the plain `article` int
    alone is NOT unique — e.g. personal status law has both article 11 and
    "11 مكرر" ("Article 11 bis", a distinct later amendment) both stored as
    article: 11. article_label is what actually distinguishes them ("11" vs
    "11 مكرر"). Without this, retrieval dedup and golden-set scoring would
    silently treat two different articles as the same one.

    is_metadata=True reads from a LangChain Document's .metadata dict (used
    on retrieved docs); False reads from a raw JSON article dict (used on
    golden_dataset entries and source JSON records).
    """
    if is_metadata:
        law_number = article_or_doc["law_number"]
        year = article_or_doc["year"]
        label = article_or_doc.get("article_label")
        num = article_or_doc["article"]
    else:
        law_number = article_or_doc["law_number"]
        year = article_or_doc["year"]
        label = article_or_doc.get("article_label")
        num = article_or_doc["article"]
    article_id = normalize_arabic(str(label)) if label else str(num)
    return (law_number, year, article_id)


# ---------------------------------------------------------------------------
# Metrics — adapted to the project's real function signatures:
#   retrieve(question, k=7)        -> list[Document]
#   build_prompt(question, docs)   -> str
#   generate_answer(prompt)        -> str
# Each Document's metadata carries law_number/year (see Cell 10 — the law_key pair).
# ---------------------------------------------------------------------------

def _target_key(sample):
    return (sample["expected_law_number"], sample["expected_year"],
            normalize_arabic(sample["expected_article_id"]))


def evaluate_retrieval(dataset, retrieve_fn, k=7, verbose=False):
    """Does the system find the right (law, article_id) pair?"""
    hits = 0
    misses = []
    for sample in dataset:
        docs = retrieve_fn(sample["question"], k=k)
        retrieved = [article_key(d.metadata, is_metadata=True) for d in docs]
        target = _target_key(sample)
        if target in retrieved:
            hits += 1
        else:
            misses.append((sample["question"], target, retrieved))

    if verbose and misses:
        print("\n" + "=" * 70)
        print(f"RETRIEVAL MISSES ({len(misses)}/{len(dataset)})")
        print("=" * 70)
        for q, target, got in misses:
            print(f"\nQ: {q}")
            print(f"  expected: law {target[0]}/{target[1]}, article {target[2]}")
            print(f"  got:      {got}")

    return hits / len(dataset)


def evaluate_generation(dataset, retrieve_fn, build_prompt_fn, generate_answer_fn, k=7, verbose=False):
    """
    Does the generated answer contain the expected information?

    Returns a dict, not a single float:
        {"hit_rate": ..., "review_rate": ..., "miss_rate": ...,
         "hits": n, "needs_review": n, "misses": n, "total": n}

    hit_rate is the confident score. review_rate tells you how much of your
    "failure" surface is actually ambiguous rather than wrong — a high
    review_rate with a low miss_rate means your generation is probably fine
    and your keyword list is too narrow, not that the model is failing.
    """
    hits, needs_review, misses = [], [], []

    for sample in dataset:
        docs = retrieve_fn(sample["question"], k=k)
        retrieved_pairs = [article_key(d.metadata, is_metadata=True) for d in docs]
        target = _target_key(sample)
        retrieval_succeeded = target in retrieved_pairs

        prompt = build_prompt_fn(sample["question"], docs)
        answer = generate_answer_fn(prompt)

        record = {
            "question": sample["question"],
            "expected_answer_contains": sample["expected_answer_contains"],
            "answer": answer,
            "retrieval_succeeded": retrieval_succeeded,
            # the exact text the model actually had access to, for the target article
            "target_article_text": next(
                (d.page_content for d in docs
                 if article_key(d.metadata, is_metadata=True) == target),
                None,
            ),
        }

        if _keyword_hit(answer, sample["expected_answer_contains"]):
            hits.append(record)
        elif retrieval_succeeded:
            # Right article was in the prompt, but our keyword check didn't find it.
            # This is the "possibly a good answer, phrased differently" case —
            # flagged for a human to read, not silently scored as wrong.
            needs_review.append(record)
        else:
            # Model never had the right article — a genuine pipeline failure.
            misses.append(record)

    total = len(dataset)

    if verbose:
        if needs_review:
            print("\n" + "=" * 70)
            print(f"NEEDS REVIEW ({len(needs_review)}/{total}) — right article retrieved, "
                  f"keyword not matched. Read these yourself; the model may be correct.")
            print("=" * 70)
            for r in needs_review:
                print(f"\nQ: {r['question']}")
                print(f"  expected one of: {r['expected_answer_contains']}")
                print(f"  article text given to model:\n    {(r['target_article_text'] or '')[:300]}")
                print(f"  generated answer:\n    {r['answer'][:400]}")

        if misses:
            print("\n" + "=" * 70)
            print(f"MISSES ({len(misses)}/{total}) — right article was never retrieved. Real failure.")
            print("=" * 70)
            for r in misses:
                print(f"\nQ: {r['question']}")
                print(f"  expected one of: {r['expected_answer_contains']}")
                print(f"  generated answer:\n    {r['answer'][:400]}")

    return {
        "hit_rate": len(hits) / total,
        "review_rate": len(needs_review) / total,
        "miss_rate": len(misses) / total,
        "hits": len(hits),
        "needs_review": len(needs_review),
        "misses": len(misses),
        "total": total,
    }


def validate_golden_dataset(golden_dataset, all_articles):
    """
    Sanity-checks the golden set against the real law JSON files before you trust
    any score computed from it. Checks (law_number, year, article_id) exists, and
    at least one expected keyword (after normalization) appears in that article's
    text. article_id uses article_label when present, so "11" and "11 مكرر" are
    correctly treated as different articles, not the same one.
    """
    index = {}
    for a in all_articles:
        index.setdefault(article_key(a, is_metadata=False), []).append(a)

    problems = []
    for sample in golden_dataset:
        key = _target_key(sample)
        matches = index.get(key)
        if not matches:
            problems.append(f"NOT FOUND: law {key[0]}/{key[1]}, article_id '{key[2]}' — {sample['question']}")
            continue
        found = any(_keyword_hit(a["text"], sample["expected_answer_contains"]) for a in matches)
        if not found:
            problems.append(
                f"KEYWORD MISMATCH: law {key[0]}/{key[1]}, article_id '{key[2]}' — "
                f"none of {sample['expected_answer_contains']} found in source text — {sample['question']}"
            )
    return problems


if __name__ == "__main__":
    import json

    files = [
        "labor_law_14_2025_structured.json",
        "civil_law_code_131_1948_structured.json",
        "consumer_law_181_2018_structured.json",
        "قانون_الأحوال_الشخصية_.json",
    ]
    all_articles = []
    for fn in files:
        with open(fn, encoding="utf-8") as f:
            all_articles.extend(json.load(f))

    problems = validate_golden_dataset(golden_dataset, all_articles)
    if problems:
        print(f"\n{len(problems)} problem(s) found in golden dataset:")
        for p in problems:
            print(" -", p)
    else:
        print("\nAll golden dataset entries verified against source JSON. Safe to use as a baseline.")

    # In the notebook, after this validation passes, run:
    #
    # retrieval_score = evaluate_retrieval(golden_dataset, retrieve, verbose=True)
    # gen = evaluate_generation(golden_dataset, retrieve, build_prompt, generate_answer, verbose=True)
    # print(f"Retrieval accuracy: {retrieval_score:.2%}   (target > 0.80)")
    # print(f"Generation — hit: {gen['hit_rate']:.2%}, needs review: {gen['review_rate']:.2%}, "
    #       f"miss: {gen['miss_rate']:.2%}   (target: hit_rate > 0.70)")
