import requests
import json


# Загружает файл на Яндекс.Диск
def upload_file(token, file_data, file_path, content_type='image/jpeg'):
    auth_header = {'Authorization': f'OAuth {token}'}

    # Получаем ссылку для загрузки
    params = {'path': file_path, 'overwrite': 'true'}
    link_response = requests.get(
        'https://cloud-api.yandex.net/v1/disk/resources/upload',
        headers=auth_header,
        params=params
    )

    if link_response.status_code != 200:
        print(f"Ошибка получения ссылки: {link_response.status_code}")
        return False

    upload_url = link_response.json()['href']

    # Отправляем файл
    upload_headers = {'Content-Type': content_type}
    upload_result = requests.put(upload_url, data=file_data, headers=upload_headers)

    return upload_result.status_code == 201


# Проверяет токен Яндекс.Диска
def check_token(token):
    try:
        auth_header = {'Authorization': f'OAuth {token}'}
        response = requests.get('https://cloud-api.yandex.net/v1/disk', headers=auth_header, timeout=5)
        return response.status_code == 200
    except:
        return False


# Создает папку на Яндекс.Диске
def create_folder(token, folder_name):
    auth_header = {'Authorization': f'OAuth {token}'}
    params = {'path': folder_name}
    response = requests.put('https://cloud-api.yandex.net/v1/disk/resources', headers=auth_header, params=params)
    return response.status_code in [201, 409]


# Подготавливает текст для имени файла
def prepare_filename(text):
    result = ""
    for char in text:
        if char.isalnum() or char in ' -_':
            result += char
        else:
            result += '_'
    return result.replace(' ', '_').strip('_')


def main():
    print("Загрузчик картинок с котиками на Яндекс.Диск")
    print("=" * 50)

    # Запрашиваем текст для картинки
    user_text = input("\nТекст для картинки: ").strip()
    if not user_text:
        print("Текст не может быть пустым")
        return

    # Получаем картинку
    print("\nПолучаю картинку...")
    image_url = f'https://cataas.com/cat/says/{user_text}'
    image_response = requests.get(image_url)

    if image_response.status_code != 200:
        print("Ошибка загрузки картинки")
        return

    image_size = len(image_response.content)
    print(f"Размер картинки: {image_size} байт")

    # Запрашиваем токен Яндекс.Диска
    print("\n" + "-" * 50)
    token = input("Токен Яндекс.Диска: ").strip()
    if not token:
        print("Требуется токен")
        return

    # Проверяем токен
    print("\nПроверка токена...")
    if not check_token(token):
        print("Неверный токен")
        print("Получить токен: https://yandex.ru/dev/disk/poligon/")
        return
    print("Токен рабочий")

    # Создаем папку с фиксированным названием
    folder_name = "PD-140"
    print(f"\nСоздаю папку '{folder_name}'...")
    if not create_folder(token, folder_name):
        print("Ошибка создания папки")
        return

    # Готовим имена файлов
    clean_text = prepare_filename(user_text)
    image_name = f"{clean_text}.jpg"
    info_name = f"{clean_text}_info.json"

    print(f"\nКартинка: {image_name}")
    print(f"Информация: {info_name}")

    # Загружаем картинку
    print("\nЗагрузка картинки...")
    image_path = f"{folder_name}/{image_name}"
    image_success = upload_file(token, image_response.content, image_path)

    # Загружаем информацию
    if image_success:
        file_info = {
            'text': user_text,
            'image_file': image_name,
            'file_size': image_size,
            'folder': folder_name
        }

        json_data = json.dumps(file_info, ensure_ascii=False).encode('utf-8')
        info_path = f"{folder_name}/{info_name}"

        print("Загрузка информации...")
        info_success = upload_file(token, json_data, info_path, 'application/json')
    else:
        info_success = False

    # Результат
    print("\n" + "=" * 50)
    print("Результат:")
    print("-" * 50)

    if image_success and info_success:
        print("Файлы загружены")
        print(f"Папка: {folder_name}/")
        print(f"Картинка: {image_name}")
        print(f"Информация: {info_name}")
    elif image_success:
        print("Загружена только картинка")
    elif info_success:
        print("Загружена только информация")
    else:
        print("Файлы не загружены")

    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрервано")
    except requests.exceptions.ConnectionError:
        print("\nНет подключения")
    except Exception as e:
        print(f"\nОшибка: {e}")