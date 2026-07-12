from fastmcp import FastMCP

mcp = FastMCP("Math helper server")


@mcp.tool
def degree(a: float, b: float) -> float:
    """Возводит a в степень b"""
    return a ** b


@mcp.tool
def multiply_list(a: list[float]) -> float:
    """Возвращает произведение всех чисел в списке"""
    result = 1
    for i in a:
        result *= i
    return result

if __name__ == "__main__":
    mcp.run()