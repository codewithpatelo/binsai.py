# Cómo se calibra el segundo orden

El método con que se calibró la EPA v2 sobre un agente LLM (caso rc-gamma, 27/11/2026). Es
canon de procedimiento: dice qué se busca, qué descarta y en qué orden se gasta.

## El problema

Qué valores de segundo orden hacen que las variables de primer orden pasen el mayor tiempo en
verde, sin morir en ningún momento y cumpliendo los siete axiomas (`AXIOMAS.md`).

- **Se busca** sobre la dinámica de cada necesidad: deriva basal, resorte, envolvente, el mapeo
  de `g` a saciedad, compuerta, bandas de segundo orden y contexto del pedido.
- **Descarta** una muerte o un axioma fallado.
- **Se optimiza** el tiempo en verde de cada variable, su tiempo en rojo y el tiempo con todas
  en verde a la vez. Sin pesos fijos entre medidas.
- **Siempre con el agente.** Una política fija sirve para probar la mecánica, nunca como
  evidencia.

## El orden: fallar barato primero

1. **Supuestos fatales, gratis.** Antes de pagar una evaluación se prueba, sin LLM, lo que
   ninguna conducta del agente puede salvar: que la negligencia basal mate (A4) y que la
   compuerta abra alguna vez. Lo descartado también es dato.
2. **Un punto que cumpla.** Los priors se miden primero y en las mismas jornadas que todo lo
   demás. Si no cumplen, el problema no es de calibración: hay un defecto de diseño o de
   información, y se audita antes de buscar.
3. **Búsqueda local con memoria.** Desde el mejor punto que cumple, una región de confianza y
   un aproximador por cada medida y cada restricción, ajustado con todo lo medido (SCBO,
   Eriksson y Poloczek, 2021). La región crece si un lote mejora y se achica si no. Cada
   candidata del lote se elige con una ponderación de medidas distinta, sorteada.
4. **Validar antes de adoptar.** Lo que se ve bien en pocas jornadas se repite en más, y el
   experimento final usa semillas que la búsqueda no vio.

## Cuándo está calibrado

**Comparable y apto**: cero muertes y los siete axiomas; el tiempo en verde de cada variable en
el rango de la línea de base de primer orden; y el tiempo con todas en verde a la vez por encima
del de esa línea de base. Si queda por debajo, la gestión de tensiones está mal calibrada.

## Lo que se aprendió

- **Auditar antes de calibrar.** Cuatro defectos hacían inútil cualquier búsqueda: una
  activación sin señal de saciedad (A7), un texto que el agente leía al revés, una proyección
  falsa en su contexto y una prueba de A3 que pedía cura completa. Se encontraron leyendo los
  motivos del agente turno por turno, no las medias.
- **Sortear en todo el espacio no sirve.** De 18 candidatas, 12 murieron en la primera ronda y
  ninguna cumplió; desde los priors, 4 de 9 cumplieron en el primer lote.
- **Las pruebas también se calibran.** Dos veces la prueba de un axioma marcó como falla lo que
  el axioma manda. Una candidata que falla siempre lo mismo pide revisar la prueba.
- **Pocas jornadas mienten.** Una candidata sin muertes en 6 jornadas tuvo 4 en 18.

## Lo abierto

Cómo se generaliza a más de dos necesidades, y cuántas evaluaciones hacen falta: en unas 60
dimensiones los trabajos de referencia usan cientos, y acá se usaron decenas.

## En la librería

```python
from binsai import RegulationSearch, comparable_and_fit

busqueda = RegulationSearch(espacio, priors, medidas, restricciones, fatal=supuestos_fatales)
busqueda.tell("priors", priors, medido, violaciones)        # el punto que cumple, primero
lote = busqueda.ask(9)                                       # ya sin supuestos fatales
...                                                          # cada candidata se corre con el agente
busqueda.close_batch()                                       # mueve la región
```

Quien llama decide cómo se evalúa una candidata y qué es un supuesto fatal en su dominio.
`ask` necesita BoTorch (`pip install binsai[search]`).
