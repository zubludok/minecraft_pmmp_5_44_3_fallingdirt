import urllib.request
import zipfile
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

REPO="zubludok/minecraft_pmmp_5_44_3_fallingdirt"
BRANCH="main"

TARGET=Path(__file__).resolve().parent
URL=f"https://codeload.github.com/{REPO}/zip/refs/heads/{BRANCH}"

def main():
    print("Получение обновления с GitHub...")

    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp)
        archive=temp/"update.zip"

        request=urllib.request.Request(
            URL,
            headers={"User-Agent":"Python GitHub Updater"}
        )

        with urllib.request.urlopen(request,timeout=60) as response:
            archive.write_bytes(response.read())

        print("Архив загружен. Распаковка...")

        with zipfile.ZipFile(archive,"r") as z:
            for info in z.infolist():
                path=Path(info.filename)
                if path.is_absolute() or ".." in path.parts:
                    raise RuntimeError("Обнаружен небезопасный путь в архиве")
            z.extractall(temp/"source")

        source_dir=temp/"source"
        roots=list(source_dir.iterdir())

        if len(roots)!=1 or not roots[0].is_dir():
            raise RuntimeError("Не удалось определить папку репозитория")

        source=roots[0]

        backup=TARGET.parent/(
            TARGET.name+"_backup_"+
            datetime.now().strftime("%Y%m%d_%H%M%S")
        )

        replaced=0
        copied=0

        print("Обновление файлов...")

        for file in source.rglob("*"):
            if not file.is_file():
                continue

            relative=file.relative_to(source)

            if ".git" in relative.parts:
                continue

            destination=TARGET/relative

            if destination.exists():
                backup_file=backup/relative
                backup_file.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(destination,backup_file)
                replaced+=1

            destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(file,destination)
            copied+=1

        print()
        print("Обновление завершено!")
        print(f"Всего файлов: {copied}")
        print(f"Заменено файлов: {replaced}")

        if replaced:
            print(f"Резервная копия: {backup}")

        print()
        print("Лишние локальные файлы не удалялись.")

if __name__=="__main__":
    try:
        main()
    except Exception as error:
        print()
        print("ОШИБКА:",error)

    input("\nНажми Enter для выхода...")