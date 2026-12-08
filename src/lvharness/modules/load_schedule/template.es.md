# Introducción

La presente memoria determina la corriente de proyecto de cada circuito, la demanda de cada tablero, el reparto de cargas entre fases y la potencia que debe suministrarse a la instalación.

# Datos de diseño

## Resumen por tablero

@@BOARD_SUMMARY@@

## Circuitos

@@CIRCUIT_TABLES@@

# Metodología general de cálculo

La corriente de proyecto de un circuito monofásico es Ib = P / (V · cos φ), con V la tensión de fase; la de un circuito trifásico, Ib = P / (√3 · U · cos φ), con U la tensión de línea. La demanda de un tablero suma las potencias activa y reactiva de sus circuitos, cada una con su factor de utilización, y las multiplica por la simultaneidad del tablero; la potencia aparente resulta de ambas y no de la suma de potencias aparentes. La reserva de proyecto de los tableros es la del documento de bases de diseño. Los valores normativos provienen de: @@NORM_TABLE@@.

# Desarrollo del cálculo

## Reparto entre fases

Un circuito trifásico carga un tercio de su demanda en cada fase. Un circuito monofásico con fase asignada la conserva; los demás se asignan de mayor a menor a la fase menos cargada. El desequilibrio es la diferencia entre la fase más y menos cargada, referida a la mayor, y no debe superar @@UNBALANCE_LIMIT@@ %.

@@PHASE_BALANCE@@

# Resultados

La demanda total de la instalación, con una simultaneidad entre tableros de @@MAIN_SIMULTANEITY@@, es de @@TOTAL_DEMAND@@ kVA. Con la reserva de proyecto, la potencia a suministrar es de @@TOTAL_REQUIRED@@ kVA.

# Conclusiones

La potencia a suministrar es la indicada en los resultados; el reparto entre fases debe cumplir el límite de desequilibrio, y todo valor normativo permanece pendiente de revisión hasta su aprobación por un profesional habilitado.

# Referencias

- Bases de diseño del proyecto (suministro y reserva de tableros).
- Datos normativos de `knowledge/standards`: @@NORM_TABLE@@.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de las tablas de circuitos de la sección de datos de diseño.
