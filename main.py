import os
import sys
import database as db
import audio_processor as ap

def _ensure_file(path, label):
    if not path or not path.strip():
        print(f"Путь к {label} не указан.")
        return False
    path = path.strip()
    if not os.path.isfile(path):
        print(f"Файл не найден: {path}")
        return False
    return True

def action_add_species():
    print("\n--- Внесение нового вида птиц ---")
    name = input("Введите название вида: ").strip()
    if not name:
        print("Название вида не может быть пустым.")
        return
    path = input("Введите путь к аудиофайлу шаблона пения: ").strip()
    if not _ensure_file(path, "шаблону"):
        return
    try:
        ap.load_audio(path)
    except Exception as e:
        print(f"Ошибка при загрузке аудио: {e}")
        return
    db.add_species(name, path)
    print(f"Вид «{name}» и шаблон добавлены в базу данных.")

def action_list_species_and_birds():
    print("\n--- Просмотр видов и птиц ---")
    species_list = db.get_all_species()
    if not species_list:
        print("В базе данных пока нет видов птиц.")
        return
    print("Внесённые виды птиц:")
    for i, s in enumerate(species_list, 1):
        print(f"  {i}) {s}")
    choice = input("Введите номер вида для просмотра птиц (или Enter для выхода): ").strip()
    if not choice:
        return
    try:
        idx = int(choice)
    except ValueError:
        print("Введите число.")
        return
    if idx < 1 or idx > len(species_list):
        print("Нет вида с таким номером.")
        return
    species_name = species_list[idx - 1]
    birds = db.get_birds_by_species(species_name)
    print(f"\nПтицы вида «{species_name}»:")
    if not birds:
        print("  (нет записей)")
        return
    for b in birds:
        print(f"  — {b['name']}, место: {b['location']}, аудио: {b['audio_path']}")

def action_add_bird():
    print("\n--- Внесение птицы в базу данных ---")
    species_list = db.get_all_species()
    if not species_list:
        print("Сначала добавьте хотя бы один вид птиц.")
        return
    print("Выберите вид птицы:")
    for i, s in enumerate(species_list, 1):
        print(f"  {i}) {s}")
    choice = input("Введите номер вида: ").strip()
    if not choice:
        return
    try:
        idx = int(choice)
    except ValueError:
        print("Введите число.")
        return
    if idx < 1 or idx > len(species_list):
        print("Нет вида с таким номером.")
        return
    species_name = species_list[idx - 1]
    name = input("Введите имя птицы: ").strip()
    if not name:
        print("Имя птицы не может быть пустым.")
        return
    location = input("Введите место записи голоса: ").strip()
    path = input("Введите путь к аудиофайлу с записью голоса: ").strip()
    if not _ensure_file(path, "аудиофайлу"):
        return
    try:
        ap.load_audio(path)
    except Exception as e:
        print(f"Ошибка при загрузке аудио: {e}")
        return
    db.add_bird(name, species_name, location, path)
    print(f"Птица «{name}» добавлена в базу данных.")

def action_recognize():
    print("\n--- Распознавание птицы по голосу ---")
    species_name = input("Введите название вида птицы: ").strip()
    if not species_name:
        print("Название вида не указано.")
        return
    template_path = db.get_template_path(species_name)
    if not template_path:
        print(f"Вид «{species_name}» не найден в базе данных.")
        return
    if not os.path.isfile(template_path):
        print(f"Файл шаблона не найден: {template_path}")
        return
    audio_path = input("Введите путь к аудиофайлу с записью голоса: ").strip()
    if not _ensure_file(audio_path, "аудиофайлу"):
        return
    birds = db.get_birds_by_species(species_name)
    if not birds:
        print(f"В базе нет птиц вида «{species_name}». Некого с чем сравнивать.")
        return
    try:
        template_feat = ap.get_template_features(template_path)
    except Exception as e:
        print(f"Ошибка загрузки шаблона: {e}")
        return
    try:
        input_seg = ap.get_best_segment_from_audio(audio_path, template_feat)
    except Exception as e:
        print(f"Ошибка обработки аудио: {e}")
        return
    if input_seg is None:
        print("Не удалось найти подходящий отрезок в аудиофайле.")
        return
    best_name = None
    best_score = float("-inf")
    for b in birds:
        apath = b["audio_path"]
        if not os.path.isfile(apath):
            continue
        try:
            bird_seg = ap.get_best_segment_from_audio(apath, template_feat)
        except Exception:
            continue
        if bird_seg is None:
            continue
        score = ap.compare_segments(input_seg, bird_seg)
        if score > best_score:
            best_score = score
            best_name = b["name"]
    if best_name is None:
        print("Не удалось сравнить запись ни с одной птицей из базы.")
        return
    print(f"Наиболее похожий голос у птицы: {best_name}")

def main():
    while True:
        print("\n" + "=" * 50)
        print("Распознавание птиц по голосу")
        print("=" * 50)
        print("1) Внести новый вид птиц")
        print("2) Просмотр видов и списка птиц по виду")
        print("3) Внести птицу в базу данных")
        print("4) Распознать птицу по голосу")
        print("0) Выход")
        print("=" * 50)
        choice = input("Выберите действие: ").strip()
        if choice == "0":
            print("До свидания.")
            sys.exit(0)
        if choice == "1":
            action_add_species()
        elif choice == "2":
            action_list_species_and_birds()
        elif choice == "3":
            action_add_bird()
        elif choice == "4":
            action_recognize()
        else:
            print("Неверный пункт меню. Введите 0, 1, 2, 3 или 4.")

if __name__ == "__main__":
    main()