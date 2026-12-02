"""
Transpilador de NecroScrypt.

Punto de entrada principal que orquesta las primeras fases del compilador/transpilador:
  1. Fase Léxica: El Explorador (Scanner) lee el archivo .ns y produce tokens.
  2. Fase Sintáctica: El Analizador (Parser) verifica la gramática y construye el ASA.
  3. Fase Semántica: El Verificador revisa nombres y tipos, y decora el ASA.
  4. Generación de Código: El Generador traduce el ASA decorado a un archivo .py.
  5. Manejo de Errores: Informa claramente cualquier error detectado en cada fase.
"""

import sys

from Analizador.analizador import Analizador
from Explorador.explorador import Explorador
from Generador.generador import GeneradorPython, escribir_archivo, ruta_salida
from Verificador.verificador import Verificador
from Verificador.pretty_print import PrettyPrintVisitor


def verificar_asa(asa):
    """
    Fase 3: verifica nombres y tipos del ASA y lo decora. Imprime la tabla
    de símbolos durante el recorrido, el ASA decorado al final y los errores
    semánticos si los hubo.

    Retorna:
        Verificador: El verificador, con sus errores y su tabla de símbolos.
    """
    print("Tabla de símbolos:")
    verificador = Verificador()
    verificador.verificar(asa)

    if len(verificador.errores) > 0:
        print(f"\nSe encontraron {len(verificador.errores)} errores semanticos:\n")
        for err in verificador.errores:
            print(f"  - {err}")
        print()

    print("Árbol de Sintaxis Abstracta decorado:")
    PrettyPrintVisitor().imprimir(asa)
    print()

    return verificador


def generar_codigo(asa, tabla, ruta_archivo):
    """
    Fase 4: traduce el ASA decorado a Python y escribe el archivo .py junto
    al archivo fuente.

    Argumentos:
        asa (NodoASA): Raíz del árbol ya verificado.
        tabla (TablaSimbolos): Tabla de símbolos del verificador.
        ruta_archivo (str): Ruta del archivo .ns de origen.

    Retorna:
        str: Ruta del archivo .py generado, o None si no se pudo generar.
    """
    ruta_python = ruta_salida(ruta_archivo)
    try:
        codigo = GeneradorPython(tabla).generar(asa)
        compile(codigo, ruta_python, "exec")
        escribir_archivo(ruta_python, codigo)
    except (NotImplementedError, SyntaxError, OSError) as error:
        print(f"Error: no se pudo generar '{ruta_python}'. {error}", file=sys.stderr)
        return None
    print(f"Código Python generado en '{ruta_python}'.")
    return ruta_python


def procesar_archivo(ruta_archivo):
    """
    Lee un archivo de código fuente NecroScrypt (.ns), realiza el análisis
    léxico y sintáctico, verifica el árbol y genera el archivo Python de salida.

    Argumentos:
        ruta_archivo (str): Ruta al archivo con extensión .ns.

    Retorna:
        str: Ruta del Python generado, o None si ocurrió un error.
    """
    
    # 1. Validar que la extensión sea .ns
    if not ruta_archivo.endswith(".ns"):
        print("Error: Se esperaba un archivo de NecroScrypt con extensión .ns.", file=sys.stderr)
        return None

    # 2. Leer el contenido del archivo de texto
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            fuente = f.read()
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{ruta_archivo}'.", file=sys.stderr)
        return None
    except (OSError, UnicodeError) as error:
        print(f"Error: No se pudo leer '{ruta_archivo}'. {error}", file=sys.stderr)
        return None

    # 3. Fase 1: Análisis Léxico (Explorador / Scanner)
    explorador = Explorador(fuente)
    tokens = explorador.escanear()

    # Informar si se encontraron errores léxicos
    if len(explorador.errores) > 0:
        print(f"Se encontraron {len(explorador.errores)} errores lexicos:\n")
        for err in explorador.errores:
            print(f"  - {err}")
        print()

    # 4. Fase 2: Análisis Sintáctico Analizador
    analizador = Analizador(tokens)
    asa = analizador.analizar()

    # Informar si se encontraron errores sintácticos
    if len(analizador.errores) > 0:
        print(f"Se encontraron {len(analizador.errores)} errores sintacticos:\n")
        for err in analizador.errores:
            print(f"  - {err}")
        print()

    # 5. Mostrar el Árbol de Sintaxis Abstracta (ASA) resultante
    print("Árbol de Sintaxis Abstracta (ASA):")
    asa.imprimir()

    # 6. Fases 3 y 4: solo se continúa si el código no tiene errores previos
    if len(explorador.errores) > 0 or len(analizador.errores) > 0:
        print("No se verifica ni se genera código mientras haya errores léxicos o sintácticos.")
        return None

    verificador = verificar_asa(asa)
    if verificador.errores:
        return None
    return generar_codigo(asa, verificador.tabla, ruta_archivo)


def main():
    if len(sys.argv) != 2:
        print("Uso: python transpilador.py <archivo.ns>", file=sys.stderr)
        return 2
    return 0 if procesar_archivo(sys.argv[1]) is not None else 1


if __name__ == "__main__":
    sys.exit(main())
