import pdfplumber
import fitz  # PyMuPDF
from deep_translator import GoogleTranslator
import re
import os
from PIL import Image
import io


class PDFTranslator:
    def __init__(self, api_key=None):
        self.translator = GoogleTranslator(source='en', target='ru')
        # Можно добавить другие переводчики: DeepL, Yandex и т.д.

    def extract_text_with_positions(self, pdf_path):
        """Извлекает текст с сохранением позиций для последующей вставки"""
        doc = fitz.open(pdf_path)
        pages_data = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            # Извлекаем текст с позициями
            text_blocks = page.get_text("dict")["blocks"]
            pages_data.append({
                'page_num': page_num,
                'blocks': text_blocks,
                'images': self.extract_images(page)
            })

        doc.close()
        return pages_data

    def extract_images(self, page):
        """Извлекает изображения со страницы для сохранения"""
        image_list = page.get_images()
        images_data = []

        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = page.parent.extract_image(xref)
            image_bytes = base_image["image"]
            images_data.append({
                'xref': xref,
                'bytes': image_bytes,
                'bbox': img[1]  # координаты изображения
            })

        return images_data

    def translate_text_blocks(self, pages_data):
        """Переводит текстовые блоки"""
        translated_pages = []

        for page_data in pages_data:
            translated_blocks = []

            for block in page_data['blocks']:
                if 'lines' in block:  # текстовый блок
                    original_text = ""
                    for line in block['lines']:
                        for span in line['spans']:
                            original_text += span['text'] + " "

                    if original_text.strip():
                        try:
                            # Переводим текст
                            translated_text = self.translator.translate(original_text.strip())
                            block['translated_text'] = translated_text
                        except Exception as e:
                            print(f"Ошибка перевода: {e}")
                            block['translated_text'] = original_text

                    translated_blocks.append(block)

            translated_pages.append({
                'page_num': page_data['page_num'],
                'blocks': translated_blocks,
                'images': page_data['images']
            })

        return translated_pages

    def create_translated_pdf(self, translated_pages, output_path):
        """Создает новый PDF с переведенным текстом и сохраненными изображениями"""
        doc = fitz.open()

        for page_data in translated_pages:
            # Создаем новую страницу такого же размера
            page = doc.new_page(width=595, height=842)  # стандартный размер A4

            # Вставляем изображения
            for img_data in page_data['images']:
                img = fitz.Pixmap(img_data['bytes'])
                rect = fitz.Rect(img_data['bbox'])
                page.insert_image(rect, pixmap=img)

            # Вставляем переведенный текст
            for block in page_data['blocks']:
                if 'translated_text' in block:
                    # Здесь сложная логика для сохранения форматирования
                    # Это упрощенный пример
                    text = block['translated_text']
                    if 'bbox' in block:
                        rect = fitz.Rect(block['bbox'])
                        page.insert_textbox(rect, text, fontsize=11)

        doc.save(output_path)
        doc.close()
        return output_path

    def translate_pdf(self, input_path, output_path):
        """Основной метод перевода PDF"""
        print("Извлечение текста и изображений...")
        pages_data = self.extract_text_with_positions(input_path)

        print("Перевод текста...")
        translated_pages = self.translate_text_blocks(pages_data)

        print("Создание переведенного PDF...")
        result_path = self.create_translated_pdf(translated_pages, output_path)

        print(f"Перевод завершен! Результат сохранен в: {result_path}")
        return result_path


# Использование
if __name__ == "__main__":
    translator = PDFTranslator()
    input_pdf = "Exercise_Physiology_Nutrition_Energy_and_Human_Performance_McArdle_8_ed_2008.pdf"
    output_pdf = "переведенный_файл.pdf"

    translator.translate_pdf(input_pdf, output_pdf)