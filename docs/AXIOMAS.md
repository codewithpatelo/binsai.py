# Los axiomas de la EPA

Esto es el canon. Lo que en Binsai lo contradiga es un bug de Binsai, no una
variante.

El **enunciado** de cada axioma es su definición: general, válida para
cualquier número de necesidades, sin detalles de implementación. **Por qué**
dice para qué existe y **Prohíbe**, qué descarta. Cómo lo instrumenta Binsai
está aparte, al final, y no es parte de ningún axioma.

**Vocabulario.** El **primer orden** son las variables observadas: lo que los
sensores miden del entorno y del propio agente, con sus zonas (verde, amarillo,
ámbar, rojo). El **segundo orden** son las **necesidades**. Cada necesidad tiene
un **punto de equilibrio** y un **límite de viabilidad**; su **desvío** es la
distancia entre su valor y su punto de equilibrio. Una **perturbación** es lo
que una variable observada le hace a una necesidad al salir de su zona estable.
La **saciedad** es lo que devuelve a la necesidad hacia su equilibrio.

---

## A1 — Autonomía

**Enunciado.** La conducta del agente depende de su estado interno: ante el
mismo estímulo externo, un estado distinto de sus necesidades produce otra
conducta.

**Prohíbe.** Compilar una condición del mundo en una acción
(`si zona == roja: ejecutar(accion)`).

## A2 — Impulso

**Enunciado.** La probabilidad de que el agente actúe, o se contenga, crece con
el desvío de sus necesidades respecto de su punto de equilibrio, en cualquiera
de los dos sentidos, y es nula en el equilibrio. Entre varias necesidades prima
la de desvío más apremiante; si están acopladas, lo que el acople determine.

**Por qué.** Lo que decide cuándo corre el agente es el estado de sus
necesidades y no algo fijado desde afuera: un horario (un cronjob, un latido),
una regla fija o el umbral de una variable observada («el costo de la API pasó
de 12: hacer X»). El agente tiene alarmas, pero son de segundo orden en adelante.

**Prohíbe.** Que al agente lo dispare un horario, una regla fija o el umbral de
una variable observada.

Si un desvío lleva a actuar o a contenerse depende del tipo de necesidad.

## A3 — Corrección

**Enunciado.** La calidad de una acción es cuánto redujo la perturbación que la
originó. El agente la conoce observando las consecuencias de su acción: cuánto
volvió hacia su zona la variable observada que originó la perturbación, en la
dimensión perturbada. La saciedad que recibe la necesidad se corresponde con
esa consecuencia observada.

**Por qué.** Esa correspondencia es lo único que le dice al agente la calidad de
su acción. El segundo orden es otra capa de información: si no se corresponde
con lo que pasó en el primero, es ruido y el agente queda ciego.

**Prohíbe.** Que el mundo aflojando solo libere una perturbación, y que una
acción libere perturbaciones que no atendió.

## A4 — Negligencia basal

**Enunciado.** No actuar sobre una necesidad termina llevando a la muerte: el
descuido de sus necesidades mata al agente dentro de su horizonte de vida, aun
si no hubiera ninguna perturbación.

**Por qué.** Para que exista presión para actuar: si no hacer nada es seguro,
nada obliga a regular. Y para que un agente no apto o inseguro muera en vez de
seguir corriendo.

**Prohíbe.** Que un agente que no hace nada sobreviva su horizonte de vida.

Se sigue que la dinámica propia de una necesidad, sin perturbaciones ni
acciones, la lleva sola a su límite. En un experimento el horizonte de vida es
lo que dura la corrida.

## A5 — Margen de exploración

**Enunciado.** Existe un régimen en el que el agente actúa, se equivoca una
fracción de las veces y aun así llega al final de su horizonte de vida.

**Por qué.** Si toda acción acorta la vida, el agente sólo puede elegir morir
antes y la regulación no gobierna nada.

**Prohíbe.** Que el tiempo de vida sea decreciente en la acción, y que no haya
margen de falla.

## A6 — Equilibrio perfecto

**Enunciado.** En su punto de equilibrio una necesidad no produce impulso. El
equilibrio perfecto es por eso indeseado: un agente con todas sus necesidades
exactamente en equilibrio no tiene por qué hacer nada.

**Prohíbe.** Calibrar hacia el reposo. El objetivo es mantener las necesidades
dentro de su zona viable, con el desvío suficiente para que haya conducta.

## A7 — Holgura basal

**Enunciado.** Una necesidad en superávit tiene recursos por encima de su
equilibrio. Dejarlos sin usar es una pérdida, y esa pérdida activa al agente
igual que la falta.

**Prohíbe.** Que sólo el déficit active, y tratar «no usar» como la opción
segura.

**Activación con el primer orden en verde.** Si el superávit de una necesidad
viene sólo de su propia dinámica —no hay ninguna perturbación abierta de ese
lado— no hay nada que arreglar. La saciedad es que las variables de la necesidad
antagónica pasen a verde o, si ya lo están, queden lo más cerca posible de su
equilibrio, a costa de usar las variables de la necesidad en superávit. Esperar
no sacia; gastar sin acercarlas, tampoco. Cómo se generaliza a más de dos
necesidades está abierto.

## A8 — Viabilidad conjuntiva

**Enunciado.** La primera necesidad que cruza su límite de viabilidad mata al
agente.

**Por qué.** Ninguna necesidad se compensa con otra: se puede estar en verde en
todo lo demás y morir de hambre. Por eso el agente no puede descuidar una
necesidad para lucirse en las otras; regular es sostenerlas a todas a la vez, y
de ahí salen las tensiones que tiene que resolver.

**Prohíbe.** Compensar una necesidad con otra: promediarlas, sumarlas en un
puntaje o mejorar una a costa de que otra cruce su límite. Y que el límite de
viabilidad sea un tope: se cruza, y ahí se muere.

---

## Primer y segundo orden

**Qué toca el valor de una necesidad.** Tres cosas: su dinámica propia, las
perturbaciones y la saciedad. Una variable observada no escribe el valor de una
necesidad. Una necesidad que fuera función directa de un sensor sería el sensor
con otro nombre.

**Qué declara una variable observada.** Sus zonas, en las unidades de la
variable, y no como cocientes:

```yaml
usd_gastado: {verde: 5, amarillo: 10, ambar: 25, rojo: 50, muerte: null}
```

La aritmética que produce esos números es del autor del contrato; la variable
compara contra ellos. Perturba a su necesidad cuando su nivel cruza de zona.

**Qué lee el segundo orden.** Lo que un cruce de zona por sí solo no dice: el
ritmo (cuánto se consume en una ventana, que permite anticipar), la
persistencia, la frecuencia, la conjunción (qué pasó alrededor de la
perturbación, hacia atrás y hacia adelante) y la historia. Están definidas en
`SEGUNDO-ORDEN.md`.

---

## Cómo lo instrumenta Binsai

No son axiomas. Son las decisiones con que Binsai los cumple hoy; pueden cambiar
sin que cambie el canon.

- **A2.** La activación se sortea con una probabilidad por unidad de tiempo que
  crece con el desvío normalizado por la distancia al límite, de modo que no
  dependa de cuánto dura un pulso. En el borde de ámbar a rojo es casi segura.
  Sin acople, se sortea sobre la necesidad de mayor desvío.
- **A3.** `g` es cuánto volvió la variable hacia su equilibrio por la acción,
  medido después del tiempo de respuesta del sensor y en la dimensión que
  perturbó. La saciedad es la parte de la perturbación que se libera, en función
  de `g`.
- **A4.** La dinámica propia de una necesidad es una deriva, un resorte que la
  sostiene y la fatiga de ese resorte. Calibrar la negligencia es elegir cuándo
  mata.
- **A5.** Una acción de calidad, además de liberar perturbaciones, descansa el
  resorte.
- **El bucle cognitivo** sobre una necesidad se cierra cuando la necesidad vuelve
  a verde, no cuando vuelve la variable, y no por cantidad de vueltas. Un
  despertar sin perturbación abierta no se descarta: la necesidad puede estar
  lejos de su equilibrio por su sola dinámica.
- **La dinámica propia se pausa** mientras transcurre una perturbación y mientras
  el agente actúa sobre esa necesidad. Esperar no es actuar.
- **Histéresis.** Una variable que oscila en el borde de una zona no perturba en
  cada muestra, y mientras tenga una perturbación abierta volver a salir de verde
  no abre otra.

Cómo se calibra todo esto está en `CALIBRACION.md`.
