import pdfplumber
import re
from collections import Counter
import time


def analyze_pdf_words(pdf_path, sample_pages=None):
    """
    Подробный анализ PDF файла с подсчетом слов
    sample_pages - количество страниц для анализа (None = все страницы)
    """
    start_time = time.time()
    total_words = 0
    total_pages = 0
    word_frequency = Counter()

    with pdfplumber.open(pdf_path) as pdf:
        total_pages_in_doc = len(pdf.pages)
        pages_to_analyze = sample_pages if sample_pages else total_pages_in_doc

        print(f"Анализ PDF файла: {pdf_path}")
        print(f"Всего страниц в документе: {total_pages_in_doc}")
        print(f"Будет проанализировано страниц: {pages_to_analyze}")
        print("-" * 50)

        for page_num in range(min(pages_to_analyze, total_pages_in_doc)):
            page = pdf.pages[page_num]
            text = page.extract_text()

            if text:
                total_pages += 1
                # Очищаем текст
                text = re.sub(r'\s+', ' ', text).strip().lower()

                # Находим все слова (учитываем научную терминологию из вашей книги)
                words = re.findall(r'\b[a-zа-яё0-9\'-]+\b', text)

                # Считаем слова
                page_words = len(words)
                total_words += page_words

                # Собираем частоту для самых частых слов
                for word in words:
                    if len(word) > 2:  # Игнорируем короткие слова
                        word_frequency[word] += 1

                if page_num % 10 == 0 and page_num > 0:
                    print(f"Обработано {page_num} страниц...")

    # Рассчитываем среднее количество слов на страницу
    avg_words_per_page = total_words / total_pages if total_pages > 0 else 0

    # Оцениваем общее количество слов во всем документе
    estimated_total_words = avg_words_per_page * total_pages_in_doc

    end_time = time.time()
    processing_time = end_time - start_time

    print("\n" + "=" * 60)
    print(f"РЕЗУЛЬТАТЫ АНАЛИЗА:")
    print(f"Проанализировано страниц: {total_pages}")
    print(f"Слов в проанализированных страницах: {total_words:,}")
    print(f"Среднее слов на страницу: {avg_words_per_page:.1f}")
    print(f"Оценка общего количества слов в книге ({total_pages_in_doc} стр.): {estimated_total_words:,.0f}")
    print(f"Время обработки: {processing_time:.2f} секунд")
    print("\nСамые частые слова (топ-20):")
    for word, count in word_frequency.most_common(20):
        print(f"  {word}: {count}")

    return {
        'analyzed_pages': total_pages,
        'words_in_analyzed': total_words,
        'avg_words_per_page': avg_words_per_page,
        'estimated_total_words': estimated_total_words,
        'total_pages_in_doc': total_pages_in_doc,
        'most_common_words': word_frequency.most_common(20)
    }


# Использование для вашей 1090-страничной книги
pdf_path = "Exercise_Physiology_Nutrition_Energy_and_Human_Performance_McArdle_8_ed_2008.pdf"

# Для быстрого анализа можно проверить первые 50 страниц
result = analyze_pdf_words(pdf_path, sample_pages=1090)

# Или для полного анализа (может занять время)
# result = analyze_pdf_words(pdf_path)