"""
Программа для загрузки картинок котиков на Яндекс.Диск
Группа: pd-140
"""

import requests
import json


def upload_to_yandex_directly(token, data, yandex_path, content_type='image/jpeg'):
    """
    Загружает данные напрямую на Яндекс.Диск без сохранения локально
    """
    headers = {'Authorization': f'OAuth {token}'}

    print(f"📤 Загружаю: {yandex_path}")
    print(f"📏 Размер данных: {len(data)} байт")
    print(f"📄 Content-Type: {content_type}")

    # 1. Получаем ссылку для загрузки
    params = {'path': yandex_path, 'overwrite': 'true'}
    response = requests.get(
        'https://cloud-api.yandex.net/v1/disk/resources/upload',
        headers=headers,
        params=params
    )

    print(f"🔗 Статус получения ссылки: {response.status_code}")

    if response.status_code != 200:
        print(f"❌ Ошибка получения ссылки: {response.status_code}")
        print(f"📋 Ответ API: {response.text[:100]}...")  # первые 100 символов
        return False

    upload_url = response.json()['href']
    print(f"🔗 Ссылка для загрузки получена")

    # 2. Загружаем данные напрямую (без сохранения файла)
    upload_headers = {'Content-Type': content_type}
    upload_response = requests.put(
        upload_url,
        data=data,
        headers=upload_headers
    )

    print(f"📤 Статус загрузки: {upload_response.status_code}")

    if upload_response.status_code == 201:
        print(f"✅ Успешно загружено: {yandex_path}")
        return True
    else:
        print(f"❌ Ошибка загрузки: {upload_response.status_code}")
        print(f"📋 Ответ: {upload_response.text[:100]}...")
        return False


def main():
    """Основная функция программы"""

    print("=" * 50)
    print("🐱 ПРОГРАММА: КОТИКИ НА ЯНДЕКС.ДИСК")
    print("=" * 50)

    # 1. Получаем картинку котика
    text = input('\nВведите, что хочет сказать вам котик! ')
    url = f'https://cataas.com/cat/says/{text}'

    print(f"\n🔍 Запрашиваю картинку...")
    print(f"🌐 URL: {url}")

    response = requests.get(url)

    print(f"📡 Статус получения картинки: {response.status_code}")

    if response.status_code != 200:
        print(f"❌ Ошибка при получении картинки")
        return

    # Диагностическая информация
    print(f"📏 Размер картинки: {len(response.content)} байт")
    print(f"📄 Content-Type от API: {response.headers.get('Content-Type')}")

    # Проверяем, что это действительно картинка
    if len(response.content) < 100:
        print("⚠️  Внимание: картинка слишком маленькая, возможно ошибка")

    if 'image' not in response.headers.get('Content-Type', ''):
        print("⚠️  Внимание: ответ не похож на картинку")

    # 2. Подготавливаем данные
    safe_text = text.replace(' ', '_').replace('/', '_').replace('\\', '_')
    filename = f"{safe_text}.jpg"
    json_filename = f"{safe_text}_info.json"

    print(f"\n📁 Имена файлов:")
    print(f"  Картинка: {filename}")
    print(f"  Информация: {json_filename}")

    # 3. Получаем токен Яндекс.Диска
    token = input('\n🔑 Введите токен Яндекс.Диска: ')
    headers = {'Authorization': f'OAuth {token}'}

    # 4. Проверяем токен
    print(f"\n🔐 Проверяю токен...")
    test_response = requests.get(
        'https://cloud-api.yandex.net/v1/disk',
        headers=headers
    )

    if test_response.status_code != 200:
        print(f"❌ Неверный токен! Статус: {test_response.status_code}")
        print("\n💡 Как получить токен:")
        print("1. Перейди: https://yandex.ru/dev/disk/poligon/")
        print("2. Нажми 'Получить OAuth-токен'")
        print("3. Авторизуйся и скопируй токен")
        return

    print("✅ Токен рабочий!")

    # 5. Создаем папку на Яндекс.Диске
    group_name = "pd-140"
    print(f"\n📂 Создаю папку '{group_name}' на Яндекс.Диске...")

    params = {'path': group_name}
    response_folder = requests.put(
        'https://cloud-api.yandex.net/v1/disk/resources',
        headers=headers,
        params=params
    )

    print(f"📁 Статус создания папки: {response_folder.status_code}")

    if response_folder.status_code not in [201, 409]:
        print(f"❌ Ошибка создания папки: {response_folder.status_code}")
        return

    print(f"✅ Папка '{group_name}' создана/уже существует")

    # 6. Загружаем картинку
    print(f"\n⬆️  Загружаю картинку на Яндекс.Диск...")
    image_uploaded = upload_to_yandex_directly(
        token=token,
        data=response.content,
        yandex_path=f"{group_name}/{filename}",
        content_type='image/jpeg'
    )

    # 7. Создаем и загружаем JSON
    print(f"\n📝 Создаю информацию о файле...")
    info = {
        'text': text,
        'filename': filename,
        'size_bytes': len(response.content),
        'content_type': response.headers.get('Content-Type'),
        'group': group_name
    }

    json_data = json.dumps(info, ensure_ascii=False, indent=2).encode('utf-8')

    print(f"\n⬆️  Загружаю информацию о файле...")
    json_uploaded = upload_to_yandex_directly(
        token=token,
        data=json_data,
        yandex_path=f"{group_name}/{json_filename}",
        content_type='application/json'
    )

    # 8. Итог
    print("\n" + "=" * 50)
    print("🎯 РЕЗУЛЬТАТ:")
    print("=" * 50)

    if image_uploaded and json_uploaded:
        print("✅ ВСЁ УСПЕШНО ЗАГРУЖЕНО!")
        print(f"\n📊 Детали:")
        print(f"  Папка: {group_name}/")
        print(f"  Картинка: {group_name}/{filename}")
        print(f"  Информация: {group_name}/{json_filename}")
        print(f"  Размер картинки: {len(response.content)} байт")

        print(f"\n💡 Проверь на Яндекс.Диске:")
        print(f"  1. Открой https://disk.yandex.ru")
        print(f"  2. Найди папку '{group_name}'")
        print(f"  3. Внутри должны быть 2 файла")
    else:
        print("⚠️  Есть проблемы с загрузкой")
        print(f"  Картинка: {'✅' if image_uploaded else '❌'}")
        print(f"  JSON: {'✅' if json_uploaded else '❌'}")

    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🚫 Программа прервана")
    except Exception as e:
        print(f"\n💥 Неожиданная ошибка: {e}")