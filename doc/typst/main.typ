
#import "../typst/uc3mreport.typ": conf
#import "../typst/config.typ": project_data
#import "../typst/lib.typ": *


#set math.equation(numbering: "(1)")
#show list.item: it => block(it, above: 0.6em, below: 0.6em)


#show: conf.with(..project_data)

#include "content/intro.typ"
#include "content/modelos.typ"
#include "content/resultados.typ"
