import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import shutil
import re

# First version

def choose_folder():
    folder_selected = filedialog.askdirectory()
    if folder_selected:
        folder_var.set(folder_selected)

def move_files_to_other_maps():
    """Кнопка 1: Собирает файлы, LightMix остаются, остальные → Other maps"""
    src_folder = Path(folder_var.get())
    if not src_folder.exists():
        messagebox.showerror("Ошибка", "Сначала выберите папку!")
        return

    new_folder_name = new_folder_var.get().strip() or "Collected"
    base_folder = src_folder / new_folder_name
    base_folder.mkdir(exist_ok=True)

    other_maps_folder = base_folder / "Other maps"
    other_maps_folder.mkdir(exist_ok=True)

    files = list(src_folder.glob("*.jpg")) + list(src_folder.glob("*.png"))
    moved = 0

    for file in files:
        if "interactive lightmix" in file.name.lower():
            dest = base_folder / file.name
        else:
            dest = other_maps_folder / file.name

        dest = _unique_name(dest)
        shutil.move(str(file), str(dest))
        moved += 1

    messagebox.showinfo("Готово", f"Файлы перемещены в '{new_folder_name}'. "
                                  "LightMix остались в корне, остальные → 'Other maps'.")

def move_and_sort_files():
    """Кнопка 2: Собирает все файлы, LightMix остаются, остальные сортируются по номерам"""
    src_folder = Path(folder_var.get())
    if not src_folder.exists():
        messagebox.showerror("Ошибка", "Сначала выберите папку!")
        return

    new_folder_name = new_folder_var.get().strip() or "Collected"
    base_folder = src_folder / new_folder_name
    base_folder.mkdir(exist_ok=True)

    files = list(src_folder.glob("*.jpg")) + list(src_folder.glob("*.png"))
    moved_files = []

    for file in files:
        dest = base_folder / file.name
        dest = _unique_name(dest)
        shutil.move(str(file), str(dest))
        moved_files.append(dest)

    pattern_end6 = re.compile(r"(\d{6})$")

    for file in moved_files:
        if "interactive lightmix" in file.name.lower():
            continue

        m = pattern_end6.search(file.stem)
        if not m:
            continue
        two = m.group(1)[:2]
        target_folder = base_folder / two
        target_folder.mkdir(exist_ok=True)

        dest = target_folder / file.name
        dest = _unique_name(dest)
        shutil.move(str(file), str(dest))

    messagebox.showinfo("Готово", f"Файлы перемещены и рассортированы в '{new_folder_name}'.")

def revert_or_sort_lightmix():
    """Кнопка 3: В зависимости от состояния выполняет разные действия"""
    src_folder = Path(folder_var.get())
    if not src_folder.exists():
        messagebox.showerror("Ошибка", "Сначала выберите папку!")
        return

    new_folder_name = new_folder_var.get().strip() or "Collected"
    base_folder = src_folder / new_folder_name

    if not base_folder.exists():
        messagebox.showerror("Ошибка", "Новая папка не найдена!")
        return

    other_maps_folder = base_folder / "Other maps"
    subfolders = [f for f in base_folder.iterdir() if f.is_dir() and f.name.isdigit()]

    if other_maps_folder.exists():
        # Кнопка 1: переместить все файлы в корень и удалить пустую Other maps
        files_to_move = list(other_maps_folder.glob("*.*"))
        for file in files_to_move:
            dest = base_folder / file.name
            dest = _unique_name(dest)
            shutil.move(str(file), str(dest))
        other_maps_folder.rmdir()  # удаляем пустую папку
        messagebox.showinfo("Готово", "Все файлы из 'Other maps' возвращены в корень новой папки.")
    elif subfolders:
        # Кнопка 2: сортируем LightMix по папкам
        pattern_end6 = re.compile(r"(\d{6})$")
        lightmix_files = [f for f in base_folder.glob("*.*") if "interactive lightmix" in f.name.lower()]
        moved = 0
        for file in lightmix_files:
            m = pattern_end6.search(file.stem)
            if not m:
                continue
            two = m.group(1)[:2]
            target_folder = base_folder / two
            target_folder.mkdir(exist_ok=True)
            dest = target_folder / file.name
            dest = _unique_name(dest)
            shutil.move(str(file), str(dest))
            moved += 1
        messagebox.showinfo("Готово", f"LightMix файлы рассортированы по папкам ({moved} файлов).")
    else:
        messagebox.showinfo("Инфо", "Нечего делать: нет 'Other maps' или папок с номерами.")

def _unique_name(dest: Path) -> Path:
    """Добавляет счётчик к имени, чтобы не перезаписывать существующие файлы."""
    stem, ext = dest.stem, dest.suffix
    i = 1
    new_dest = dest
    while new_dest.exists():
        new_dest = dest.with_name(f"{stem} ({i}){ext}")
        i += 1
    return new_dest

# --- GUI ---
root = tk.Tk()
root.title("Image Collector & Sorter")
root.geometry("600x380")

folder_var = tk.StringVar()
new_folder_var = tk.StringVar(value="NewFolder")

tk.Label(root, text="Выбранная исходная папка:").pack(pady=5)
tk.Entry(root, textvariable=folder_var, width=60).pack(pady=5)
tk.Button(root, text="Выбрать папку", command=choose_folder).pack(pady=5)

tk.Label(root, text="Название новой папки:").pack(pady=5)
tk.Entry(root, textvariable=new_folder_var, width=40).pack(pady=5)

tk.Button(root, text="Кнопка 1: Собрать файлы (LightMix остаются, остальные → Other maps)",
          command=move_files_to_other_maps,
          height=2, width=60).pack(pady=8)

tk.Button(root, text="Кнопка 2: Собрать и отсортировать (LightMix остаются в корне)",
          command=move_and_sort_files,
          height=2, width=60).pack(pady=8)

tk.Button(root, text="Кнопка 3: Восстановить/Сортировать LightMix",
          command=revert_or_sort_lightmix,
          height=2, width=60).pack(pady=8)

root.mainloop()
