import subprocess
from pathlib import Path
from datetime import datetime

# =====================================
# НАСТРОЙКИ
# =====================================

GITHUB_REPO="https://github.com/zubludok/minecraft_pmmp_5_44_3_fallingdirt.git"
BRANCH="main"
COMMIT_PREFIX="Auto update"

# =====================================
# ОСНОВНОЙ КОД
# =====================================

FOLDER=Path(__file__).resolve().parent

def git(*args):
    result=subprocess.run(
        ["git",*args],
        cwd=FOLDER,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode!=0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())

    return result.stdout.strip()


def main():
    print("=== GitHub Auto Push ===")
    print(f"Папка: {FOLDER}")

    # Проверяем Git
    try:
        git("--version")
    except Exception:
        print("ОШИБКА: Git не найден в PATH!")
        return

    # Инициализация репозитория
    if not (FOLDER/".git").exists():
        print("Инициализация Git...")
        git("init","-b",BRANCH)

    # Устанавливаем ветку
    git("branch","-M",BRANCH)

    # Настраиваем репозиторий
    remotes=git("remote")

    if "origin" in remotes.splitlines():
        git("remote","set-url","origin",GITHUB_REPO)
    else:
        git("remote","add","origin",GITHUB_REPO)

    # Добавляем все локальные изменения
    print("Добавление файлов...")
    git("add","-A")

    # Проверяем изменения
    result=subprocess.run(
        ["git","diff","--cached","--quiet"],
        cwd=FOLDER
    )

    if result.returncode==0:
        print("Новых изменений нет.")
    elif result.returncode==1:
        # Создаём коммит
        commit_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message=f"{COMMIT_PREFIX} {commit_time}"

        print("Создание коммита...")
        git("commit","-m",message)
    else:
        raise RuntimeError("Не удалось проверить локальные изменения.")

    # Получаем актуальную информацию о GitHub
    print("Подготовка отправки...")
    git("fetch","origin")

    # Принудительно заменяем удалённую ветку локальной
    print("Принудительная отправка на GitHub...")
    git("push","--force","-u","origin",BRANCH)

    print("\nУСПЕШНО! GitHub обновлён локальной версией.")
    print("Удалённая ветка:",BRANCH)


if __name__=="__main__":
    try:
        main()
    except Exception as e:
        print(f"\nОШИБКА: {e}")

    input("\nНажми Enter для выхода...")