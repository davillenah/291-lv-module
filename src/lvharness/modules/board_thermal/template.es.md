# Introducción

La presente memoria verifica que la potencia disipada por los aparatos de cada tablero no exceda la que su envolvente puede disipar.

# Datos de diseño

La potencia admisible de cada envolvente y la de los aparatos auxiliares son datos del fabricante; los aparatos y circuitos provienen de las memorias de protecciones y de cargas. Datos normativos: @@NORM_TABLE@@.

# Metodología general de cálculo

P_dp = K_e² · P_d(entrada) + K² · Σ P_d(salidas), con K_e = @@KE@@ y K según la cantidad de circuitos del tablero. La potencia total es P_tot = P_dp + @@WIRING@@ · P_dp + P_au y debe ser menor o igual que la admisible de la envolvente. P_d se toma por polo de la corriente asignada de cada aparato; se suponen cuatro polos en la entrada, cuatro en circuitos trifásicos y dos en monofásicos.

# Desarrollo del cálculo

@@THERMAL_TABLE@@

# Resultados

La tabla indica por tablero la potencia disipada y la admisible.

# Conclusiones

Es una verificación simplificada que no sustituye el ensayo de la envolvente. Un tablero que no cumple impide emitir los documentos. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memorias de cargas y de protecciones del proyecto.
- Datos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son las envolventes declaradas por el proyecto.
