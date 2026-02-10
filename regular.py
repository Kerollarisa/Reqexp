from pprint import pprint
import csv
import re

# Читаем адресную книгу в формате CSV в список contacts_list[citation:2][citation:6]
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Выводим исходные данные для проверки
print("Исходные данные:")
pprint(contacts_list)

# TODO 1: выполните пункты 1-3 ДЗ

def normalize_fio(contact):
    """Нормализация ФИО - помещает фамилию, имя и отчество в правильные поля[citation:4]"""
    # Объединяем первые три элемента (ФИО)
    fio_str = " ".join(contact[:3])
    # Разбиваем на части
    fio_parts = fio_str.split()
    
    # Заполняем фамилию, имя, отчество
    if len(fio_parts) >= 1:
        contact[0] = fio_parts[0]  # lastname
    if len(fio_parts) >= 2:
        contact[1] = fio_parts[1]  # firstname
    if len(fio_parts) >= 3:
        contact[2] = fio_parts[2]  # surname
    elif len(fio_parts) == 2:
        contact[2] = ""  # если отчества нет
    
    return contact

def normalize_phone(phone):
    """Приведение телефонов к формату +7(999)999-99-99[citation:1][citation:4]"""
    if not phone:
        return ""
    
    # Извлекаем все цифры из номера
    digits = re.sub(r'\D', '', phone)
    
    # Проверяем, является ли номер российским (начинается с 7 или 8)
    if digits.startswith('7') or digits.startswith('8'):
        # Оставляем только последние 10 цифр для основного номера
        if len(digits) >= 11:
            main_digits = digits[-10:]
        else:
            main_digits = digits
        
        # Форматируем основной номер
        formatted = f"+7({main_digits[:3]}){main_digits[3:6]}-{main_digits[6:8]}-{main_digits[8:]}"
        
        # Проверяем наличие добавочного номера
        if len(digits) > 10:
            # Ищем добавочный номер в исходной строке
            ext_match = re.search(r'доб\.?\s*(\d+)', phone, re.IGNORECASE)
            if ext_match:
                ext_number = ext_match.group(1)
                formatted += f" доб.{ext_number}"
            elif len(digits) > 10:
                # Если добавочный не найден по шаблону, но цифр больше 10
                ext_digits = digits[10:] if digits.startswith('7') else digits[11:]
                if ext_digits:
                    formatted += f" доб.{ext_digits}"
        
        return formatted
    else:
        # Если номер не российский, возвращаем как есть (или можно обработать иначе)
        return phone

def merge_contacts(contact1, contact2):
    """Объединение двух записей о человеке"""
    merged = contact1.copy()
    for i in range(len(contact1)):
        if not contact1[i] and contact2[i]:
            merged[i] = contact2[i]
    return merged

# Основная обработка данных
def process_contacts(contacts):
    """Обработка всего списка контактов"""
    # Шаг 1: Нормализация ФИО и телефонов для всех записей (кроме заголовка)
    for i in range(1, len(contacts)):
        contacts[i] = normalize_fio(contacts[i])
        # Номер телефона находится в 5-м индексе (с учетом 0-индексации)
        if len(contacts[i]) > 5:
            contacts[i][5] = normalize_phone(contacts[i][5])
    
    # Шаг 2: Объединение дублирующихся записей
    # Используем словарь для группировки по фамилии и имени[citation:7]
    contacts_dict = {}
    for contact in contacts[1:]:  # Пропускаем заголовок
        key = (contact[0], contact[1])  # Ключ: фамилия и имя
        if key in contacts_dict:
            # Объединяем с существующей записью
            contacts_dict[key] = merge_contacts(contacts_dict[key], contact)
        else:
            contacts_dict[key] = contact
    
    # Шаг 3: Формируем итоговый список (заголовок + обработанные данные)
    result = [contacts[0]]  # Заголовок
    result.extend(list(contacts_dict.values()))
    
    return result

# Обрабатываем контакты
processed_contacts = process_contacts(contacts_list)

print("\nОбработанные данные:")
pprint(processed_contacts)

# TODO 2: сохраните получившиеся данные в другой файл
# код для записи файла в формате CSV[citation:2][citation:6][citation:7]
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(processed_contacts)

print(f"\nДанные сохранены в файл 'phonebook.csv'")
print(f"Обработано записей: {len(processed_contacts) - 1}")