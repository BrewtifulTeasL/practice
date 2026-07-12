from fastmcp import FastMCP
import os

mcp = FastMCP("File access server")


@mcp.tool
def list_file(folder: str) -> list:
    """Возвращает список файлов в папке"""
    return os.listdir(folder)


@mcp.tool
def read_file(folder: str, filename: str) -> str:
    """Читает содержимое текстового файла по имени"""
    paths = os.path.join(folder, filename)
    with open(paths, 'r', encoding="utf-8") as a:
        return a.read()

if __name__ == "__main__":
    mcp.run()