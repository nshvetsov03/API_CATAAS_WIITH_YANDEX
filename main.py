import requests
import json


def get_cat_image(text):
    """Получает картинку котика с текстом"""
    url = f'https://cataas.com/cat/says/{text}'
    response = requests.get(url)

    if response.status_code == 200:
        return response.content
    else:
        print(f"Ошибка загрузки картинки: {response.status_code}")
        return None


def validate_yandex_token(token):
    """Проверяет валидность токена Яндекс.Диска"""
    try:
        headers = {'Authorization': f'OAuth {token}'}
        response = requests.get('https://cloud-api.yandex.net/v1/disk',
                                headers=headers, timeout=5)
        return response.status_code == 200
    except:
        return False


def create_yandex_folder(token, folder_name):
    """Создает папку на Яндекс.Диске"""
    headers = {'Authorization': f'OAuth {token}'}
    params = {'path': folder_name}

    response = requests.put('https://cloud-api.yandex.net/v1/disk/resources',
                            headers=headers, params=params)

    return response.status_code in [201, 409]


def prepare_safe_filename(text):
    """Создает безопасное имя файла из текста"""
    safe_text = text.replace(' ', '_')
    for char in ['/', '\\', ':', '*', '?', '"', '<', '>', '|']:
        safe_text = safe_text.replace(char, '_')
    return safe_text


def upload_to_yandex(token, data, path, content_type='image/jpeg'):
    """Загружает файл на Яндекс.Диск"""
    headers = {'Authorization': f'OAuth {token}'}

    # Получаем ссылку для загрузки
    params = {'path': path, 'overwrite': 'true'}
    response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload',
                            headers=headers, params=params)

    if response.status_code != 200:
        return False

    upload_url = response.json()['href']

    # Загружаем файл
    upload_headers = {'Content-Type': content_type}
    upload_response = requests.put(upload_url, data=data, headers=upload_headers)

    return upload_response.status_code == 201


def create_info_json(text, filename, size, folder):
    """Создает JSON с информацией о файле"""
    info = {
        'text': text,
        'filename': filename,
        'size_bytes': size,
        'folder': folder
    }
    return json.dumps(info, ensure_ascii=False).encode('utf-8')


def process_cat_upload(text, token):
    """Основная функция обработки загрузки картинки"""
    # Получаем картинку
    image_data = get_cat_image(text)
    if image_data is None:
        return False

    image_size = len(image_data)
    print(f"Картинка получена, размер: {image_size} байт")

    # Создаем папку
    folder_name = "PD-140"
    if not create_yandex_folder(token, folder_name):
        print("Ошибка создания папки")
        return False

    # Готовим имена файлов
    safe_text = prepare_safe_filename(text)
    image_filename = f"{safe_text}.jpg"
    json_filename = f"{safe_text}_info.json"

    # Загружаем картинку
    image_path = f"{folder_name}/{image_filename}"
    print(f"Загружаю картинку: {image_filename}")

    if not upload_to_yandex(token, image_data, image_path):
        print("Ошибка загрузки картинки")
        return False

    # Создаем и загружаем JSON
    json_data = create_info_json(text, image_filename, image_size, folder_name)
    json_path = f"{folder_name}/{json_filename}"
    print(f"Загружаю информацию: {json_filename}")

    if not upload_to_yandex(token, json_data, json_path, 'application/json'):
        print("Ошибка загрузки информации")
        return False

    return True


def main():
    """Главная функция программы"""
    print("Загрузчик картинок с котиками на Яндекс.Диск")
    print("=" * 50)

    # Ввод текста
    text = input("\nТекст для картинки: ").strip()
    if not text:
        print("Текст не может быть пустым")
        return

    # Ввод токена
    token = input("Токен Яндекс.Диска: ").strip()
    if not token:
        print("Требуется токен")
        return

    # Проверка токена
    if not validate_yandex_token(token):
        print("Неверный токен")
        print("Получить токен: https://yandex.ru/dev/disk/poligon/")
        return

    # Обработка загрузки
    success = process_cat_upload(text, token)

    # Вывод результата
    print("\n" + "=" * 50)
    if success:
        print("✅ Загрузка завершена успешно")
    else:
        print("❌ Ошибка при загрузке")
    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрервано пользователем")
    except Exception as e:
        print(f"\nОшибка: {e}")