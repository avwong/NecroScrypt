"""Ejecuta el Python generado por NecroScrypt con un saldo de maná."""

import ast
import sys
import traceback


MANA_MAXIMO = 100
COSTO_LLAMADA = 5
GANANCIA_OPERACION = 1
GANANCIA_ASIGNACION = 1


class OutOfManaError(Exception):
    """El saldo llegó a cero y la ejecución debe detenerse."""


class TransformadorMana(ast.NodeTransformer):
    """Agrega llamadas al gestor de maná en el AST de Python."""

    def crear_llamada(self, nombre, argumentos):
        funcion = ast.Name(id=nombre, ctx=ast.Load())
        return ast.Call(func=funcion, args=argumentos, keywords=[])

    def visit_Call(self, nodo):
        self.generic_visit(nodo)
        # Python evalúa los argumentos antes de entrar en la función auxiliar.
        linea = ast.Constant(value=nodo.lineno)
        nodo.args = [linea, nodo.func] + nodo.args
        nodo.func = ast.Name(id="_mana_llamar", ctx=ast.Load())
        return nodo

    def registrar_operacion(self, nodo):
        self.generic_visit(nodo)
        llamada = self.crear_llamada("_mana_registrar_operacion", [nodo])
        return ast.copy_location(llamada, nodo)

    visit_BinOp = registrar_operacion
    visit_Compare = registrar_operacion
    visit_BoolOp = registrar_operacion

    def visit_Assign(self, nodo):
        self.generic_visit(nodo)
        ganancia = ast.Constant(value=GANANCIA_ASIGNACION)
        llamada = self.crear_llamada("_mana_recargar", [ganancia])
        recarga = ast.copy_location(ast.Expr(value=llamada), nodo)
        return [nodo, recarga]


def ejecutar_archivo(ruta):
    """Ejecuta un .py transpilado y devuelve el saldo final de maná."""
    with open(ruta, "r", encoding="utf-8") as archivo:
        codigo = archivo.read()

    ruta = str(ruta)
    arbol = ast.parse(codigo, filename=ruta)
    arbol = TransformadorMana().visit(arbol)
    ast.fix_missing_locations(arbol)

    mana = {"saldo": MANA_MAXIMO}

    def recargar(ganancia):
        mana["saldo"] = min(MANA_MAXIMO, mana["saldo"] + ganancia)

    def registrar_operacion(resultado):
        recargar(GANANCIA_OPERACION)
        return resultado

    def llamar(linea, funcion, /, *argumentos, **argumentos_con_nombre):
        mana["saldo"] = max(0, mana["saldo"] - COSTO_LLAMADA)
        if mana["saldo"] == 0:
            raise OutOfManaError(f"{ruta}, línea {linea}: maná agotado (0).")
        return funcion(*argumentos, **argumentos_con_nombre)

    # El prefijo _ evita choques con los identificadores de NecroScrypt.
    entorno = {
        "__name__": "__main__",
        "__file__": ruta,
        "_mana_llamar": llamar,
        "_mana_registrar_operacion": registrar_operacion,
        "_mana_recargar": recargar,
    }
    programa = compile(arbol, ruta, "exec")
    exec(programa, entorno)
    return mana["saldo"]


def main():
    if len(sys.argv) != 2:
        print("Uso: python interprete_mana.py <archivo.py>", file=sys.stderr)
        return 2

    ruta = sys.argv[1]
    try:
        ejecutar_archivo(ruta)
    except (OutOfManaError, OSError, SyntaxError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (ArithmeticError, EOFError, LookupError, TypeError, ValueError, NameError) as error:
        lineas = [
            marco.lineno for marco in traceback.extract_tb(error.__traceback__)
            if marco.filename == ruta
        ]
        ubicacion = f"{ruta}, línea {lineas[-1]}" if lineas else ruta
        print(f"{ubicacion}: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
