---
title: "Prime pure automobile et risque de sinistres extrêmes"
author: "Axel Loukou"
output: html_document
---

## Reconstituer les indicateurs

Les calculs ci-dessous utilisent les agrégats issus de model.R. Pour les reconstruire depuis les données publiques, exécuter le bloc suivant après avoir activé son évaluation.


``` r
source("model.R")
```


``` r
r <- jsonlite::fromJSON("results.json")
g <- read.csv("grid.csv",fileEncoding="UTF-8")
stopifnot(nrow(g)==240,sum(g$policies)==r$train,r$mismatch==0,r$orphan==0)
c(frequence=r$paid/r$raw[4], cout=r$cost/r$paid, prime=r$cost/r$raw[4])
```

```
##    frequence         cout        prime 
## 7.376643e-02 2.265513e+03 1.671188e+02
```

## Comparer les modèles de fréquence

La déviance est calculée sur les mêmes contrats réservés au test. Le modèle de Poisson présente le meilleur équilibre global entre volume prévu et observé.


``` r
freq <- rbind(Unique=r$base,Poisson=r$poisson,NB=r$nb)
colnames(freq) <- c("Deviance","Nombre","Ratio","MAE")
round(freq,6)
```

```
##         Deviance   Nombre    Ratio      MAE
## Unique  0.253358 5287.417 0.997249 0.074315
## Poisson 0.243944 5300.072 0.999636 0.073262
## NB      0.243942 5322.274 1.003824 0.073414
```

## Coût et prime


``` r
rbind(Gamma=r$gamma,Constant=r$constant)
```

```
##              [,1]     [,2]     [,3]
## Gamma    1.792276 2630.222 2164.506
## Constant 2.142281 2606.376 2160.349
```

``` r
a <- rbind(Integrale=r$test[6:7],Plafonnee=r$tail[4:5])
colnames(a) <- c("Observe","Prevu")
barplot(t(a),beside=TRUE,col=c("#2541B2","#3DDC97"),legend.text=colnames(a),ylab="Euros par an",ylim=c(0,280))
```

``` r
a[,2]/a[,1]-1
```

```
##   Integrale   Plafonnee 
## -0.19726636 -0.01747477
```

Le plafond est estimé sur l’apprentissage. Le scénario plafonné ne doit pas servir de tarif pour une garantie intégrale.

## Simulation


``` r
subset(g,age=="35–49" & car=="6–10" & power=="6–8")
```

```
##       age     bm  car power Exposure  frequency severity  premium policies
## 123 35–49   ≤ 50 6–10   6–8        1 0.05479116 1966.426 107.7428    17683
## 128 35–49  51–75 6–10   6–8        1 0.11392334 1906.297 217.1717     8044
## 133 35–49 76–100 6–10   6–8        1 0.16312805 2154.989 351.5392     2853
## 138 35–49  > 100 6–10   6–8        1 0.42824982 1577.516 675.5711      178
##     claims
## 123    613
## 128    397
## 133    144
## 138     23
```

