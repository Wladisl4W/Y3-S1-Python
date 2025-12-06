import re

def is_valid_url(url):

    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))

def validate_url(url):

    if not is_valid_url(url):
        raise ValueError(f"Некорректный URL: {url}")
    return url

if __name__ == "__main__":

    print("Тесты функции is_valid_url:")

    test_urls = [
        "http://example.com/",
        "https://example.com/",
        "http://www.example.com/page",
        "https://subdomain.example.com/path?query=1",
        "example.com",  # не начинается с http/https
        "ht!tp://invalid.com",  # недопустимый протокол
        "",  # пустая строка
        "https://",  # неполный URL
    ]
    
    for url in test_urls:
        result = is_valid_url(url)
        print(f"URL: {url:<45} -> {result}")
    
    print("\nТесты функции validate_url:")

    valid_urls = [
        "http://example.com/",
        "https://example.com/"
    ]
    
    invalid_urls = [
        "example.com",
        "ht!tp://invalid.com",
        ""
    ]
    
    # Тест корректных URL
    for url in valid_urls:
        try:
            result = validate_url(url)
            print(f"Корректный URL: {result} -> УСПЕШНО")
        except ValueError as e:
            print(f"Ошибка: {e}")
    
    # Тест некорректных URL
    for url in invalid_urls:
        try:
            result = validate_url(url)
            print(f"Корректный URL: {result} -> УСПЕШНО")
        except ValueError as e:
            print(f"Ошибка: {e}")