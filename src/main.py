from pathlib import Path
import hashlib
import shutil

# ===== Блок входящей информации =====
# Путь к родительскому каталогу
working_path = Path(r"Z:\Конструкторский отдел\Личные папки\Зимаков\Для НЖК\2 Итерация")

# Имена папок в родительском каталоге
origin = working_path / "ekb" # Эталон
to_check = working_path / "nzhk" # Подозреваемый

# Имена папок для записи отличий
diff_origin = working_path / "only_in_ekb" # Папка уникальных файлов эталона
diff_to_check = working_path / "only_in_nzhk" # Папка уникальных файлов подозреваемого
# ====================================

shutil.rmtree(diff_origin, ignore_errors=True)
shutil.rmtree(diff_to_check, ignore_errors=True)

diff_origin.mkdir()
diff_to_check.mkdir()


def file_hash(path, chunk_size=8192):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def collect_hashes(root):
    files = [f for f in root.rglob("*") if f.is_file() and f.suffix.lower() == ".pdf"]
    total = len(files)
    
    hashes = {}
    for i, f in enumerate(files, 1):
        print(
            f"\r{root.name}: {i}/{total} "
            f"({i * 100 // total}%)  {f.name[:50]:50}",
            end="",
            flush=True
        )

        h = file_hash(f)
        hashes.setdefault(h, []).append(f)
    
    print()
    return hashes


def copy_with_structure(src_file, base_dir, dest_root):
    rel = src_file.relative_to(base_dir)
    dest = dest_root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_file, dest)


print("Запущен анализ архивов")

origin_hashes = collect_hashes(origin)
check_hashes = collect_hashes(to_check)

origin_set = set(origin_hashes)
check_set = set(check_hashes)

origin_only = origin_set - check_set
check_only = check_set - origin_set

copy_list = []

for h in origin_only:
    copy_list.extend((f, origin, diff_origin) for f in origin_hashes[h])


for h in check_only:
    copy_list.extend((f, to_check, diff_to_check) for f in check_hashes[h])
    
total = len(copy_list)

for i, (src, base, dst) in enumerate(copy_list, 1):
    print(f"\rКопирование: {i}/{total}", end="", flush=True)
    copy_with_structure(src, base, dst)

print("\n\n\nАнализ завершен!")
input("\nНажмите Enter для выхода...")
