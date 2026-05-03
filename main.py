import asyncio
import time
import re
from googletrans import Translator, LANGUAGES

# Ініціалізація перекладача
translator = Translator()

# --- 3.1 Функція TransLate(str, lang) ---
def TransLate(string, lang):
    try:
        # Перевіряємо, чи передано назву чи код, і отримуємо код мови
        dest_code = lang if lang in LANGUAGES else CodeLang(lang)
        
        if "Помилка" in str(dest_code):
            return dest_code
            
        result = translator.translate(string, dest=dest_code)
        return result.text
    except Exception as e:
        return f"Помилка при перекладі: {e}"

# --- 3.2 Функція LangDetect(txt) ---
def LangDetect(txt):
    try:
        result = translator.detect(txt)
        return result.lang, result.confidence
    except Exception as e:
        return "unknown", 0

# --- 3.3 Функція CodeLang(lang) ---
def CodeLang(lang):
    lang_clean = str(lang).lower().strip()
    
    # Якщо це код (напр. 'da') -> повертаємо назву (Danish)
    if lang_clean in LANGUAGES:
        return LANGUAGES[lang_clean].capitalize()
    
    # Якщо це назва (напр. 'danish') -> повертаємо код (da)
    for code, name in LANGUAGES.items():
        if name.lower() == lang_clean:
            return code
            
    return "Помилка: Мову не знайдено"

# --- Асинхронні інструменти (3.4.2) ---
async def async_translate_task(text, lang):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, TransLate, text, lang)

async def run_translations_async(txt_list, lang):
    tasks = [async_translate_task(sentence, lang) for sentence in txt_list]
    return await asyncio.gather(*tasks)

# --- 3.4 & 3.5 Основна програма ---
def main():
    file_name = "Steve_Jobs.txt"
    # Встановлюємо мову за варіантом — данська (Danish)
    target_language = "da" 

    # 1. Читання тексту
    try:
        with open(file_name, 'r', encoding='utf-8') as f:
            full_text = f.read().strip()
    except FileNotFoundError:
        print(f"Помилка: Файл '{file_name}' не знайдено.")
        return

    # Розбиття на речення
    TxtList = [s.strip() for s in re.split(r'(?<=[.!?])\s+', full_text) if s.strip()]
    
    # Аналіз оригіналу
    orig_code, confidence = LangDetect(full_text)
    orig_name = CodeLang(orig_code)

    # --- 3.4.1 СИНХРОННИЙ РЕЖИМ ---
    start_sync = time.perf_counter()
    sync_results = []
    for s in TxtList:
        sync_results.append(TransLate(s, target_language))
    end_sync = time.perf_counter()
    sync_time = end_sync - start_sync

    # --- 3.4.2 АСИНХРОННИЙ РЕЖИМ ---
    start_async = time.perf_counter()
    async_results = asyncio.run(run_translations_async(TxtList, target_language))
    end_async = time.perf_counter()
    async_time = end_async - start_async

    # --- 3.5 ВИВЕДЕННЯ ---
    print(f"Ім'я файлу: {file_name}")
    print(f"Кількість символів: {len(full_text)}")
    print(f"Кількість речень: {len(TxtList)}")
    print(f"Мова оригіналу: {orig_name}, код: {orig_code}, confidence: {confidence}")
    print("-" * 50)
    print("ОРИГІНАЛЬНИЙ ТЕКСТ (Ukrainian):")
    print(full_text)
    print("-" * 50)
    
    t_code = target_language if target_language in LANGUAGES else CodeLang(target_language)
    t_name = LANGUAGES[t_code].capitalize()
    
    print(f"Мова перекладу: {t_name}, код: {t_code}")
    print("ПЕРЕКЛАДЕНИЙ ТЕКСТ (Danish):")
    print(" ".join(async_results))
    print("-" * 50)
    
    print(f"Час (синхронно 3.4.1): {sync_time:.4f} сек.")
    print(f"Час (асинхронно 3.4.2): {async_time:.4f} сек.")

if __name__ == "__main__":
    main()