from fastmcp import FastMCP

#mcp=FastMCP(name="abadIA", instructions="Permite jugar a una emulación del videojuego clásico La abadía del crimen ")
mcp=FastMCP(name="test", instructions="prueba claude y mcp server en wsl+podman")

@mcp.tool()
def greet(name: str) -> str:
    return "hola "+name;

if __name__ == "__main__":
#    context.abadIA = AbadIA()
    mcp.run()
#    mcp.run(transport="streamable-http", host="0.0.0.0", port=4477)
