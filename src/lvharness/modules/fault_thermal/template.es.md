# Introducción

La presente memoria determina, en el origen de la instalación, el factor de pico exacto, la corriente de cresta y la corriente térmicamente equivalente que deben soportar los equipos durante la duración de la falla.

# Datos de diseño

Corriente inicial de cortocircuito en el origen: @@IK@@ kA. Duración de la falla: @@DURATION@@ s. Frecuencia: @@FREQUENCY@@ Hz. La impedancia de la que se parte es la de la memoria de cortocircuito.

# Metodología general de cálculo

El factor de pico κ es el máximo, en el primer ciclo, de sen(ωt − γ) + e^(−(R/X)·ωt) · sen γ, con γ = atan(X/R). La corriente de cresta es i_p = κ · √2 · I_k''. El factor m del calor de la componente continua es m = [e^(4f·T·ln(κ−1)) − 1] / (2f·T·ln(κ−1)); lejos de generadores el factor n es 1 (la componente alterna no decae) y la corriente térmicamente equivalente es I_th = I_k'' · √(m + n).

# Desarrollo del cálculo

κ exacto = @@KAPPA_EXACT@@ (aproximado de la memoria de cortocircuito: @@KAPPA_APPROX@@). m = @@M@@.

# Resultados

Corriente de cresta: @@PEAK@@ kA. Corriente térmicamente equivalente: @@THERMAL@@ kA durante @@DURATION@@ s (integral de Joule @@JOULE@@ MA²·s).

# Conclusiones

Los equipos del origen deben tener una resistencia dinámica no menor que la corriente de cresta y una resistencia térmica no menor que la corriente térmica equivalente para esa duración. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Memoria de cortocircuito del proyecto.

# Anexos

## Anexo A - Datos de entrada

El único dato de entrada es la duración de la falla.
