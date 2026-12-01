# Necromancia-
Un lenguaje loco para el curso de Compiladores e Interpretes
NecroScrypt, el lenguaje del grupo de Zapateros para el curso de Compiladores.

Este es el repo del transpilador

# Documentacion especificas:
--- ./Explorador/README.md contiene la documentación del explorador
--- ./Analizador/README.md contiene la documentación del analizador

## Transpilar un programa

```bash
python transpilador.py Comun/Ejemplos/ejemplo.ns
```

### Ejecutar con maná

```bash
python mana_runner.py Comun/Ejemplos/ejemplo.py
```

Cada ejecución empieza con 100 puntos. Cada llamada del Python generado
cuesta 5 puntos, incluidas `main()`, `print()`, `input()` y las conversiones
de tipo. Una operación binaria completada recupera 1 punto y una asignación
completada recupera otro, hasta un máximo de 100.

Si un cobro deja el saldo en 0, el ejecutor muestra la línea del `.py` y
termina con código de salida `1` antes de invocar esa función. Los cambios
para contar el maná se aplican en memoria.
