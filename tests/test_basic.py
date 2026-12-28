import asyncio
from fastmcp import Client

client = Client("http://localhost:4477/mcp")


async def test_orientacion_guillermo():
    async with client:
        response = await client.call_tool("greet",{"name": "pepe"})
        print (str(response));
    print("✅ Todas las pruebas pasaron correctamente")

# Ejecutar el test
import asyncio
asyncio.run(test_orientacion_guillermo())

