library(shiny)
source('app.R')
stopifnot(nrow(grid)==240,!anyDuplicated(grid[vars]),all(abs(grid$frequency*grid$severity-grid$premium)<1e-6))
testServer(server,{
  session$setInputs(age='35–49',bm='≤ 50',car='6–10',power='6–8',months=12)
  print(output$amount)
  stopifnot(output$amount==paste(format_fr(row()$premium),'€'))
  annual <- row()$premium
  session$setInputs(months=6)
  stopifnot(output$amount==paste(format_fr(annual/2),'€'))
  session$setInputs(bm='76–100')
  stopifnot(row()$premium!=annual,nchar(output$support)>0,!is.null(output$comparison))
})
