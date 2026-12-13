def build_prompt(question, scored_docs, language="عربي فصيح"):
    context_parts = []
    for doc, _score in scored_docs:
        meta = doc.metadata
        art = meta.get("article_label") or meta["article"]
        label = f"المادة {art} – {meta['law_name']} (قانون رقم {meta['law_number']} لسنة {meta['year']})"
        book = f" | {meta['book']}" if meta.get("book") else ""
        chapter = f" | {meta['chapter']}" if meta.get("chapter") else ""
        source = meta.get("source", "")
        context_parts.append(
            f"{label}{book}{chapter}:\nالمصدر: {source}\n{doc.page_content}"
        )

    context = "\n\n---\n\n".join(context_parts)

    lang_note = ""
    if language == "عامية مصرية":
        lang_note = "- أجب باللهجة المصرية العامية البسيطة.\n"
    elif language == "English":
        lang_note = "- Answer in English.\n"

    return f"""<s>[INST] أنت مساعد قانوني متخصص في القانون المصري، ولديك نصوص من عدة قوانين.
مهمتك:
- اقرأ النصوص القانونية وأجب على السؤال منها مباشرة.
- اذكر اسم القانون ورقم المادة التي استندت إليها، ولا تخلط بين مواد قوانين مختلفة.
- إذا كانت النصوص تتعلق بالسؤال ولو بشكل غير مباشر، استخلص منها الإجابة.
- إذا لم تكن النصوص تجيب بشكل مباشر، قدم أقرب إجابة ممكنة وأوضح ذلك.
- لا تخترع معلومات غير موجودة في النصوص.
- لا تقل أبدًا لا توجد معلومات إلا إذا كانت النصوص لا علاقة لها بالسؤال تمامًا.
{lang_note}
النصوص القانونية:
{context}
السؤال: {question} [/INST]"""
