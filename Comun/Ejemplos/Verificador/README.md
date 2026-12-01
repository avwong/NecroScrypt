# Banco de pruebas del verificador semántico

Este banco de pruebas valida el comportamiento del
verificador semántico de NecroScrypt, la tabla de
símbolos y el decorado del ASA.

## Pruebas válidas

| Archivo | Objetivo | Resultado esperado |
|---|---|---|
| ambitos.ns | Variables globales, locales y bloques anidados | 19 11 |
| funciones.ns | Parámetros, retornos y ocultamiento de variables | 8 9 |
| tipos.ns | Inferencia de tipos, operaciones y fosas | 2.5 3 True NecroScrypt 3.5 |

## Pruebas inválidas

| Archivo | Error semántico esperado |
|---|---|
| alcance_invalido.ns | Variable fuera de su ámbito |
| argumentos_incorrectos.ns | Cantidad incorrecta de argumentos |
| condicion_invalida.ns | Condición de tipo no booleano |
| redeclaracion.ns | Identificador previamente declarado |
| retorno_incorrecto.ns | Tipo de retorno incompatible |
| tipos_incompatibles.ns | Operación entre texto y entero |
| variable_no_declarada.ns | Identificador no declarado |

## Ejecución

Desde la raíz del repositorio:

```bash
python transpilador.py Comun/Ejemplos/Verificador/validos/ambitos.ns
python Comun/Ejemplos/Verificador/validos/ambitos.py
```

Los programas válidos deben generar código Python
ejecutable. Los programas inválidos deben reportar
el error semántico correspondiente sin generar código.

## Codificación en PowerShell

Si se redirige la salida del transpilador, configurar
UTF-8 para conservar los caracteres del ASA:

```powershell
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

## Resultados

- Pruebas válidas exitosas: 3/3.
- Errores semánticos detectados correctamente: 7/7.
- Total de pruebas exitosas: 10/10.
- No se generaron archivos Python para programas inválidos.

Las pruebas fueron ejecutadas con Python 3.14.