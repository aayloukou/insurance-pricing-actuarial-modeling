options(timeout=180)
src <- 'https://raw.githubusercontent.com/dutangc/CASdatasets/master/data/'
files <- c('freMTPL2freq.rda','freMTPL2sev.rda')
for (file in files) {
  download.file(paste0(src,file),file,mode='wb',quiet=TRUE)
  load(file)
}
d <- as.data.frame(freMTPL2freq)
s <- as.data.frame(freMTPL2sev)
print(names(d));print(names(s))
stopifnot(!anyDuplicated(d$IDpol),all(d$Exposure>0),all(d$ClaimNb>=0))
raw <- c(nrow(d),nrow(s),sum(d$ClaimNb),sum(d$Exposure),sum(d$Exposure>1),sum(s$ClaimAmount<=0))
s <- s[s$ClaimAmount>0,]
idx <- match(s$IDpol,d$IDpol)
orphan <- sum(is.na(idx))
s <- s[!is.na(idx),]
idx <- idx[!is.na(idx)]
d$n <- tabulate(idx,nbins=nrow(d))
amt <- rowsum(s$ClaimAmount,idx)
d$cost <- 0
d$cost[as.integer(rownames(amt))] <- amt[,1]
stopifnot(sum(d$n)==nrow(s),abs(sum(d$cost)-sum(s$ClaimAmount))<.1)
d$age <- cut(d$DrivAge,c(-Inf,24,34,49,64,Inf),labels=c('18–24','25–34','35–49','50–64','65+'))
d$bm <- cut(d$BonusMalus,c(-Inf,50,75,100,Inf),labels=c('≤ 50','51–75','76–100','> 100'))
d$car <- cut(d$VehAge,c(-Inf,1,5,10,Inf),labels=c('0–1','2–5','6–10','11+'))
d$power <- cut(d$VehPower,c(-Inf,5,8,Inf),labels=c('≤ 5','6–8','9+'))
vars <- c('age','bm','car','power')
stopifnot(all(complete.cases(d[vars])))
set.seed(2026)
d$train <- FALSE
d$train[sample.int(nrow(d),floor(.8*nrow(d)))] <- TRUE
x <- d[d$train,]; t <- d[!d$train,]
stopifnot(!any(t$IDpol %in% x$IDpol))
f <- n ~ age+bm+car+power+offset(log(Exposure))
p <- glm(f,poisson(),data=x)
nb <- MASS::glm.nb(f,data=x,control=glm.control(maxit=60))
stopifnot(p$converged,nb$converged)
s <- cbind(s,d[idx,c(vars,'train')])
g <- glm(ClaimAmount~age+bm+car+power,Gamma(link='log'),data=s[s$train,])
stopifnot(g$converged)
dev <- function(y,u) 2*mean(ifelse(y==0,0,y*log(y/u))-y+u)
rate <- sum(x$n)/sum(x$Exposure)
freq <- function(m) {
  u <- if(is.null(m)) rate*t$Exposure else predict(m,t,type='response')
  c(dev(t$n,u),sum(u),sum(u)/sum(t$n),mean(abs(t$n-u)))
}
v <- s[!s$train,]
sev <- function(u) {
  a <- v$ClaimAmount
  c(2*mean(a/u-1-log(a/u)),mean(abs(a-u)),mean(u))
}
t$expected <- predict(p,t,type='response')*predict(g,t,type='response')
summ <- function(b) c(nrow(b),sum(b$Exposure),sum(b$n),sum(b$cost),sum(b$expected),sum(b$cost)/sum(b$Exposure),sum(b$expected)/sum(b$Exposure))
grid <- expand.grid(lapply(d[vars],levels),stringsAsFactors=FALSE)
grid$Exposure <- 1
grid$frequency <- predict(p,grid,type='response')
grid$severity <- predict(g,grid,type='response')
grid$premium <- grid$frequency*grid$severity
key <- function(a) do.call(paste,a[vars])
i <- match(key(x),key(grid))
grid$policies <- tabulate(i,nbins=nrow(grid))
grid$claims <- tabulate(i[x$n>0],nbins=nrow(grid))
stopifnot(sum(grid$policies)==nrow(x),all(grid$premium>0))
write.csv(grid,'grid.csv',row.names=FALSE,fileEncoding='UTF-8')
r <- list(raw=raw,md5=as.list(tools::md5sum(files)),orphan=orphan,mismatch=sum(d$n!=d$ClaimNb),paid=sum(d$n),cost=sum(d$cost),median=median(s$ClaimAmount),p99=unname(quantile(s$ClaimAmount,.99)),top=sum(head(sort(s$ClaimAmount,decreasing=TRUE),ceiling(nrow(s)*.01)))/sum(s$ClaimAmount),train=nrow(x),test=summ(t),by_age=lapply(split(t,t$age),summ),by_bm=lapply(split(t,t$bm),summ),base=freq(NULL),poisson=freq(p),nb=freq(nb),theta=nb$theta,disp=sum(residuals(p,type='pearson')^2)/df.residual(p),gamma=sev(predict(g,v,type='response')),constant=sev(rep(mean(s$ClaimAmount[s$train]),nrow(v))),actual=mean(v$ClaimAmount),version=R.version.string)
print(r$test)
jsonlite::write_json(r,'results.json',auto_unbox=TRUE,pretty=TRUE,digits=12)
# Diagnostic only: a common cap estimated exclusively on training claims.
cap <- unname(quantile(s$ClaimAmount[s$train],.99))
fitcap <- glm(pmin(ClaimAmount,cap)~age+bm+car+power,Gamma(link="log"),data=s[s$train,])
stopifnot(fitcap$converged)
r$tail <- c(max(v$ClaimAmount),max(v$ClaimAmount)/sum(v$ClaimAmount),cap,
    sum(pmin(v$ClaimAmount,cap))/sum(t$Exposure),
    sum(predict(p,t,type="response")*predict(fitcap,t,type="response"))/sum(t$Exposure),
    sum(v$age=="18–24" & v$ClaimAmount>cap))
jsonlite::write_json(r,'results.json',auto_unbox=TRUE,pretty=TRUE,digits=12)
