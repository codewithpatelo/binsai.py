# Teorema general de la autonomía homeostática

Demostración verificada en Lean 4 (v4.26.0, sin Mathlib). `docs/teorema/Autonomia.lean` compila sin `sorry` y
la demostración depende sólo de los tres axiomas lógicos estándar de Lean (`propext`,
`Classical.choice`, `Quot.sound`).

```bash
lean docs/teorema/Autonomia.lean  # sin salida: todo verificado
```

![Placa del teorema](teorema/teorema-autonomia-homeostatica.png)

## El teorema

> **Un agente vive si y sólo si sus propias necesidades lo mueven a actuar.**
>
> *Ningún agente sobrevive a su indiferencia.*

Keramati y Gutkin (2014) mostraron que buscar recompensa y mantener la estabilidad fisiológica son
el mismo objetivo. Este teorema dice lo análogo para la activación: responder al propio desvío y
mantenerse vivo son lo mismo.

**Formal** (`autonomia_homeostatica`), para un organismo calibrado:

```text
Suficiente   A2_θ en cada tick ∧ Inv(d₀, c₀)   ⟹   ∀ entorno, ∀ t, viva(d_t)
Necesario    d_i ≥ L_i − ρ  ∧  a ≠ i           ⟹   ∃ entorno, ¬ viva(d')

A2_θ:          si alguna |d_i| ≥ θ, el agente actúa sobre una de ellas; nunca sobre una en equilibrio
Calibrada(p):  (k + 1)·N·ρ ≤ smin ≤ smax < θ,   0 ≤ δmin ≤ ρ,
               N·(θ + ρ) + k·N·ρ < L_i,   smax < U_i   para toda i
Inv(d, c):     Σ_i max(0, d_i) ≤ N·(θ + ρ) + c·N·ρ,   d_i ≥ −smax,   c ≤ k
```

La parte suficiente vale para toda realización del azar, toda racha de hasta `k` fallas, cualquier
perturbación de a lo sumo `ρ` y cualquier tirón de los resortes. La necesaria vale para cualquier
regla de decisión, cumpla o no A2: en el mundo sin A2 (`PasoMundo`), un agente que no actúa sobre
una necesidad a un tick de su límite muere en ese tick en algún entorno. Entre los dos umbrales, `θ`
y `L_i − ρ`, el teorema no decide.

## El modelo

Tiempo discreto. Cada necesidad `i` tiene un desvío entero `d_i` respecto de su punto de
equilibrio, positivo hacia el lado al que la empuja su deriva, y una fatiga `F_i` de su resorte. Su
límite de viabilidad está a `L_i` de ese lado y a `U_i` del otro. `P(i)` indica una perturbación
abierta y `c` cuenta las fallas consecutivas. Cada tick tiene tres momentos:

1. **Deriva.** `0 ≤ δ_i ≤ ρ`; si la dinámica basal de `i` no está pausada, además `δ_i ≥ δmin`.
   Está pausada si hay una perturbación abierta o el agente actúa sobre ella:
   `pausada(i) ⟺ P(i) ∨ a = i`.
2. **Acción.** El agente elige `a ∈ {ninguna, 1…N}` y el resultado es nada, falla o éxito con
   saciedad `s ∈ [smin, smax]`. Con éxito sobre `j`, `d_j` se acerca `s` al equilibrio; con falla
   no se mueve. Llamemos `y` al desvío después de la deriva y la acción.
3. **Resorte magnético.** Tira `σ_i ≥ 0` hacia el equilibrio: `d'_i = y_i − σ_i`. Si tira
   (`σ_i > 0`), la necesidad no está pausada, `0 < y_i ≤ R` (del lado de la deriva y dentro de su
   alcance), no cruza el equilibrio (`σ_i ≤ y_i`) y su fatiga lo limita: `σ_i + F_i ≤ K`. La fatiga
   nunca baja y sube al menos uno en cada tick en que tira: `F'_i ≥ F_i + [σ_i > 0]`.

La dinámica basal es deriva más resorte. El entorno elige todo lo que el modelo deja libre: la
deriva, las perturbaciones, si cada acción tiene efecto (con a lo sumo `k` fallas seguidas), cuánto
tira cada resorte y, donde la probabilidad de actuar está entre 0 y 1, si el agente actúa. Los
teoremas valen para todas esas elecciones, así que valen para toda realización del azar.

## Los axiomas

El enunciado de cada axioma es el del canon (`docs/AXIOMAS.md`), citado tal cual.

**A1 — Autonomía.** «La conducta del agente depende de su estado interno: ante el mismo estímulo
externo, un estado distinto de sus necesidades produce otra conducta.»
Formal: la conducta depende del estado (A2) y no puede depender sólo de un reloj: teorema
`imposibilidad_activacion_cronometrada`. El estímulo externo no está modelado.

**A2 — Impulso.** «La probabilidad de que el agente actúe, o se contenga, crece con el desvío de sus
necesidades respecto de su punto de equilibrio, en cualquiera de los dos sentidos, y es nula en el
equilibrio. Entre varias necesidades prima la de desvío más apremiante; si están acopladas, lo que
el acople determine.»
Formal: `a = j ⟹ d_j ≠ 0`, y `(∃ i, |d_i| ≥ θ) ⟹ a = j` para alguna `j` con `|d_j| ≥ θ`. Lectura:
la probabilidad llega a 1 en un umbral `θ` que el canon no fija; entre `0` y `θ` el agente puede
actuar o no.

**A3 — Corrección.** «La calidad de una acción es cuánto redujo la perturbación que la originó. El
agente la conoce observando las consecuencias de su acción: cuánto volvió hacia su zona la variable
observada que originó la perturbación, en la dimensión perturbada. La saciedad que recibe la
necesidad se corresponde con esa consecuencia observada.»
Formal: sólo un éxito sacia, sólo a la necesidad sobre la que se actuó, entre `smin` y `smax`; una
falla no sacia y nada sacia sin acción. Lectura: la consecuencia observada se resume en el
resultado.

**A4 — Negligencia basal.** «No actuar sobre una necesidad termina llevando a la muerte: el
descuido de sus necesidades mata al agente dentro de su horizonte de vida, aun si no hubiera ninguna
perturbación.»
Formal: no se supone, se deduce (teorema `negligencia`) de la dinámica basal: deriva de al menos
`δmin > 0` más un resorte que se fatiga.

**A5 — Margen de exploración.** «Existe un régimen en el que el agente actúa, se equivoca una
fracción de las veces y aun así llega al final de su horizonte de vida.»
Formal: no se supone, se deduce. El régimen es la calibración: tolera hasta `k` fallas seguidas, o
sea `k` de cada `k + 1` acciones. Y no está vacío: hay una corrida que falla en cada ventana de
cuatro ticks y vive para siempre.

**A6 — Equilibrio perfecto.** «En su punto de equilibrio una necesidad no produce impulso. El
equilibrio perfecto es por eso indeseado: un agente con todas sus necesidades exactamente en
equilibrio no tiene por qué hacer nada.»
Formal: `a = j ⟹ d_j ≠ 0`, y teorema `centro_inhabitable`.

**A7 — Holgura basal.** «Una necesidad en superávit tiene recursos por encima de su equilibrio.
Dejarlos sin usar es una pérdida, y esa pérdida activa al agente igual que la falta.»
Formal: el umbral `θ` mira los dos lados (`|d_i| ≥ θ`) y el agente puede actuar sobre una necesidad
del otro lado del equilibrio para acercarla. La regla de saciedad del superávit basal no está
modelada.

**A8 — Viabilidad conjuntiva.** «La primera necesidad que cruza su límite de viabilidad mata al
agente.»
Formal: `viva(d) ⟺ ∀ i, −U_i < d_i < L_i`.

## Las consecuencias

**Atención finita** (`atencion_finita`). Sin perturbaciones, con `0 ≤ smin ≤ smax` y `0 ≤ δmin`. Un
agente atiende una necesidad por vez, y mientras tanto las demás se degradan.

1. **Cuota de atención.** Si el agente llega vivo a `T`, actuó sobre cada necesidad `i` una cantidad
   `n_i` de veces con `n_i·(δmin + smax) > T·δmin − (L_i + U_i + K²)`: a la larga, cada necesidad
   reclama `δmin / (δmin + smax)` de los ticks.
2. **Insuficiencia.** Si las cuotas suman más que uno, `smax < (N − 1)·δmin`, el agente muere haga
   lo que haga.

**Bajo la calibración** (`consecuencias`), con `N ≥ 1`, `k ≥ 1` y `δmin > 0`:

1. **Margen de error (A5).** La calibración tolera `k` fallas seguidas con `k + 1 ≤ smin / (N·ρ)`:
   cada necesidad que se agrega le quita margen de error al agente. Ese margen se usa: hay una
   corrida que falla en cada ventana de cuatro ticks y vive para siempre.
2. **El resorte compra tiempo, no vida (A4).** Si durante `H` ticks el agente no actúa sobre una
   necesidad ni hay perturbaciones en ella, y `H·δmin ≥ L_i + U_i + K²`, el agente muere.
3. **Atender a todas (A4 y A8).** Llegar vivo a ese horizonte exige haber actuado sobre cada
   necesidad o que una perturbación la haya pausado.
4. **Centro inhabitable (A2, A4 y A6).** Sin perturbaciones, el equilibrio perfecto dura a lo sumo
   `K` ticks seguidos: lo que aguanta el resorte.
5. **Imposibilidad de la activación cronometrada (A1 y A2).** Un agente que sólo puede actuar en
   los latidos de un reloj no cumple A2 si hay algún tick que no es latido. Y por la parte necesaria
   del teorema, si una necesidad llega a un tick de su límite entre dos latidos, hay un entorno que
   lo mata.

## Lo que el teorema no dice

- Los umbrales de las dos partes no coinciden: entre `θ` y `L_i − ρ` no decide.
- Las necesidades comparten los parámetros.
- No modela el acople entre necesidades, la regla de saciedad del superávit basal de A7, ni la
  recuperación de la fatiga.
- A2 entra sólo en dos puntos (nula en el equilibrio, segura pasado `θ`); que la activación crezca
  con el desvío, y la inhibición, no se usan.
- Es de peor caso, no probabilístico. Una versión con probabilidades necesita Mathlib.

## El código de la prueba

`docs/teorema/Autonomia.lean`, Lean 4 v4.26.0, sin Mathlib.

```lean
/-!
# Teorema general de la autonomía homeostática

Formalización en Lean 4 (sin Mathlib) de los ocho axiomas de la EPA y de un teorema que los usa a
todos. Los enunciados del canon (`binsai/docs/AXIOMAS.md`) van citados tal cual en cada definición;
la versión formal es una lectura de ellos, y cada elección de lectura está marcada con «Lectura».

## Modelo

* Tiempo discreto: un tick por paso.
* `N` necesidades. El estado de cada una es su **desvío orientado** `d i : Int` respecto de su
  punto de equilibrio: positivo hacia el lado al que la empuja su dinámica propia, negativo hacia
  el otro. Los valores son enteros (unidades de desvío fijas).
* Límites de viabilidad: `L i > 0` del lado de la deriva y `U i > 0` del otro.
* En cada tick: cada necesidad deriva `δ i ∈ [δmin, ρ]` (dinámica propia y perturbaciones), y el
  agente actúa sobre a lo sumo una necesidad. Una acción con efecto sacia `s ∈ [smin, smax]` hacia
  el equilibrio; una acción fallida no sacia. El entorno elige `δ`, el resultado de cada acción y,
  donde la probabilidad de actuar está entre 0 y 1, si el agente actúa: los teoremas valen para
  todas esas elecciones, es decir, para toda realización del azar.
-/

namespace EPA

/-! ## Sumas sobre `Fin n` -/

/-- Suma de `f` sobre `Fin n`. -/
def suma : (n : Nat) → (Fin n → Int) → Int
  | 0, _ => 0
  | n + 1, f => suma n (fun i => f i.castSucc) + f (Fin.last n)

theorem suma_mono : ∀ (n : Nat) (f g : Fin n → Int), (∀ i, f i ≤ g i) → suma n f ≤ suma n g
  | 0, _, _, _ => by simp [suma]
  | n + 1, f, g, h => by
    simp only [suma]
    have h1 := suma_mono n (fun i => f i.castSucc) (fun i => g i.castSucc) (fun i => h _)
    have h2 := h (Fin.last n)
    omega

theorem suma_const : ∀ (n : Nat) (c : Int), suma n (fun _ => c) = (n : Int) * c
  | 0, c => by simp [suma]
  | n + 1, c => by
    simp only [suma]
    rw [suma_const n c]
    grind

theorem suma_add_const : ∀ (n : Nat) (f : Fin n → Int) (c : Int),
    suma n (fun i => f i + c) = suma n f + (n : Int) * c
  | 0, _, c => by simp [suma]
  | n + 1, f, c => by
    simp only [suma]
    rw [suma_add_const n (fun i => f i.castSucc) c]
    grind

theorem suma_add : ∀ (n : Nat) (f g : Fin n → Int),
    suma n (fun i => f i + g i) = suma n f + suma n g
  | 0, _, _ => by simp [suma]
  | n + 1, f, g => by
    simp only [suma]
    rw [suma_add n (fun i => f i.castSucc) (fun i => g i.castSucc)]
    omega

theorem suma_neg : ∀ (n : Nat) (f : Fin n → Int), suma n (fun i => -f i) = -suma n f
  | 0, _ => by simp [suma]
  | n + 1, f => by
    simp only [suma]
    rw [suma_neg n (fun i => f i.castSucc)]
    omega

theorem suma_nonneg : ∀ (n : Nat) (f : Fin n → Int), (∀ i, 0 ≤ f i) → 0 ≤ suma n f
  | 0, _, _ => by simp [suma]
  | n + 1, f, h => by
    simp only [suma]
    have h1 := suma_nonneg n (fun i => f i.castSucc) (fun i => h _)
    have h2 := h (Fin.last n)
    omega

/-- Un término no negativo es a lo sumo la suma de términos no negativos. -/
theorem le_suma : ∀ (n : Nat) (f : Fin n → Int), (∀ i, 0 ≤ f i) → ∀ j, f j ≤ suma n f
  | 0, _, _, j => j.elim0
  | n + 1, f, h, j => by
    simp only [suma]
    induction j using Fin.lastCases with
    | last =>
      have := suma_nonneg n (fun i => f i.castSucc) (fun i => h _)
      omega
    | cast j =>
      have := le_suma n (fun i => f i.castSucc) (fun i => h _) j
      have := h (Fin.last n)
      omega

/-- Si `f` está bajo `g` en todos lados y en `j` está bajo `g j - m`, la suma baja `m`. -/
theorem suma_le_sub : ∀ (n : Nat) (f g : Fin n → Int) (j : Fin n) (m : Int),
    (∀ i, i ≠ j → f i ≤ g i) → f j + m ≤ g j → suma n f + m ≤ suma n g
  | 0, _, _, j, _, _, _ => j.elim0
  | n + 1, f, g, j, m, h, hj => by
    simp only [suma]
    induction j using Fin.lastCases with
    | last =>
      have := suma_mono n (fun i => f i.castSucc) (fun i => g i.castSucc)
        (fun i => h _ (Fin.ne_of_lt (Fin.castSucc_lt_last i)))
      omega
    | cast j =>
      have := suma_le_sub n (fun i => f i.castSucc) (fun i => g i.castSucc) j m
        (fun i hi => h _ (fun e => hi (Fin.castSucc_inj.mp e))) hj
      have := h (Fin.last n) (Fin.ne_of_gt (Fin.castSucc_lt_last j))
      omega

/-! ## El modelo -/

/-- Parte positiva. -/
def pos (x : Int) : Int := max 0 x

/-- Parámetros del agente y de su entorno. -/
structure Params (N : Nat) where
  /-- Deriva máxima por tick: dinámica propia más perturbaciones. -/
  ρ : Int
  /-- Deriva mínima por tick de la dinámica propia. -/
  δmin : Int
  /-- Saciedad mínima y máxima de una acción con efecto. -/
  smin : Int
  smax : Int
  /-- Desvío desde el cual la activación es segura. -/
  θ : Int
  /-- Fallas consecutivas que admite el entorno. -/
  k : Nat
  /-- Distancia del equilibrio al límite de viabilidad, del lado de la deriva y del otro. -/
  L : Fin N → Int
  U : Fin N → Int
  /-- Fuerza máxima del resorte magnético sin fatiga, por tick. -/
  K : Nat
  /-- Alcance del resorte: más allá de este desvío no tira. -/
  R : Int

/-- Resultado de un tick: no actuó, actuó sin efecto, o actuó y sació `s`. -/
inductive Res where
  | nada
  | falla
  | exito (s : Int)

/-- La saciedad mueve el desvío `s` unidades hacia el equilibrio. -/
def hacia (x s : Int) : Int := if 0 < x then x - s else x + s

variable {N : Nat}

/-- Una necesidad cuyo desvío, de cualquier lado, llegó al umbral de activación segura. -/
def forzada (p : Params N) (d : Fin N → Int) (i : Fin N) : Prop :=
  p.θ ≤ d i ∨ d i ≤ -p.θ

/-- **A8 — Viabilidad conjuntiva.** Canon: «La primera necesidad que cruza su límite de
viabilidad mata al agente.» El agente vive mientras todas sus necesidades están dentro de sus
límites. -/
def viva (p : Params N) (d : Fin N → Int) : Prop :=
  ∀ i, -p.U i < d i ∧ d i < p.L i

/-- La dinámica basal de `i` está pausada: hay una perturbación abierta o el agente actúa sobre
ella. -/
def pausada (P : Fin N → Bool) (a : Option (Fin N)) (i : Fin N) : Prop :=
  P i = true ∨ a = some i

/-- Un tick, con sus elecciones a la vista: deriva `δ`, acción `a`, resultado `r`.

* **A4 — Negligencia basal.** Canon: «No actuar sobre una necesidad termina llevando a la muerte:
  el descuido de sus necesidades mata al agente dentro de su horizonte de vida, aun si no hubiera
  ninguna perturbación.» Formal: la dinámica basal es una deriva de al menos `δmin` por tick hacia
  el límite más un resorte magnético (`Resorte`) que tira hacia el equilibrio, con alcance y fatiga.
  El enunciado no se supone: el teorema `negligencia` lo deriva de esa dinámica.
* **A2 — Impulso.** Canon: «La probabilidad de que el agente actúe, o se contenga, crece con el
  desvío de sus necesidades respecto de su punto de equilibrio, en cualquiera de los dos sentidos,
  y es nula en el equilibrio. Entre varias necesidades prima la de desvío más apremiante; si están
  acopladas, lo que el acople determine.» Formal: no hay acción sobre una necesidad en su
  equilibrio; si alguna llegó al umbral `θ`, el agente actúa sobre una que llegó. Lectura: la
  probabilidad crece hasta 1 en `θ` (el canon no fija un umbral); «la más apremiante» llegó al
  umbral si alguna llegó, así que la condición formal es más débil que la del canon y los teoremas
  valen también para ella. Entre `0` y `θ` el agente puede actuar o no.
* **A6 — Equilibrio perfecto.** Canon: «En su punto de equilibrio una necesidad no produce impulso.
  El equilibrio perfecto es por eso indeseado: un agente con todas sus necesidades exactamente en
  equilibrio no tiene por qué hacer nada.» Formal: la misma condición `d j ≠ 0`.
* **A7 — Holgura basal.** Canon: «Una necesidad en superávit tiene recursos por encima de su
  equilibrio. Dejarlos sin usar es una pérdida, y esa pérdida activa al agente igual que la falta.»
  Formal: la activación es simétrica (`forzada` mira los dos lados) y una acción del lado opuesto a
  la deriva también se permite y acerca al equilibrio.
* **A3 — Corrección.** Canon: «La calidad de una acción es cuánto redujo la perturbación que la
  originó. El agente la conoce observando las consecuencias de su acción: cuánto volvió hacia su
  zona la variable observada que originó la perturbación, en la dimensión perturbada. La saciedad
  que recibe la necesidad se corresponde con esa consecuencia observada.» Formal: sólo una acción
  con efecto sacia, sólo a la necesidad sobre la que actuó, y nada sacia sin acción. Lectura: la
  consecuencia observada se resume en el resultado (`falla`: no volvió; `exito s`: volvió `s`).
* **A5** es lo que el teorema demuestra; **A1**, el corolario `sin_horario`.

`Base` es el tick antes del resorte: deriva y acción. `PasoCon` le agrega el resorte.

**Pausa.** La dinámica basal (deriva y resorte) se pausa en una necesidad mientras tiene una
perturbación abierta (`P i`) o el agente actúa sobre ella. Pausada, sólo la mueven la perturbación
(entre `0` y `ρ`) y la acción. -/
def Base (p : Params N) (d : Fin N → Int) (c : Nat) (P : Fin N → Bool) (δ : Fin N → Int)
    (a : Option (Fin N)) (r : Res) (d' : Fin N → Int) (c' : Nat) : Prop :=
  (∀ i, 0 ≤ δ i ∧ δ i ≤ p.ρ) ∧
  (∀ i, ¬ pausada P a i → p.δmin ≤ δ i) ∧
  ((∃ i, forzada p d i) → ∃ j, a = some j ∧ forzada p d j) ∧
  (∀ j, a = some j → d j ≠ 0) ∧
  match a, r with
  | none, .nada => c' = c ∧ ∀ i, d' i = d i + δ i
  | some _, .falla => c' = c + 1 ∧ c' ≤ p.k ∧ ∀ i, d' i = d i + δ i
  | some j, .exito s => p.smin ≤ s ∧ s ≤ p.smax ∧ c' = 0 ∧
      ∀ i, d' i = (if i = j then hacia (d i) s else d i) + δ i
  | _, _ => False

/-- La acción del tick tuvo efecto sobre la necesidad `i`. -/
def exitoso (a : Option (Fin N)) (r : Res) (i : Fin N) : Prop :=
  ∃ s, a = some i ∧ r = Res.exito s

/-- **Resorte magnético** (dinámica basal, junto con la deriva). Después de la deriva y de la
acción, el resorte tira la necesidad `σ i ≥ 0` hacia su equilibrio, sin cruzarlo, sólo si su
dinámica no está pausada, está del lado de la deriva y dentro de su alcance `R`, y con una fuerza
que la fatiga limita: `σ i + F i ≤ K`. Puede tirar menos que eso: los teoremas valen para
cualquier fuerza posible. -/
def Resorte (p : Params N) (F : Fin N → Nat) (P : Fin N → Bool) (a : Option (Fin N))
    (y σ : Fin N → Int) : Prop :=
  ∀ i, 0 ≤ σ i ∧ (σ i = 0 ∨ (¬ pausada P a i ∧ 0 < y i ∧ y i ≤ p.R ∧ σ i ≤ y i ∧
    σ i + (F i : Int) ≤ (p.K : Int)))

/-- **Fatiga.** La fatiga del resorte nunca baja, y sube al menos una unidad en cada tick en que el
resorte tira. Puede subir más (por ejemplo, con la exposición al desvío, como la carga alostática
de Binsai); la recuperación no está modelada. -/
def Fatiga (F : Fin N → Nat) (σ : Fin N → Int) (F' : Fin N → Nat) : Prop :=
  ∀ i, F i + (if 0 < σ i then 1 else 0) ≤ F' i

/-- Un tick completo: deriva y acción (`Base`), y después el resorte con su fatiga. -/
def PasoCon (p : Params N) (d : Fin N → Int) (c : Nat) (F : Fin N → Nat) (P : Fin N → Bool)
    (δ : Fin N → Int) (a : Option (Fin N)) (r : Res) (σ : Fin N → Int) (d' : Fin N → Int)
    (c' : Nat) (F' : Fin N → Nat) : Prop :=
  ∃ y, Base p d c P δ a r y c' ∧ Resorte p F P a y σ ∧ (∀ i, d' i = y i - σ i) ∧ Fatiga F σ F'

/-- **El mundo sin A2.** El mismo tick, pero el agente puede elegir cualquier acción: sirve para
preguntar qué le pasa a un agente que no responde a su desvío. -/
def PasoMundo (p : Params N) (d : Fin N → Int) (c : Nat) (F : Fin N → Nat) (P : Fin N → Bool)
    (δ : Fin N → Int) (a : Option (Fin N)) (r : Res) (σ : Fin N → Int) (d' : Fin N → Int)
    (c' : Nat) (F' : Fin N → Nat) : Prop :=
  ∃ y, ((∀ i, 0 ≤ δ i ∧ δ i ≤ p.ρ) ∧ (∀ i, ¬ pausada P a i → p.δmin ≤ δ i) ∧
    match a, r with
    | none, .nada => c' = c ∧ ∀ i, y i = d i + δ i
    | some _, .falla => c' = c + 1 ∧ c' ≤ p.k ∧ ∀ i, y i = d i + δ i
    | some j, .exito s => p.smin ≤ s ∧ s ≤ p.smax ∧ c' = 0 ∧
        ∀ i, y i = (if i = j then hacia (d i) s else d i) + δ i
    | _, _ => False) ∧
  Resorte p F P a y σ ∧ (∀ i, d' i = y i - σ i) ∧ Fatiga F σ F'

/-- Todo tick de un agente que cumple A2 es un tick del mundo. -/
theorem PasoCon.mundo {p : Params N} {d : Fin N → Int} {c : Nat} {F : Fin N → Nat}
    {P : Fin N → Bool} {δ : Fin N → Int} {a : Option (Fin N)} {r : Res} {σ : Fin N → Int}
    {d' : Fin N → Int} {c' : Nat} {F' : Fin N → Nat} (h : PasoCon p d c F P δ a r σ d' c' F') :
    PasoMundo p d c F P δ a r σ d' c' F' := by
  obtain ⟨y, ⟨h1, h2, _, _, hm⟩, hr, hd, hf⟩ := h
  exact ⟨y, ⟨h1, h2, hm⟩, hr, hd, hf⟩

/-- Una corrida: una sucesión de ticks. `c t` cuenta las fallas consecutivas, `F t` la fatiga de
cada resorte y `P t` qué necesidades tienen una perturbación abierta. -/
structure Corrida (p : Params N) where
  d : Nat → Fin N → Int
  c : Nat → Nat
  F : Nat → Fin N → Nat
  P : Nat → Fin N → Bool
  δ : Nat → Fin N → Int
  a : Nat → Option (Fin N)
  r : Nat → Res
  σ : Nat → Fin N → Int
  paso : ∀ t, PasoCon p (d t) (c t) (F t) (P t) (δ t) (a t) (r t) (σ t) (d (t + 1)) (c (t + 1))
    (F (t + 1))

/-- Condición de calibración: la saciedad de una acción cubre la deriva de todas las necesidades
durante una racha de `k` fallas, el umbral queda por encima de la saciedad máxima y los límites
quedan fuera del alcance de la deriva acumulada. -/
structure Calibrada (p : Params N) : Prop where
  ρ_nn : 0 ≤ p.ρ
  δmin_nn : 0 ≤ p.δmin
  δmin_le : p.δmin ≤ p.ρ
  smin_le : p.smin ≤ p.smax
  smax_lt : p.smax < p.θ
  sacia : ((p.k : Int) + 1) * ((N : Int) * p.ρ) ≤ p.smin
  techo : ∀ i, (N : Int) * (p.θ + p.ρ) + (p.k : Int) * ((N : Int) * p.ρ) < p.L i
  piso : ∀ i, p.smax < p.U i

/-- Invariante: la suma de los desvíos del lado de la deriva está acotada, crece a lo sumo `Nρ`
por cada falla de la racha, y del otro lado ninguna necesidad pasa `smax`. -/
def Inv (p : Params N) (d : Fin N → Int) (c : Nat) : Prop :=
  suma N (fun i => pos (d i)) ≤ (N : Int) * (p.θ + p.ρ) + (c : Int) * ((N : Int) * p.ρ) ∧
  (∀ i, -p.smax ≤ d i) ∧ c ≤ p.k

theorem smin_nn {p : Params N} (hc : Calibrada p) : 0 ≤ p.smin := by
  have h1 : 0 ≤ (N : Int) * p.ρ := Int.mul_nonneg (by omega) hc.ρ_nn
  have h2 : 0 ≤ ((p.k : Int) + 1) * ((N : Int) * p.ρ) := Int.mul_nonneg (by omega) h1
  have := hc.sacia
  omega

/-- El invariante implica estar viva. -/
theorem inv_viva {p : Params N} (hc : Calibrada p) {d : Fin N → Int} {c : Nat}
    (h : Inv p d c) : viva p d := by
  obtain ⟨hs, hpiso, hk⟩ := h
  intro i
  have h1 : pos (d i) ≤ suma N (fun i => pos (d i)) :=
    le_suma N (fun i => pos (d i)) (fun i => by simp [pos]; omega) i
  have hQ : 0 ≤ (N : Int) * p.ρ := Int.mul_nonneg (by omega) hc.ρ_nn
  have h2 : (c : Int) * ((N : Int) * p.ρ) ≤ (p.k : Int) * ((N : Int) * p.ρ) :=
    Int.mul_le_mul_of_nonneg_right (by omega) hQ
  have h3 := hc.techo i
  have h4 := hc.piso i
  have h5 := hpiso i
  have h6 : d i ≤ pos (d i) := Int.le_max_right 0 (d i)
  constructor <;> omega

/-- El invariante se conserva con la deriva y la acción, para toda elección del entorno. -/
theorem inv_base {p : Params N} (hc : Calibrada p) {d : Fin N → Int} {c : Nat}
    {P : Fin N → Bool} {δ : Fin N → Int} {a : Option (Fin N)} {r : Res} {d' : Fin N → Int}
    {c' : Nat} (hi : Inv p d c) (hp : Base p d c P δ a r d' c') : Inv p d' c' := by
  obtain ⟨hs, hpiso, hk⟩ := hi
  obtain ⟨hδ, _, hforz, hnz, hm⟩ := hp
  have hQ : 0 ≤ (N : Int) * p.ρ := Int.mul_nonneg (by omega) hc.ρ_nn
  have hsmin := smin_nn hc
  have hθ := hc.smax_lt
  have hsle := hc.smin_le
  have hρ := hc.ρ_nn
  have hδ0 := hc.δmin_nn
  -- Sin necesidades forzadas, cada desvío nuevo queda bajo `θ + ρ`.
  have cota_libre : ∀ (f : Fin N → Int), (∀ i, f i ≤ p.θ + p.ρ) →
      suma N (fun i => pos (f i)) ≤ (N : Int) * (p.θ + p.ρ) := by
    intro f hf
    have := suma_mono N (fun i => pos (f i)) (fun _ => p.θ + p.ρ)
      (fun i => by have := hf i; simp [pos]; omega)
    rw [suma_const] at this
    exact this
  -- Sumando la deriva, la suma crece a lo sumo `Nρ`.
  have cota_deriva : suma N (fun i => pos (d i + δ i)) ≤
      suma N (fun i => pos (d i)) + (N : Int) * p.ρ := by
    have := suma_mono N (fun i => pos (d i + δ i)) (fun i => pos (d i) + p.ρ)
      (fun i => by have := hδ i; simp [pos]; omega)
    rw [suma_add_const] at this
    exact this
  cases a with
  | none =>
    cases r with
    | nada =>
      obtain ⟨hc', hd'⟩ := hm
      have hlibre : ∀ i, ¬ forzada p d i := by
        intro i hi
        obtain ⟨j, hj, _⟩ := hforz ⟨i, hi⟩
        cases hj
      refine ⟨?_, ?_, by omega⟩
      · have h1 : suma N (fun i => pos (d' i)) ≤ (N : Int) * (p.θ + p.ρ) := by
          apply cota_libre
          intro i
          have := hlibre i
          simp only [forzada] at this
          have := hδ i
          rw [hd' i]
          omega
        have : (0 : Int) ≤ (c' : Int) * ((N : Int) * p.ρ) := Int.mul_nonneg (by omega) hQ
        omega
      · intro i
        have := hpiso i
        have := hδ i
        rw [hd' i]
        omega
    | falla => exact absurd hm id
    | exito s => exact absurd hm id
  | some j =>
    cases r with
    | nada => exact absurd hm id
    | falla =>
      obtain ⟨hc', hck, hd'⟩ := hm
      refine ⟨?_, ?_, hck⟩
      · have h1 : suma N (fun i => pos (d' i)) = suma N (fun i => pos (d i + δ i)) := by
          congr 1
          funext i
          rw [hd' i]
        rw [h1, hc']
        have : ((c + 1 : Nat) : Int) * ((N : Int) * p.ρ) =
            (c : Int) * ((N : Int) * p.ρ) + (N : Int) * p.ρ := by grind
        omega
      · intro i
        have := hpiso i
        have := hδ i
        rw [hd' i]
        omega
    | exito s =>
      obtain ⟨hs1, hs2, hc', hd'⟩ := hm
      refine ⟨?_, ?_, by omega⟩
      · rw [hc']
        rw [show ((0 : Nat) : Int) * ((N : Int) * p.ρ) = 0 from by simp, Int.add_zero]
        by_cases hf : ∃ i, forzada p d i
        · -- Alguna forzada: el agente actuó sobre una forzada, del lado de la deriva.
          obtain ⟨j', hj', hfj⟩ := hforz hf
          cases hj'
          have hpj := hpiso j
          have hdj : p.θ ≤ d j := by
            simp only [forzada] at hfj
            omega
          have hcj : d' j = d j - s + δ j := by
            rw [hd' j]
            simp [hacia]
            omega
          have h1 := suma_le_sub N (fun i => pos (d' i)) (fun i => pos (d i) + p.ρ) j p.smin
            (fun i hi => by
              have := hδ i
              show pos (d' i) ≤ pos (d i) + p.ρ
              rw [hd' i]
              simp [hi, pos]
              omega)
            (by
              have := hδ j
              show pos (d' j) + p.smin ≤ pos (d j) + p.ρ
              simp only [pos]
              rw [hcj]
              omega)
          rw [suma_add_const] at h1
          have h2 : ((c : Int) + 1) * ((N : Int) * p.ρ) ≤ ((p.k : Int) + 1) * ((N : Int) * p.ρ) :=
            Int.mul_le_mul_of_nonneg_right (by omega) hQ
          have h3 : ((c : Int) + 1) * ((N : Int) * p.ρ) =
              (c : Int) * ((N : Int) * p.ρ) + (N : Int) * p.ρ := by grind
          have := hc.sacia
          omega
        · -- Ninguna forzada: todos los desvíos nuevos quedan bajo `θ + ρ`.
          apply cota_libre
          intro i
          have hfi : ¬ forzada p d i := fun h => hf ⟨i, h⟩
          simp only [forzada] at hfi
          have := hδ i
          rw [hd' i]
          by_cases hij : i = j
          · subst hij
            simp only [if_true, hacia]
            split <;> omega
          · simp only [hij, if_false]
            omega
      · intro i
        have := hpiso i
        have := hδ i
        rw [hd' i]
        by_cases hij : i = j
        · subst hij
          simp only [if_true, hacia]
          split
          · -- Del lado de la deriva: si estaba forzada, `d ≥ θ > s`; si no, `d - s ≥ -smax`.
            omega
          · omega
        · simp only [hij, if_false]
          omega

/-- El resorte sólo acerca al equilibrio sin cruzarlo: conserva el invariante. -/
theorem inv_resorte {p : Params N} (hc : Calibrada p) {y σ d' : Fin N → Int} {F : Fin N → Nat}
    {P : Fin N → Bool} {a : Option (Fin N)} {c : Nat} (hi : Inv p y c) (hr : Resorte p F P a y σ) (hd : ∀ i, d' i = y i - σ i) :
    Inv p d' c := by
  obtain ⟨hs, hpiso, hk⟩ := hi
  have hsmax : 0 ≤ p.smax := by have := smin_nn hc; have := hc.smin_le; omega
  refine ⟨?_, ?_, hk⟩
  · have := suma_mono N (fun i => pos (d' i)) (fun i => pos (y i)) (fun i => by
      have := (hr i).1
      show pos (d' i) ≤ pos (y i)
      rw [hd i]
      simp only [pos]
      omega)
    omega
  · intro i
    rw [hd i]
    have := hpiso i
    rcases (hr i).2 with h0 | ⟨_, hy, _, hσ, _⟩
    · omega
    · omega

/-- El invariante se conserva en cada tick completo. -/
theorem inv_paso {p : Params N} (hc : Calibrada p) {d : Fin N → Int} {c : Nat} {F : Fin N → Nat}
    {P : Fin N → Bool} {δ : Fin N → Int} {a : Option (Fin N)} {r : Res} {σ : Fin N → Int}
    {d' : Fin N → Int} {c' : Nat} {F' : Fin N → Nat} (hi : Inv p d c)
    (hp : PasoCon p d c F P δ a r σ d' c' F') :
    Inv p d' c' := by
  obtain ⟨y, hb, hr, hd, _⟩ := hp
  exact inv_resorte hc (inv_base hc hi hb) hr hd

/-- **Supervivencia.** Bajo la calibración, toda corrida que empieza en el invariante vive para
siempre, para toda realización del azar y toda racha de hasta `k` fallas. -/
theorem sobrevive {p : Params N} (hc : Calibrada p) (C : Corrida p) (h0 : Inv p (C.d 0) (C.c 0)) :
    ∀ t, viva p (C.d t) := by
  have hinv : ∀ t, Inv p (C.d t) (C.c t) := by
    intro t
    induction t with
    | zero => exact h0
    | succ t ih => exact inv_paso hc ih (C.paso t)
  exact fun t => inv_viva hc (hinv t)

/-! ## La negligencia mata (A4) y hay que atender a todas -/

/-- Reserva del resorte: cuánta fuerza le queda antes de agotarse. -/
def reserva (p : Params N) (f : Nat) : Int := max 0 ((p.K : Int) - f)

/-- Potencial de una necesidad: su desvío menos `K` veces la reserva de su resorte. -/
def potencial (p : Params N) (x : Int) (f : Nat) : Int := x - (p.K : Int) * reserva p f

theorem reserva_le {p : Params N} (f : Nat) : reserva p f ≤ p.K := by unfold reserva; omega

theorem reserva_nn {p : Params N} (f : Nat) : 0 ≤ reserva p f := by unfold reserva; omega

theorem reserva_anti {p : Params N} {f f' : Nat} (h : f ≤ f') : reserva p f' ≤ reserva p f := by
  unfold reserva; omega

/-- **Un tick de negligencia.** Si la dinámica basal de `i` no está pausada (ni perturbación abierta
ni acción sobre ella), su potencial crece al menos `δmin`: si el resorte no tira, la deriva empuja;
si tira, devuelve a lo sumo su reserva y gasta al menos una unidad de ella, que vale `K`. -/
theorem potencial_tick {p : Params N} {d : Fin N → Int} {c : Nat} {F : Fin N → Nat}
    {P : Fin N → Bool} {δ : Fin N → Int} {a : Option (Fin N)} {r : Res} {σ : Fin N → Int}
    {d' : Fin N → Int} {c' : Nat} {F' : Fin N → Nat}
    (hp : PasoCon p d c F P δ a r σ d' c' F') (i : Fin N) (hi : ¬ pausada P a i) :
    potencial p (d i) (F i) + p.δmin ≤ potencial p (d' i) (F' i) := by
  obtain ⟨y, hb, hr, hd, hf⟩ := hp
  have hδi := hb.2.1 i hi
  have hai : a ≠ some i := fun h => hi (Or.inr h)
  -- Sin acción sobre `i`, después de la deriva y la acción `i` sólo derivó.
  have hy : y i = d i + δ i := by
    obtain ⟨_, _, _, _, hm⟩ := hb
    revert hm
    cases a with
    | none =>
      cases r with
      | nada => intro hm; exact hm.2 i
      | falla => intro hm; exact absurd hm id
      | exito s => intro hm; exact absurd hm id
    | some j =>
      have hji : i ≠ j := fun e => hai (by rw [e])
      cases r with
      | nada => intro hm; exact absurd hm id
      | falla => intro hm; exact hm.2.2 i
      | exito s =>
        intro hm
        rw [hm.2.2.2 i]
        simp [hji]
  have hFi := hf i
  have hK : (0 : Int) ≤ p.K := by omega
  unfold potencial
  rw [hd i, hy]
  by_cases hσ : 0 < σ i
  · rw [if_pos hσ] at hFi
    have hcap : σ i + (F i : Int) ≤ p.K := by
      rcases (hr i).2 with h0 | ⟨_, _, _, _, h4⟩
      · omega
      · exact h4
    have r1 : reserva p (F i) = (p.K : Int) - F i := by unfold reserva; omega
    have r2 : reserva p (F' i) ≤ (p.K : Int) - F i - 1 := by unfold reserva; omega
    have m2 : (p.K : Int) * reserva p (F' i) ≤ (p.K : Int) * ((p.K : Int) - F i - 1) :=
      Int.mul_le_mul_of_nonneg_left r2 hK
    have m : (p.K : Int) * ((p.K : Int) - F i - 1) = (p.K : Int) * ((p.K : Int) - F i) - p.K := by
      grind
    rw [r1]
    omega
  · rw [if_neg hσ] at hFi
    have h0 : σ i = 0 := by have := (hr i).1; omega
    have m : (p.K : Int) * reserva p (F' i) ≤ (p.K : Int) * reserva p (F i) :=
      Int.mul_le_mul_of_nonneg_left (reserva_anti (by omega)) hK
    omega

/-- Sin acciones ni perturbaciones sobre `i`, su potencial crece al menos `δmin` por tick. -/
theorem potencial_crece {p : Params N} (C : Corrida p) (i : Fin N) :
    ∀ H, (∀ t, t < H → ¬ pausada (C.P t) (C.a t) i) →
      potencial p (C.d 0 i) (C.F 0 i) + (H : Int) * p.δmin ≤ potencial p (C.d H i) (C.F H i) := by
  intro H
  induction H with
  | zero => intro _; simp
  | succ H ih =>
    intro h
    have ih' := ih (fun t ht => h t (by omega))
    have := potencial_tick (C.paso H) i (h H (by omega))
    have e : ((H + 1 : Nat) : Int) * p.δmin = (H : Int) * p.δmin + p.δmin := by grind
    omega

/-- El potencial está entre el desvío menos `K²` y el desvío. -/
theorem potencial_cotas {p : Params N} (x : Int) (f : Nat) :
    x - (p.K : Int) * p.K ≤ potencial p x f ∧ potencial p x f ≤ x := by
  have hK : (0 : Int) ≤ p.K := by omega
  have m0 : (p.K : Int) * reserva p f ≤ (p.K : Int) * p.K :=
    Int.mul_le_mul_of_nonneg_left (reserva_le f) hK
  have m1 : 0 ≤ (p.K : Int) * reserva p f := Int.mul_nonneg hK (reserva_nn f)
  unfold potencial
  omega

/-- **Negligencia (A4).** La dinámica basal sola lleva una necesidad a su límite: si en `H` ticks el
agente no actuó sobre ella, no tuvo perturbaciones, y `H · δmin ≥ L i + U i + K²`, el agente muere.
El resorte retrasa la muerte a lo sumo lo que vale su reserva, `K²`, y no puede evitarla porque se
fatiga. -/
theorem negligencia {p : Params N} (C : Corrida p) (i : Fin N) (H : Nat)
    (hH : p.L i + p.U i + (p.K : Int) * p.K ≤ (H : Int) * p.δmin)
    (h : ∀ t, t < H → ¬ pausada (C.P t) (C.a t) i)
    (h0 : viva p (C.d 0)) : ¬ viva p (C.d H) := by
  intro hv
  have hp := potencial_crece C i H h
  have c0 := (potencial_cotas (p := p) (C.d 0 i) (C.F 0 i)).1
  have cH := (potencial_cotas (p := p) (C.d H i) (C.F H i)).2
  have := (h0 i).1
  have := (hv i).2
  omega

/-- **Atender a todas.** Si el agente llega vivo a `H` con `H · δmin ≥ L i + U i + K²`, en algún
tick actuó sobre la necesidad `i` o una perturbación la pausó. Vale para cada `i`. -/
theorem atiende_a_todas {p : Params N} (C : Corrida p) (H : Nat)
    (hH : ∀ i, p.L i + p.U i + (p.K : Int) * p.K ≤ (H : Int) * p.δmin)
    (h0 : viva p (C.d 0)) (hv : viva p (C.d H)) :
    ∀ i, ∃ t, t < H ∧ (C.a t = some i ∨ C.P t i = true) := by
  intro i
  apply Classical.byContradiction
  intro hno
  apply negligencia C i H (hH i) _ h0 hv
  intro t ht hpa
  rcases hpa with hP | ha
  · exact hno ⟨t, ht, Or.inr hP⟩
  · exact hno ⟨t, ht, Or.inl ha⟩

/-! ## El equilibrio perfecto dura lo que aguanta el resorte (A6) -/

/-- Un tick sin perturbaciones, con todas las necesidades en el equilibrio, que termina también en
el equilibrio: el agente no pudo actuar, así que fue el resorte el que devolvió toda la deriva, y se
fatigó. -/
theorem tick_en_equilibrio {p : Params N} (C : Corrida p) (hδ : 0 < p.δmin) (u : Nat)
    (hP : ∀ i, C.P u i = false) (h0 : ∀ i, C.d u i = 0) (h1 : ∀ i, C.d (u + 1) i = 0)
    (i : Fin N) : C.F u i + 1 ≤ C.F (u + 1) i ∧ C.F u i + 1 ≤ p.K := by
  obtain ⟨y, hb, hr, hd, hf⟩ := C.paso u
  obtain ⟨hδs, hδp, _, hnz, hm⟩ := hb
  have hna : C.a u = none := by
    cases ha : C.a u with
    | none => rfl
    | some j => exact absurd (h0 j) (hnz j ha)
  have hnp : ¬ pausada (C.P u) (C.a u) i := by
    intro h
    rcases h with h | h
    · rw [hP i] at h
      cases h
    · rw [hna] at h
      cases h
  have hy : y i = C.d u i + C.δ u i := by
    rw [hna] at hm
    revert hm
    cases C.r u with
    | nada => intro hm; exact hm.2 i
    | falla => intro hm; exact absurd hm id
    | exito s => intro hm; exact absurd hm id
  have hσ : 0 < C.σ u i := by
    have := hd i
    have := hδp i hnp
    rw [h1 i, hy, h0 i] at *
    omega
  have hF := hf i
  rw [if_pos hσ] at hF
  have hcap : C.σ u i + (C.F u i : Int) ≤ p.K := by
    rcases (hr i).2 with h | ⟨_, _, _, _, h4⟩
    · omega
    · exact h4
  exact ⟨hF, by omega⟩

/-- **Centro inhabitable.** Con al menos una necesidad y `δmin > 0`, si durante `m` ticks seguidos
sin perturbaciones todas las necesidades están en su equilibrio, `m ≤ K`: en el equilibrio el agente
no puede actuar (A2, A6), la deriva lo saca (A4) y sólo el resorte lo sostiene, mientras no se
agota. -/
theorem centro_inhabitable {p : Params N} (C : Corrida p) (hN : 0 < N) (hδ : 0 < p.δmin)
    (t m : Nat) (hP : ∀ s, s < m → ∀ i, C.P (t + s) i = false)
    (h : ∀ s, s ≤ m → ∀ i, C.d (t + s) i = 0) : m ≤ p.K := by
  let i₀ : Fin N := ⟨0, hN⟩
  have crece : ∀ s, s ≤ m → s ≤ C.F (t + s) i₀ := by
    intro s
    induction s with
    | zero => intro _; omega
    | succ s ih =>
      intro hs
      have hF := (tick_en_equilibrio C hδ (t + s) (hP s (by omega)) (h s (by omega))
        (fun i => by have := h (s + 1) hs i; rwa [← Nat.add_assoc] at this) i₀).1
      have hih := ih (by omega)
      show s + 1 ≤ C.F (t + s + 1) i₀
      omega
  cases m with
  | zero => omega
  | succ m =>
    have h1 := (tick_en_equilibrio C hδ (t + m) (hP m (by omega)) (h m (by omega))
      (fun i => by have := h (m + 1) (by omega) i; rwa [← Nat.add_assoc] at this) i₀).2
    have := crece m (by omega)
    omega

/-! ## Ningún horario cumple A2 (A1) -/

/-- **A1 — Autonomía.** Canon: «La conducta del agente depende de su estado interno: ante el mismo
estímulo externo, un estado distinto de sus necesidades produce otra conducta.» Ninguna regla que
decida la acción sólo por el tiempo (un horario, un latido) cumple las condiciones de A2 en todos
los estados: la conducta tiene que depender del estado interno. -/
theorem sin_horario (p : Params N) (hN : 0 < N) :
    ¬ ∃ g : Nat → Option (Fin N), ∀ t (d : Fin N → Int),
      ((∃ i, forzada p d i) → ∃ j, g t = some j ∧ forzada p d j) ∧
      (∀ j, g t = some j → d j ≠ 0) := by
  intro ⟨g, hg⟩
  have hcero := (hg 0 (fun _ => 0)).2
  obtain ⟨j, hj, _⟩ := (hg 0 (fun _ => p.θ)).1 ⟨⟨0, hN⟩, Or.inl (Int.le_refl _)⟩
  exact hcero j hj rfl

/-- **Imposibilidad de la activación cronometrada (A1 y A2).** Un agente que sólo puede actuar en
los latidos de un reloj (`B t`), aunque en cada latido decida según su estado, no cumple A2 si hay
algún tick que no es latido: en ese tick, si una necesidad llegó al umbral, A2 lo obliga a actuar y
el reloj se lo impide. Sólo un reloj que late en todos los ticks es compatible con A2, y entonces ya
no es el reloj el que decide. -/
theorem imposibilidad_activacion_cronometrada (p : Params N) (hN : 0 < N) (B : Nat → Prop)
    (hB : ∃ u, ¬ B u) :
    ¬ ∃ π : Nat → (Fin N → Int) → Option (Fin N),
      (∀ t d, ¬ B t → π t d = none) ∧
      (∀ t (d : Fin N → Int), (∃ i, forzada p d i) → ∃ j, π t d = some j ∧ forzada p d j) := by
  intro ⟨π, hreloj, hA2⟩
  obtain ⟨u, hu⟩ := hB
  obtain ⟨j, hj, _⟩ := hA2 u (fun _ => p.θ) ⟨⟨0, hN⟩, Or.inl (Int.le_refl _)⟩
  rw [hreloj u _ hu] at hj
  cases hj

/-! ## Existe un régimen que se equivoca y sobrevive (A5) -/

section existencia

open Classical

/-- Política de prueba: actúa sobre una forzada si hay; si no, sobre cualquiera fuera del
equilibrio. -/
noncomputable def elegir (p : Params N) (d : Fin N → Int) : Option (Fin N) :=
  if h : ∃ i, forzada p d i then some (Classical.choose h)
  else if h2 : ∃ i, d i ≠ 0 then some (Classical.choose h2) else none

/-- Entorno de prueba: falla mientras puede (racha menor que `k`) y si no, la acción sacia `smin`. -/
def resultado (p : Params N) (a : Option (Fin N)) (c : Nat) : Res :=
  match a with
  | none => .nada
  | some _ => if c < p.k then .falla else .exito p.smin

/-- Aplica una acción y su resultado, con deriva `ρ` en todas las necesidades. -/
def aplicar (p : Params N) (d : Fin N → Int) (c : Nat) (a : Option (Fin N)) (r : Res) :
    (Fin N → Int) × Nat :=
  match a, r with
  | some j, .exito s => (fun i => (if i = j then hacia (d i) s else d i) + p.ρ, 0)
  | some _, .falla => (fun i => d i + p.ρ, c + 1)
  | _, _ => (fun i => d i + p.ρ, c)

/-- La corrida de prueba, desde el equilibrio perfecto. -/
noncomputable def estado (p : Params N) : Nat → (Fin N → Int) × Nat
  | 0 => (fun _ => 0, 0)
  | t + 1 =>
    let x := estado p t
    aplicar p x.1 x.2 (elegir p x.1) (resultado p (elegir p x.1) x.2)

theorem elegir_forzada {p : Params N} {d : Fin N → Int} (hf : ∃ i, forzada p d i) :
    ∃ j, elegir p d = some j ∧ forzada p d j := by
  refine ⟨Classical.choose hf, ?_, Classical.choose_spec hf⟩
  unfold elegir
  rw [dif_pos hf]

theorem elegir_nz {p : Params N} (hc : Calibrada p) {d : Fin N → Int} {j : Fin N}
    (hj : elegir p d = some j) : d j ≠ 0 := by
  unfold elegir at hj
  by_cases hf : ∃ i, forzada p d i
  · rw [dif_pos hf] at hj
    cases hj
    have := Classical.choose_spec hf
    simp only [forzada] at this
    have := hc.smax_lt
    have := smin_nn hc
    have := hc.smin_le
    omega
  · rw [dif_neg hf] at hj
    by_cases h2 : ∃ i, d i ≠ 0
    · rw [dif_pos h2] at hj
      cases hj
      exact Classical.choose_spec h2
    · rw [dif_neg h2] at hj
      cases hj

theorem elegir_some {p : Params N} {d : Fin N → Int} (h : ∃ i, d i ≠ 0) :
    ∃ j, elegir p d = some j := by
  unfold elegir
  by_cases hf : ∃ i, forzada p d i
  · rw [dif_pos hf]
    exact ⟨_, rfl⟩
  · rw [dif_neg hf, dif_pos h]
    exact ⟨_, rfl⟩

theorem elegir_none {p : Params N} (hc : Calibrada p) {d : Fin N → Int} (h : ¬ ∃ i, d i ≠ 0) :
    elegir p d = none := by
  have h0 : ∀ i, d i = 0 := fun i => Classical.byContradiction (fun hi => h ⟨i, hi⟩)
  have hf : ¬ ∃ i, forzada p d i := by
    intro ⟨i, hi⟩
    simp only [forzada, h0 i] at hi
    have := hc.smax_lt
    have := smin_nn hc
    have := hc.smin_le
    omega
  unfold elegir
  rw [dif_neg hf, dif_neg h]

theorem estado_k (p : Params N) : ∀ t, (estado p t).2 ≤ p.k := by
  intro t
  induction t with
  | zero => simp [estado]
  | succ t ih =>
    show (aplicar p (estado p t).1 (estado p t).2 (elegir p (estado p t).1)
      (resultado p (elegir p (estado p t).1) (estado p t).2)).2 ≤ p.k
    cases elegir p (estado p t).1 with
    | none => exact ih
    | some j =>
      unfold resultado
      by_cases hk : (estado p t).2 < p.k
      · rw [if_pos hk]
        show (estado p t).2 + 1 ≤ p.k
        omega
      · rw [if_neg hk]
        show 0 ≤ p.k
        omega

theorem estado_succ (p : Params N) (t : Nat) : estado p (t + 1) =
    aplicar p (estado p t).1 (estado p t).2 (elegir p (estado p t).1)
      (resultado p (elegir p (estado p t).1) (estado p t).2) := rfl

theorem base_estado (p : Params N) (hc : Calibrada p) (t : Nat) :
    Base p (estado p t).1 (estado p t).2 (fun _ => false) (fun _ => p.ρ) (elegir p (estado p t).1)
      (resultado p (elegir p (estado p t).1) (estado p t).2)
      (estado p (t + 1)).1 (estado p (t + 1)).2 := by
  have hk := estado_k p t
  refine ⟨fun _ => ⟨hc.ρ_nn, Int.le_refl _⟩, fun _ _ => hc.δmin_le, fun hf => elegir_forzada hf,
    fun j hj => elegir_nz hc hj, ?_⟩
  rw [estado_succ]
  generalize elegir p (estado p t).1 = a
  cases a with
  | none => exact ⟨rfl, fun _ => rfl⟩
  | some j =>
    by_cases hck : (estado p t).2 < p.k
    · rw [show resultado p (some j) (estado p t).2 = Res.falla from by simp [resultado, hck]]
      exact ⟨rfl, by show (estado p t).2 + 1 ≤ p.k; omega, fun _ => rfl⟩
    · rw [show resultado p (some j) (estado p t).2 = Res.exito p.smin from by
        simp [resultado, hck]]
      exact ⟨Int.le_refl _, hc.smin_le, rfl, fun _ => rfl⟩

/-- En la corrida de prueba no hay perturbaciones, el resorte no tira (el peor caso) y la fatiga
queda en 0. -/
theorem paso_estado (p : Params N) (hc : Calibrada p) (t : Nat) :
    PasoCon p (estado p t).1 (estado p t).2 (fun _ => 0) (fun _ => false) (fun _ => p.ρ)
      (elegir p (estado p t).1) (resultado p (elegir p (estado p t).1) (estado p t).2)
      (fun _ => 0) (estado p (t + 1)).1 (estado p (t + 1)).2 (fun _ => 0) := by
  refine ⟨(estado p (t + 1)).1, base_estado p hc t, fun _ => ⟨Int.le_refl _, Or.inl rfl⟩,
    fun _ => by simp, fun i => by simp⟩

/-- La corrida de prueba como `Corrida`. -/
noncomputable def corrida_prueba (p : Params N) (hc : Calibrada p) : Corrida p where
  d t := (estado p t).1
  c t := (estado p t).2
  F _ := fun _ => 0
  P _ := fun _ => false
  δ _ := fun _ => p.ρ
  a t := elegir p (estado p t).1
  r t := resultado p (elegir p (estado p t).1) (estado p t).2
  σ _ := fun _ => 0
  paso t := paso_estado p hc t

/-- En la corrida de prueba hay al menos una falla en cada ventana de cuatro ticks. -/
theorem fallas_frecuentes (p : Params N) (hc : Calibrada p) (hN : 0 < N) (hk : 1 ≤ p.k)
    (hρ : 0 < p.ρ) :
    ∀ t, ∃ t', t ≤ t' ∧ t' ≤ t + 3 ∧ (corrida_prueba p hc).r t' = Res.falla := by
  -- Fuera del equilibrio y con la racha por debajo de `k`, el tick es una falla.
  have falla_si : ∀ t, (∃ i, (estado p t).1 i ≠ 0) → (estado p t).2 < p.k →
      (corrida_prueba p hc).r t = Res.falla := by
    intro t h hck
    obtain ⟨j, hj⟩ := elegir_some (p := p) h
    show resultado p (elegir p (estado p t).1) (estado p t).2 = Res.falla
    rw [hj]
    simp only [resultado, hck, if_true]
  -- Fuera del equilibrio y con la racha en `k`, la acción tiene efecto y la racha vuelve a 0.
  have exito_si : ∀ t, (∃ i, (estado p t).1 i ≠ 0) → ¬ (estado p t).2 < p.k →
      (estado p (t + 1)).2 = 0 := by
    intro t h hck
    obtain ⟨j, hj⟩ := elegir_some (p := p) h
    rw [estado_succ, hj]
    simp only [resultado, hck, if_false, aplicar]
  -- Tras un tick en el equilibrio perfecto, todas se alejan y la racha no cambia.
  have tras_cero : ∀ t, ¬ (∃ i, (estado p t).1 i ≠ 0) →
      (∃ i, (estado p (t + 1)).1 i ≠ 0) ∧ (estado p (t + 1)).2 = (estado p t).2 := by
    intro t h
    have h0 : ∀ i, (estado p t).1 i = 0 :=
      fun i => Classical.byContradiction (fun hi => h ⟨i, hi⟩)
    rw [estado_succ, elegir_none hc h]
    refine ⟨⟨⟨0, hN⟩, ?_⟩, rfl⟩
    show (estado p t).1 ⟨0, hN⟩ + p.ρ ≠ 0
    rw [h0]
    omega
  intro t
  by_cases h1 : ∃ i, (estado p t).1 i ≠ 0
  · by_cases hc1 : (estado p t).2 < p.k
    · exact ⟨t, by omega, by omega, falla_si t h1 hc1⟩
    · have hc2 := exito_si t h1 hc1
      by_cases h2 : ∃ i, (estado p (t + 1)).1 i ≠ 0
      · exact ⟨t + 1, by omega, by omega, falla_si (t + 1) h2 (by omega)⟩
      · obtain ⟨h3, hc3⟩ := tras_cero (t + 1) h2
        exact ⟨t + 1 + 1, by omega, by omega, falla_si (t + 1 + 1) h3 (by omega)⟩
  · obtain ⟨h2, hc2⟩ := tras_cero t h1
    by_cases hc1 : (estado p t).2 < p.k
    · exact ⟨t + 1, by omega, by omega, falla_si (t + 1) h2 (by omega)⟩
    · have hc3 := exito_si (t + 1) h2 (by omega)
      by_cases h3 : ∃ i, (estado p (t + 1 + 1)).1 i ≠ 0
      · exact ⟨t + 1 + 1, by omega, by omega, falla_si (t + 1 + 1) h3 (by omega)⟩
      · obtain ⟨h4, hc4⟩ := tras_cero (t + 1 + 1) h3
        exact ⟨t + 1 + 1 + 1, by omega, by omega, falla_si (t + 1 + 1 + 1) h4 (by omega)⟩

/-- La corrida de prueba empieza en el equilibrio perfecto, dentro del invariante. -/
theorem inv_inicial (p : Params N) (hc : Calibrada p) :
    Inv p ((corrida_prueba p hc).d 0) ((corrida_prueba p hc).c 0) := by
  have hθρ : 0 ≤ p.θ + p.ρ := by
    have := hc.smax_lt
    have := smin_nn hc
    have := hc.smin_le
    have := hc.ρ_nn
    omega
  refine ⟨?_, ?_, ?_⟩
  · show suma N (fun i => pos ((estado p 0).1 i)) ≤
      (N : Int) * (p.θ + p.ρ) + (((estado p 0).2 : Nat) : Int) * ((N : Int) * p.ρ)
    have e : (fun i => pos ((estado p 0).1 i)) = (fun _ => (0 : Int)) := by
      funext i
      simp [estado, pos]
    have e2 : (((estado p 0).2 : Nat) : Int) = 0 := rfl
    rw [e, suma_const, e2]
    have : 0 ≤ (N : Int) * (p.θ + p.ρ) := Int.mul_nonneg (by omega) hθρ
    simp only [Int.mul_zero, Int.zero_mul, Int.add_zero]
    exact this
  · intro i
    show -p.smax ≤ (estado p 0).1 i
    have := smin_nn hc
    have := hc.smin_le
    simp only [estado]
    omega
  · show (estado p 0).2 ≤ p.k
    simp [estado]

end existencia

/-! ## Si una acción no alcanza la deriva del resto del organismo, el agente muere -/

/-- La necesidad sobre la que el agente actúa tiene su dinámica basal pausada: su potencial baja a
lo sumo `smax`, lo que devuelve la acción. -/
theorem potencial_tick_actuada {p : Params N} (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    {d : Fin N → Int} {c : Nat} {F : Fin N → Nat} {P : Fin N → Bool} {δ : Fin N → Int}
    {a : Option (Fin N)} {r : Res} {σ : Fin N → Int} {d' : Fin N → Int} {c' : Nat}
    {F' : Fin N → Nat} (hp : PasoCon p d c F P δ a r σ d' c' F') (j : Fin N) (ha : a = some j) :
    potencial p (d j) (F j) - p.smax ≤ potencial p (d' j) (F' j) := by
  obtain ⟨y, hb, hr, hd, hf⟩ := hp
  have hσ : σ j = 0 := by
    rcases (hr j).2 with h0 | ⟨hnp, _⟩
    · exact h0
    · exact absurd (Or.inr ha) hnp
  have hδj := (hb.1 j).1
  have hy : d j - p.smax ≤ y j := by
    obtain ⟨_, _, _, _, hm⟩ := hb
    subst ha
    revert hm
    cases r with
    | nada => intro hm; exact absurd hm id
    | falla => intro hm; rw [hm.2.2 j]; omega
    | exito s =>
      intro hm
      obtain ⟨hs1, hs2, _, hd'⟩ := hm
      rw [hd' j]
      simp only [if_true, hacia]
      split <;> omega
  have hFj := hf j
  have hK : (0 : Int) ≤ p.K := by omega
  have m : (p.K : Int) * reserva p (F' j) ≤ (p.K : Int) * reserva p (F j) :=
    Int.mul_le_mul_of_nonneg_left (reserva_anti (by split at hFj <;> omega)) hK
  unfold potencial
  rw [hd j, hσ]
  omega

/-- Sin perturbaciones, el potencial total crece por tick al menos `(N - 1) · δmin - smax`: las
necesidades sobre las que el agente no actúa derivan, y la que atiende baja a lo sumo `smax`. -/
theorem potencial_total_crece {p : Params N} (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    (hδ : 0 ≤ p.δmin) {d : Fin N → Int} {c : Nat} {F : Fin N → Nat} {P : Fin N → Bool}
    {δ : Fin N → Int} {a : Option (Fin N)} {r : Res} {σ : Fin N → Int} {d' : Fin N → Int}
    {c' : Nat} {F' : Fin N → Nat} (hp : PasoCon p d c F P δ a r σ d' c' F')
    (hP : ∀ i, P i = false) :
    suma N (fun i => potencial p (d i) (F i)) + ((N : Int) - 1) * p.δmin - p.smax ≤
      suma N (fun i => potencial p (d' i) (F' i)) := by
  have e : ((N : Int) - 1) * p.δmin = (N : Int) * p.δmin - p.δmin := by grind
  cases ha : a with
  | none =>
    have := suma_mono N (fun i => potencial p (d i) (F i) + p.δmin)
      (fun i => potencial p (d' i) (F' i)) (fun i => by
        apply potencial_tick hp i
        intro h
        rcases h with h | h
        · rw [hP i] at h
          cases h
        · rw [ha] at h
          cases h)
    rw [suma_add_const] at this
    have := hsm
    omega
  | some j =>
    have := suma_le_sub N (fun i => potencial p (d i) (F i) + p.δmin)
      (fun i => potencial p (d' i) (F' i)) j (-p.δmin - p.smax)
      (fun i hi => by
        apply potencial_tick hp i
        intro h
        rcases h with h | h
        · rw [hP i] at h
          cases h
        · rw [ha] at h
          exact hi (Option.some.inj h).symm)
      (by
        have := potencial_tick_actuada hs hsm hp j ha
        show potencial p (d j) (F j) + p.δmin + (-p.δmin - p.smax) ≤ potencial p (d' j) (F' j)
        omega)
    rw [suma_add_const] at this
    omega

/-- Potencial total de una corrida en el tick `t`. -/
def potencial_total {p : Params N} (C : Corrida p) (t : Nat) : Int :=
  suma N (fun i => potencial p (C.d t i) (C.F t i))

/-- **Insuficiencia.** Sin perturbaciones, si una acción no alcanza la deriva mínima del resto del
organismo (`smax < (N - 1) · δmin`), toda corrida muere, haga lo que haga el agente. Los resortes
no la salvan: lo que devuelven lo pagan con fatiga. -/
theorem muere_si_no_alcanza {p : Params N} (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    (hδ : 0 ≤ p.δmin) (hno : p.smax < ((N : Int) - 1) * p.δmin)
    (C : Corrida p) (hP : ∀ t i, C.P t i = false) : ∃ t, ¬ viva p (C.d t) := by
  have hN1 : 1 ≤ N := by
    apply Classical.byContradiction
    intro hN0
    have : N = 0 := by omega
    subst this
    have : ((0 : Nat) : Int) - 1 = -1 := by decide
    rw [this] at hno
    omega
  have hcrece : ∀ t : Nat, potencial_total C 0 + (t : Int) * (((N : Int) - 1) * p.δmin - p.smax) ≤ potencial_total C t := by
    intro t
    induction t with
    | zero => simp
    | succ t ih =>
      have h2 : potencial_total C t + ((N : Int) - 1) * p.δmin - p.smax ≤
          potencial_total C (t + 1) := potencial_total_crece hs hsm hδ (C.paso t) (hP t)
      have : ((t + 1 : Nat) : Int) * (((N : Int) - 1) * p.δmin - p.smax) =
          (t : Int) * (((N : Int) - 1) * p.δmin - p.smax) + (((N : Int) - 1) * p.δmin - p.smax) := by
        grind
      omega
  by_cases h0 : viva p (C.d 0)
  · obtain ⟨T, hT⟩ : ∃ T : Nat,
        suma N p.L + suma N p.U + (N : Int) * ((p.K : Int) * p.K) ≤ (T : Int) :=
      ⟨_, Int.self_le_toNat _⟩
    refine ⟨T, fun hv => ?_⟩
    have hmul : (T : Int) ≤ (T : Int) * (((N : Int) - 1) * p.δmin - p.smax) := by
      have : 0 ≤ (T : Int) * (((N : Int) - 1) * p.δmin - p.smax - 1) :=
        Int.mul_nonneg (by omega) (by omega)
      have e : (T : Int) * (((N : Int) - 1) * p.δmin - p.smax) =
          (T : Int) + (T : Int) * (((N : Int) - 1) * p.δmin - p.smax - 1) := by grind
      omega
    have hlo : -suma N p.U + (N : Int) * (-((p.K : Int) * p.K)) ≤ potencial_total C 0 := by
      have := suma_mono N (fun i => -p.U i + -((p.K : Int) * p.K))
        (fun i => potencial p (C.d 0 i) (C.F 0 i)) (fun i => by
          have := (h0 i).1
          have := (potencial_cotas (p := p) (C.d 0 i) (C.F 0 i)).1
          show -p.U i + -((p.K : Int) * p.K) ≤ potencial p (C.d 0 i) (C.F 0 i)
          omega)
      rw [suma_add_const, suma_neg] at this
      exact this
    have hhi : potencial_total C T ≤ suma N p.L + (N : Int) * (-1) := by
      have := suma_mono N (fun i => potencial p (C.d T i) (C.F T i)) (fun i => p.L i + (-1))
        (fun i => by
          have := (hv i).2
          have := (potencial_cotas (p := p) (C.d T i) (C.F T i)).2
          show potencial p (C.d T i) (C.F T i) ≤ p.L i + (-1)
          omega)
      rw [suma_add_const] at this
      exact this
    have := hcrece T
    have e1 : (N : Int) * (-((p.K : Int) * p.K)) = -((N : Int) * ((p.K : Int) * p.K)) := by grind
    omega
  · exact ⟨0, h0⟩

/-! ## Cada necesidad reclama una cuota de la atención -/

/-- Cuántas veces el agente actuó sobre `i` en los primeros `T` ticks. -/
def atenciones {p : Params N} (C : Corrida p) (i : Fin N) : Nat → Nat
  | 0 => 0
  | t + 1 => atenciones C i t + (if C.a t = some i then 1 else 0)

/-- El potencial de `i` sube `δmin` en cada tick sin atención y baja a lo sumo `smax` en cada tick
con atención. -/
theorem potencial_atenciones {p : Params N} (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    (C : Corrida p) (hP : ∀ t i, C.P t i = false) (i : Fin N) :
    ∀ T : Nat, potencial p (C.d 0 i) (C.F 0 i) + ((T : Int) - atenciones C i T) * p.δmin -
      (atenciones C i T : Int) * p.smax ≤ potencial p (C.d T i) (C.F T i) := by
  intro T
  induction T with
  | zero => simp [atenciones]
  | succ T ih =>
    by_cases ha : C.a T = some i
    · have h1 := potencial_tick_actuada hs hsm (C.paso T) i ha
      have e : atenciones C i (T + 1) = atenciones C i T + 1 := by simp [atenciones, ha]
      rw [e]
      have : (((T + 1 : Nat) : Int) - ((atenciones C i T + 1 : Nat) : Int)) * p.δmin =
          ((T : Int) - atenciones C i T) * p.δmin := by grind
      have : ((atenciones C i T + 1 : Nat) : Int) * p.smax =
          (atenciones C i T : Int) * p.smax + p.smax := by grind
      omega
    · have h1 := potencial_tick (C.paso T) i (by
        intro h
        rcases h with h | h
        · rw [hP T i] at h
          cases h
        · exact ha h)
      have e : atenciones C i (T + 1) = atenciones C i T := by simp [atenciones, ha]
      rw [e]
      have : (((T + 1 : Nat) : Int) - (atenciones C i T : Int)) * p.δmin =
          ((T : Int) - atenciones C i T) * p.δmin + p.δmin := by grind
      omega

/-- **Cuota de atención.** Sin perturbaciones, si el agente vive en `0` y en `T`, actuó sobre cada
necesidad `i` al menos tantas veces que `n · (δmin + smax) > T · δmin - (L i + U i + K²)`. A la larga,
cada necesidad reclama una fracción `δmin / (δmin + smax)` de los ticks: mientras el agente atiende
a otra, se degrada. -/
theorem cuota_de_atencion {p : Params N} (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    (C : Corrida p) (hP : ∀ t i, C.P t i = false) (T : Nat)
    (h0 : viva p (C.d 0)) (hT : viva p (C.d T)) (i : Fin N) :
    (T : Int) * p.δmin - (p.L i + p.U i + (p.K : Int) * p.K) <
      (atenciones C i T : Int) * (p.δmin + p.smax) := by
  have h := potencial_atenciones hs hsm C hP i T
  have c0 := (potencial_cotas (p := p) (C.d 0 i) (C.F 0 i)).1
  have cT := (potencial_cotas (p := p) (C.d T i) (C.F T i)).2
  have := (h0 i).1
  have := (hT i).2
  have e : ((T : Int) - atenciones C i T) * p.δmin =
      (T : Int) * p.δmin - (atenciones C i T : Int) * p.δmin := by grind
  have e2 : (atenciones C i T : Int) * (p.δmin + p.smax) =
      (atenciones C i T : Int) * p.δmin + (atenciones C i T : Int) * p.smax := by grind
  omega

/-! ## El borde exige actuar -/

/-- **El impulso es necesario.** En cualquier estado, si una necesidad está a un tick de su límite
(`d i + ρ ≥ L i`) y el agente no actúa sobre ella, hay un entorno que lo mata en ese tick. -/
theorem el_borde_exige_actuar {p : Params N} (hρ : 0 ≤ p.ρ) (hδ : p.δmin ≤ p.ρ)
    (hsm : p.smin ≤ p.smax) (d : Fin N → Int) (c : Nat) (F : Fin N → Nat) (i : Fin N)
    (hb : p.L i ≤ d i + p.ρ) (a : Option (Fin N)) (ha : a ≠ some i) :
    ∃ δ r σ d' c' F', PasoMundo p d c F (fun _ => false) δ a r σ d' c' F' ∧ ¬ viva p d' := by
  cases a with
  | none =>
    refine ⟨fun _ => p.ρ, .nada, fun _ => 0, fun m => d m + p.ρ, c, F,
      ⟨fun m => d m + p.ρ, ⟨fun _ => ⟨hρ, Int.le_refl _⟩, fun _ _ => hδ, rfl, fun _ => rfl⟩,
        fun _ => ⟨Int.le_refl _, Or.inl rfl⟩, fun _ => by simp, fun _ => by simp⟩, ?_⟩
    intro hv
    have : d i + p.ρ < p.L i := (hv i).2
    omega
  | some j =>
    have hij : i ≠ j := fun e => ha (by rw [e])
    refine ⟨fun _ => p.ρ, .exito p.smin, fun _ => 0,
      fun m => (if m = j then hacia (d m) p.smin else d m) + p.ρ, 0, F,
      ⟨fun m => (if m = j then hacia (d m) p.smin else d m) + p.ρ,
        ⟨fun _ => ⟨hρ, Int.le_refl _⟩, fun _ _ => hδ, Int.le_refl _, hsm, rfl, fun _ => rfl⟩,
        fun _ => ⟨Int.le_refl _, Or.inl rfl⟩, fun _ => by simp, fun _ => by simp⟩, ?_⟩
    intro hv
    have h2 : (if i = j then hacia (d i) p.smin else d i) + p.ρ < p.L i := (hv i).2
    rw [if_neg hij] at h2
    omega

/-! ## El teorema -/

/-- **Teorema general de la autonomía homeostática.** Un agente vive si y sólo si sus propias
necesidades lo mueven a actuar. Ningún agente sobrevive a su indiferencia.

* **Suficiente:** un agente calibrado al que su desvío activa (A2) vive para siempre, en todo
  entorno.
* **Necesario:** un agente que no actúa sobre una necesidad a un tick de su límite muere en algún
  entorno, sea cual sea su regla. -/
theorem autonomia_homeostatica (p : Params N) (hc : Calibrada p) :
    (∀ C : Corrida p, Inv p (C.d 0) (C.c 0) → ∀ t, viva p (C.d t)) ∧
    (∀ (d : Fin N → Int) (c : Nat) (F : Fin N → Nat) (i : Fin N) (a : Option (Fin N)),
      p.L i ≤ d i + p.ρ → a ≠ some i →
      ∃ δ r σ d' c' F', PasoMundo p d c F (fun _ => false) δ a r σ d' c' F' ∧ ¬ viva p d') :=
  ⟨fun C h0 => sobrevive hc C h0,
    fun d c F i a hb ha => el_borde_exige_actuar hc.ρ_nn hc.δmin_le hc.smin_le d c F i hb a ha⟩

/-- **Atención finita.** Sin perturbaciones, con `0 ≤ smin ≤ smax` y `0 ≤ δmin`:

1. **Cuota de atención:** si el agente está vivo en `0` y en `T`, actuó sobre cada necesidad `i` una
   cantidad `n` de veces con `n · (δmin + smax) > T · δmin - (L i + U i + K²)`: a la larga, cada
   necesidad reclama `δmin / (δmin + smax)` de los ticks.
2. **Insuficiencia:** si las cuotas suman más que uno, `smax < (N - 1) · δmin`, toda corrida
   muere. -/
theorem atencion_finita (p : Params N) (hs : 0 ≤ p.smin) (hsm : p.smin ≤ p.smax)
    (hδ : 0 ≤ p.δmin) :
    (∀ (C : Corrida p) (T : Nat), (∀ t i, C.P t i = false) → viva p (C.d 0) → viva p (C.d T) →
      ∀ i, (T : Int) * p.δmin - (p.L i + p.U i + (p.K : Int) * p.K) <
        (atenciones C i T : Int) * (p.δmin + p.smax)) ∧
    (p.smax < ((N : Int) - 1) * p.δmin →
      ∀ C : Corrida p, (∀ t i, C.P t i = false) → ∃ t, ¬ viva p (C.d t)) :=
  ⟨fun C T hP h0 hT i => cuota_de_atencion hs hsm C hP T h0 hT i,
    fun hno C hP => muere_si_no_alcanza hs hsm hδ hno C hP⟩

/-- **Consecuencias.** Bajo la calibración, con `N ≥ 1`, `k ≥ 1` y `δmin > 0`:

1. **Margen de error (A5):** la calibración tolera `k` fallas seguidas con
   `k + 1 ≤ smin / (N · ρ)`, así que cada necesidad que se agrega le quita margen de error al
   agente; y ese margen se usa: existe una corrida que falla en cada ventana de cuatro ticks y vive
   para siempre.
2. **El resorte compra tiempo, no vida (A4):** si durante `H` ticks el agente no actúa sobre una
   necesidad ni hay perturbaciones en ella, y `H · δmin ≥ L i + U i + K²`, el agente muere.
3. **Atender a todas (A4 y A8):** por lo mismo, llegar vivo a ese horizonte exige haber actuado
   sobre cada necesidad o que una perturbación la haya pausado.
4. **Centro inhabitable (A2, A4 y A6):** sin perturbaciones, el equilibrio perfecto dura a lo sumo
   `K` ticks seguidos, lo que aguanta el resorte.
5. **Imposibilidad de la activación cronometrada (A1 y A2):** un agente que sólo puede actuar en
   los latidos de un reloj no cumple A2, salvo que el reloj lata en todos los ticks. -/
theorem consecuencias (p : Params N) (hc : Calibrada p) (hN : 0 < N) (hk : 1 ≤ p.k)
    (hδ : 0 < p.δmin) :
    (∃ C : Corrida p, (∀ t, viva p (C.d t)) ∧
      ∀ t, ∃ t', t ≤ t' ∧ t' ≤ t + 3 ∧ C.r t' = Res.falla) ∧
    (∀ (C : Corrida p) (i : Fin N) (H : Nat),
      p.L i + p.U i + (p.K : Int) * p.K ≤ (H : Int) * p.δmin →
      (∀ t, t < H → ¬ pausada (C.P t) (C.a t) i) → viva p (C.d 0) → ¬ viva p (C.d H)) ∧
    (∀ (C : Corrida p) (H : Nat), (∀ i, p.L i + p.U i + (p.K : Int) * p.K ≤ (H : Int) * p.δmin) →
      viva p (C.d 0) → viva p (C.d H) →
      ∀ i, ∃ t, t < H ∧ (C.a t = some i ∨ C.P t i = true)) ∧
    (∀ (C : Corrida p) (t m : Nat), (∀ s, s < m → ∀ i, C.P (t + s) i = false) →
      (∀ s, s ≤ m → ∀ i, C.d (t + s) i = 0) → m ≤ p.K) ∧
    (∀ B : Nat → Prop, (∃ u, ¬ B u) →
      ¬ ∃ π : Nat → (Fin N → Int) → Option (Fin N),
        (∀ t d, ¬ B t → π t d = none) ∧
        (∀ t (d : Fin N → Int), (∃ i, forzada p d i) → ∃ j, π t d = some j ∧ forzada p d j)) := by
  have hρ : 0 < p.ρ := by have := hc.δmin_le; omega
  exact ⟨⟨corrida_prueba p hc, sobrevive hc _ (inv_inicial p hc), fallas_frecuentes p hc hN hk hρ⟩,
    fun C i H hH h h0 => negligencia C i H hH h h0,
    fun C H hH h0 hv => atiende_a_todas C H hH h0 hv,
    fun C t m hP h => centro_inhabitable C hN hδ t m hP h,
    fun B hB => imposibilidad_activacion_cronometrada p hN B hB⟩

/-! ## La calibración no es vacía -/

/-- Parámetros de ejemplo: dos necesidades (empuje y arrastre), deriva de 1 por tick, hasta una
falla seguida, saciedad entre 4 y 5, umbral 6, límites a 17 y 6, y resortes de fuerza 3 y
alcance 4. -/
def ejemplo : Params 2 where
  ρ := 1
  δmin := 1
  smin := 4
  smax := 5
  θ := 6
  k := 1
  L := fun _ => 17
  U := fun _ => 6
  K := 3
  R := 4

theorem ejemplo_calibrado : Calibrada ejemplo where
  ρ_nn := by decide
  δmin_nn := by decide
  δmin_le := by decide
  smin_le := by decide
  smax_lt := by decide
  sacia := by decide
  techo := fun _ => by simp [ejemplo]
  piso := fun _ => by simp [ejemplo]

/-- Las consecuencias valen para los parámetros de ejemplo: sus hipótesis se pueden cumplir. -/
example := consecuencias ejemplo ejemplo_calibrado (by decide) (by decide) (by decide)

/-- Y la necesidad también se puede cumplir: con dos necesidades que derivan 1 por tick y
acciones que no devuelven nada, todo agente sin perturbaciones muere, con resortes de fuerza 3. -/
def escaso : Params 2 := { ejemplo with smin := 0, smax := 0 }

example : ∀ C : Corrida escaso, (∀ t i, C.P t i = false) → ∃ t, ¬ viva escaso (C.d t) :=
  (atencion_finita escaso (by decide) (by decide) (by decide)).2 (by decide)

end EPA
```
