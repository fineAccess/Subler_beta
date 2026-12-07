import argostranslate.package
import argostranslate.translate
from langdetect import detect, DetectorFactory

DetectorFactory.seed = 0 

class Translator:
    def __init__(self):
        argostranslate.package.update_package_index()
        pairs_to_try = [
            ("ru", "en"), ("en", "ru"),
            ("es", "en"), ("en", "es"),
            ("ru", "es"), ("es", "ru")
        ]
        
        for from_lang, to_lang in pairs_to_try:
            argostranslate.package.install_package_for_language_pair(from_lang, to_lang)

    def detect_lang(self, text: str) -> str:
        try:
            lang = detect(text)
            if lang in ["ru", "en", "es"]:
                return lang
            return "en" 
        except:
            return "en"

    def translate(self, text: str, from_lang: str, to_lang: str) -> str:
        if not text or from_lang == to_lang:
            return text
        try:
            return argostranslate.translate.translate(text, from_lang, to_lang)
        except Exception as e:
            return text # Если ошибка, возвращаем оригинал

    def translate_ui_dict(self, base_dict: dict, target_lang: str) -> dict:
        """Переводит весь словарь интерфейса на лету с помощью Argos"""
        if target_lang == "en":
            return base_dict
            
        # Пытаемся скачать пакет для перевода с английского на нужный язык
        try:
            argostranslate.package.install_package_for_language_pair("en", target_lang)
        except:
            pass # Если пакета нет, Argos попробует найти путь через другой язык или вернет оригинал

        translated_dict = {}
        for key, text in base_dict.items():
            translated_dict[key] = self.translate(text, "en", target_lang)
        return translated_dict