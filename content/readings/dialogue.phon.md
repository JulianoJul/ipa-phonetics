---
schemaVersion: 1
id: dialogue
order: 50
kind: dialogue
navTitle: Dialogue
title: At the Coffee Shop
subtitle: En la cafetería
level:
  min: A2
  max: B1
topic:
  id: conversation
  label: Conversación
focus:
- assimilation
- weak-form
- intonation
- flap
- glottalization
- combination
instructions: Did you y don't you muestran asimilación. Want me ejemplifica la sustitución de /t/ por [ʔ] en una variante conversacional. Las preguntas sí/no ascienden; las afirmaciones descienden.
---
::: block speaker="ALEX"
@phrase tone=rise
[stress:Hey]{[stress:heɪ]}, did{dɪdʒ}~[assimilation]you{[weak-form:ə]}~[stress:or]der{[stress:ˈɔːrd][rhotic+weak-form:ər]}~al[stress:read]y{[weak-form:ɔːl][stress:ˈrɛ][flap:ɾ][weak-form:i]}?
@note (did you → dɪdʒə asimilación)
:::

::: block speaker="SAM"
@phrase tone=fall
[stress:Yeah]{[stress:jɛ]}, I{[stress:aɪ]} [stress:got]{[stress:gɑ][flap:ɾ]}~a{[weak-form:ə]} cappu[stress:cci]no{[weak-form:ˌkæpə][stress:ˈtʃiː][weak-form:noʊ]}.
@phrase tone=rise pauseBefore=short
D'you{[assimilation:dʒə]} [stress:want]{[stress:wɑn][glottal-replacement:ʔ]} me{[weak-form:mi]} to{[weak-form:tə]} [stress:grab]{[stress:græb]} [stress:some]thing{[stress:ˈsʌm][weak-form:θɪŋ]} for{[weak-form:fər]} [stress:you]{[stress:juː]}?
@note Realización conversacional seleccionada: /t/ se sustituye por [ʔ] en want me.
:::

::: block speaker="ALEX"
@phrase tone=fall
[stress:Nah]{[stress:nɑː]}, I'm{[stress:aɪm]} [stress:gon]na{[stress:ˈgɑn][weak-form:ə]} [stress:get]{[stress:gɛ][flap:ɾ]}~an{[weak-form:ən]}~Ameri[stress:ca]no{[weak-form:əˌmɛrɪ][stress:ˈkɑː][weak-form:noʊ]}.
@phrase tone=fall pauseBefore=short
I've{[stress:aɪv]} [stress:kind]a{[stress:ˈkaɪnd][weak-form:ə]} been{[weak-form:bɪn]}~ad[stress:dict]ed{[weak-form:ə][stress:ˈdɪk][weak-form:tɪd]} to{[weak-form:tə]} [stress:them]{[stress:ðɛm]} [stress:late]ly{[stress:ˈleɪt][weak-form:li]}.
:::

::: block speaker="SAM"
@phrase tone=rise
Don't{doʊntʃ}~[assimilation]you{[weak-form:ə]} [stress:think]{[stress:θɪŋk]}~it's{[weak-form:ɪts]}~a{[weak-form:ə]} [stress:lit]tle{[stress:ˈlɪ][flap:ɾ][weak-form:əl]} [stress:strong]{[stress:strɔːŋ]} for{[weak-form:fər]} the{[weak-form:ðə]}~after[stress:noon]{[weak-form:ˌæftər][stress:ˈnuːn]}?
@note (don't you → doʊntʃə)
:::

::: block speaker="ALEX"
@phrase tone=fall
[stress:Fair]{[rhotic+stress:fɛr]}~e[stress:nough]{[weak-form:ɪ][stress:ˈnʌf]}!
@phrase tone=rise pauseBefore=short
Are{[weak-form:ər]} you{[weak-form:jə]} [stress:still]{[stress:stɪl]} [stress:com]ing{[stress:ˈkʌm][weak-form:ɪŋ]}~[combination]to{[weak-form:tə]} [stress:Mar]cos's{[stress:ˈmɑːr][weak-form:koʊsɪz]} [stress:place]{[stress:pleɪs]} to[stress:night]{[weak-form:tə][stress:ˈnaɪt]}?
:::

::: block speaker="SAM"
@phrase tone=fall
Abso[stress:lute]ly{[weak-form:ˌæbsə][stress:ˈluːt][weak-form:li]}!
@phrase tone=fall pauseBefore=short
I{[stress:aɪ]} [stress:would]n't{[stress:ˈwʊd][weak-form:ənt]} [stress:miss]{[stress:mɪs]}~it{[weak-form:ɪt]} for{[weak-form:fər]} the{[weak-form:ðə]} [stress:world]{[rhotic+stress:wɜːrld]}.
:::
