# Introducción

La presente memoria determina, para cada tablero, la potencia reactiva a compensar para alcanzar el factor de potencia objetivo, el banco de capacitores en escalones comerciales y su corriente.

# Datos de diseño

El factor de potencia objetivo es @@TARGET@@. La potencia activa y reactiva de cada tablero provienen de la memoria de cargas. Datos normativos: @@NORM_TABLE@@.

# Metodología general de cálculo

Qc = P · (tan φ1 − tan φ2), con φ1 el ángulo actual y φ2 el del objetivo; si el factor de potencia ya lo cumple no hace falta compensar. El escalón es el mayor comercial que permite regular con al menos el número mínimo de escalones; la cantidad es el entero superior de Qc / escalón. La corriente del banco es Ic = Q / (√3 · U) y la de diseño del cable y la protección es @@CURRENT_FACTOR@@ · Ic. Se supone compensación central en barras, carga trifásica equilibrada y sin armónicos importantes.

# Desarrollo del cálculo

@@BANK_TABLE@@

# Resultados

La tabla indica por tablero la reactiva a compensar y el banco adoptado.

# Conclusiones

No se verifica resonancia con la red ni el contactor y el regulador del banco. Con cargas no lineales importantes el banco requiere reactancias de desintonía. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memoria de cargas del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

El único dato de entrada es el factor de potencia objetivo, opcional.
