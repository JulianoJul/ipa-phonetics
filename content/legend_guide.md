# Guía descriptiva de las leyendas

Esta guía explica cada elemento que aparece en la simbología de Práctica y en la pestaña **Leyenda** de la Guía. Los nombres entre comillas invertidas son las claves usadas en las fuentes `.phon.md`; las muestras y etiquetas canónicas se mantienen en `schema/phenomena.yml`.

## Cómo interpretar las marcas

- **Ortografía**: la marca identifica letras o partes de la palabra escrita.
- **IPA**: la marca identifica sonidos o segmentos de la transcripción.
- **Límite**: la marca describe la relación entre dos palabras contiguas.
- **Frase**: el contorno tonal se aplica a una frase y a una palabra objetivo.

El color ayuda a localizar patrones, pero el significado debe poder entenderse por el símbolo y su descripción. Una marca no debe añadirse solo porque el contexto permita una pronunciación posible: debe corresponder a lo que efectivamente representa la transcripción.

**Cobertura didáctica:** las marcas, incluida `combination`, destacan ejemplos seleccionados.
La ausencia de marca no afirma que un límite carezca de continuidad o de consonantes
conservadas. La auditoría mecánica revisa todos los límites sin añadir marcas ni imponer
variantes. `focus` enumera objetivos pedagógicos, no un inventario exhaustivo de procesos.

## Vocales y acento

| Clave | Muestra | Alcance | Qué significa |
|---|---|---|---|
| `stress` | `ˈsɪ` | Ortografía e IPA | Señala la sílaba con acento principal. En la transcripción IPA, `ˈ` precede a la sílaba tónica. |
| `unstressed` | `kən` | IPA | Identifica una vocal o sílaba sin acento principal. Describe el acento, no por sí sola una reducción específica. |
| `weak-form` | `kən` | IPA | Indica la pronunciación reducida de una palabra funcional, como un artículo, preposición o auxiliar. No equivale necesariamente a una sola vocal concreta. |
| `schwa` | `ə` | IPA | Destaca la vocal central átona /ə/. Es un sonido específico; `unstressed` y `weak-form` describen propiedades más amplias. |
| `tense` | `iː` | IPA | Destaca una vocal tensa o larga, como /iː/. La muestra es un ejemplo, no el único sonido que puede marcarse. |
| `lax` | `ɪ` | IPA | Destaca una vocal relajada o breve, como /ɪ/. La muestra es un ejemplo. |
| `rhotic` | `ɜ˞` | Ortografía e IPA | Señala una vocal con coloración de R característica de la variedad General American (GA). |

`unstressed`, `weak-form` y `schwa` pueden aparecer en contextos relacionados, pero no son sinónimos: una sílaba puede ser átona sin ser una forma débil, y una forma débil no tiene que contener /ə/.

## Consonantes y procesos

| Clave | Muestra | Alcance | Qué significa |
|---|---|---|---|
| `yod-drop` | <del>j</del> | IPA | Indica que el sonido /j/ no se realiza. La muestra tachada representa ausencia; no se añade /j/ a la transcripción. |
| `flap` | `ɾ` | Ortografía e IPA | Señala /t/ o /d/ realizado como el flap alveolar [ɾ], parecido a la r suave de *pero* en español. |
| `glottal-replacement` | `ʔ` | IPA | La oclusión glotal [ʔ] sustituye a /t/: la realización marcada contiene [ʔ], no una /t/ conservada. |
| `glottal-reinforcement` | `ʔt` | IPA | La oclusión glotal [ʔ] refuerza a /t/ y la /t/ se conserva. No es intercambiable con la sustitución. |
| `elision` | `t → ∅` | Ortografía e IPA | Un segmento de referencia no se realiza. El segmento ausente se señala en la grafía o en el IPA, mientras que la transcripción muestra la realización resultante, sin reinsertarlo. La `t` de la muestra es genérica. |
| `assimilation` | `n→m · tʃ · dʒ` | IPA o límite | Un sonido adopta rasgos del sonido vecino: asimilación de lugar (/n/ → [m] ante bilabial, /n/ → [ŋ] ante velar) o coalescencia (/t, d, s, z/ + /j/ → [tʃ, dʒ, ʃ, ʒ]). El IPA debe escribir el resultado seleccionado. |
| `intrusion` | `j/w` | Límite | Entre dos vocales se realiza un glide [j] o [w]. El IPA debe incluir el glide; el contexto vocálico por sí solo no basta. |
| `gemination` | `tː` | Límite | Dos consonantes iguales contiguas se realizan como una sola articulación sostenida. El IPA muestra la duración [ː], no la elisión de una consonante. |
| `unreleased-stop` | `t̚` | IPA | Una oclusiva [p̚], [t̚] o [k̚] se articula sin liberación audible ante otra consonante; no es elisión. |
| `combination` | `C⌣C` | Límite | Dos consonantes distintas se conservan a ambos lados de un límite conectado. Es una relación entre palabras, no un grupo interno de una palabra. |
| `cluster` | `kt` | IPA | Señala un grupo de consonantes distintas dentro de una misma palabra, como /kt/ en *walked*. No es la combinación entre palabras. |
| `linking` | `⌣` | Límite | Señala continuidad de una palabra a la siguiente, sin una pausa en ese límite. No afirma por sí sola que haya asimilación ni combinación consonántica. |

En las fuentes, `~` representa el límite conectado que se muestra como linking. `~[intrusion]` y `~[gemination]` añaden procesos realizados en ese límite; `~[combination]` indica que dos consonantes distintas se conservan. Pueden aparecer juntas linking y otra marca porque describen aspectos distintos del mismo límite. `cluster` sigue siendo exclusivamente interno a una palabra. Un límite V→C también puede ser continuo, pero no necesita otra categoría.

## Phonics — ortografía

Estas marcas resaltan patrones escritos para explicar correspondencias entre letras y sonidos. Se aplican a la ortografía; no sustituyen la transcripción IPA.

| Clave | Muestra | Qué significa |
|---|---|---|
| `ph-short` | `a` | Vocal corta o relajada en una sílaba cerrada. |
| `ph-long` | `a_e` | Vocal larga o tensa asociada a un patrón ortográfico como *Magic E*. |
| `ph-me` | `e` | Letra final muda de *Magic E*, que modifica la vocal anterior. |
| `ph-team` | `ai` | *Vowel team*: dos letras que representan juntas un sonido vocálico. |
| `ph-dip` | `ow` | Patrón ortográfico asociado a un diptongo especial; la pronunciación depende de la palabra. |
| `ph-bossy` | `ar` | Vocal seguida de R dentro de una misma sílaba (*Bossy R*). |
| `ph-hard` | `c` | C o G con sonido duro, según la palabra. |
| `ph-soft` | `c` | C o G con sonido suave, según la palabra. |
| `ph-silent` | `k` | Letra escrita que no se pronuncia. La muestra es ilustrativa, no prescribe qué letra debe ser muda en cada palabra. |
| `ph-suffix` | `-ed` | Resalta el sufijo escrito *-ed* y su función gramatical; la marca no determina por sí sola cuál es su realización sonora. |

## Entonación

Los contornos describen el movimiento tonal de la frase. Son patrones frecuentes, no reglas absolutas: la intención, el contexto y la variedad pueden modificar la interpretación. La aplicación dibuja el contorno sobre la palabra objetivo.

| Clave | Etiqueta | Contorno orientativo | Uso frecuente |
|---|---|---|---|
| `fall` | Descendente | `↘` | Afirmaciones, órdenes y muchas preguntas con palabra interrogativa. |
| `rise` | Ascendente | `↗` | Preguntas de sí/no, cortesía o listas que continúan. |
| `fall-rise` | Caída-subida | `↘↗` | Implicatura, reserva o acuerdo parcial. |
| `level` | Nivelado | `→` | Enumeración, suspensión o lectura neutral. |
| `high-rise` | Subida alta | `↑↗` | Eco, sorpresa o incredulidad. |
| `nucleus` | Núcleo tonal | `núcleo` | Marca la sílaba que concentra la mayor prominencia o el movimiento tonal. No es un contorno adicional. |

`none` significa que la frase no lleva contorno tonal marcado; por eso no aparece como una fila de la leyenda.

## Convenciones de lectura

| Elemento | Descripción |
|---|---|
| `IPA` | Cada palabra tiene asociado su fragmento de la realización conectada seleccionada, no necesariamente su forma aislada. El control de Práctica permite mostrarlo u ocultarlo. |
| Puntuación | Se conserva en ambas líneas, ortográfica y fonética, para que la pausa y la estructura sean fáciles de comparar. |

En geminación se escribe [Cː] una sola vez, al final del token izquierdo, y no se repite
esa consonante al principio del derecho: *sleep* [sliːpː] + *plays* [leɪz]. La consonante
es compartida, no elidida. En *about ten minutes*, los fragmentos [əˈbaʊtː], [ɛmː] y
[ˈɪnɪts] representan dos articulaciones compartidas consecutivas. La asimilación de /n/
a [m] se mantiene anotada junto con la geminación. Los glides de intrusión también se
asignan al token izquierdo. Esta segmentación es una convención de presentación.

## Puntos de control para una auditoría

1. Comprobar que la muestra, la explicación y el uso de cada marca concuerden; no inferir el significado solo por el color.
2. Distinguir una marca fonética de una posibilidad contextual: la transcripción debe respaldar el proceso representado.
3. No confundir elisión con forma débil, `cluster` interno con `combination` de límite, ni linking con asimilación.
4. Distinguir glotalización por sustitución (`ʔ`) de refuerzo (`ʔt`) y verificar que la realización esté escrita explícitamente.
5. Distinguir el contorno tonal de la marca del núcleo tonal.
6. Si una transcripción o explicación parece discutible, señalar la palabra, la lectura y la evidencia necesaria. No cambiar silenciosamente IPA ni convertir una variante en regla obligatoria.
