library(shiny)
grid <- read.csv('grid.csv',fileEncoding='UTF-8',stringsAsFactors=FALSE)
vars <- c('age','bm','car','power')
labels <- c('Âge du conducteur','Coefficient bonus-malus','Âge du véhicule','Classe de puissance')
defaults <- c('35–49','≤ 50','6–10','6–8')
format_fr <- function(x)formatC(x,format='f',digits=2,decimal.mark=',',big.mark=' ')
ui <- fluidPage(
  tags$head(tags$style(HTML('body{background:#f4f7fc;color:#0b1640;font-size:16px}.container-fluid{max-width:1120px}header{margin:24px 0;padding:24px;background:#0b1640;color:white;border-top:6px solid #3ddc97}.well{background:white}h2{font-weight:bold}h3{color:#2541b2}.metric{font-size:30px;font-weight:bold}'))),
  tags$header('AXEL LOUKOU   /   ACTUARIAT',h2('Responsabilité civile automobile'),p('Comparaison de profils • freMTPL2')),
  sidebarLayout(sidebarPanel(
    lapply(seq_along(vars),function(j)selectInput(vars[j],labels[j],unique(grid[[vars[j]]]),selected=defaults[j])),
    sliderInput('months','Durée en mois',1,12,12),
    p('Prime pure indicative, hors taxes, frais et marge. Aucune donnée personnelle à saisir.')),
    mainPanel(h3('Charge attendue pour la durée choisie'),div(class='metric',textOutput('amount')),
      textOutput('explain'),textOutput('support'),plotOutput('comparison',height='300px'),
      p('Les barres font varier le bonus-malus uniquement. Les modèles estiment la fréquence par Poisson et le coût par Gamma. Les montants ne sont pas actualisés.'))))
server <- function(input,output,session){
  row <- reactive({
    mask <- rep(TRUE,nrow(grid))
    for(k in vars){req(input[[k]]);mask <- mask & grid[[k]]==input[[k]]}
    stopifnot(sum(mask)==1)
    grid[mask,]
  })
  output$amount <- renderText(paste(format_fr(row()$premium*input$months/12),'€'))
  output$explain <- renderText(paste0('Fréquence annuelle pour 100 contrats : ',format_fr(100*row()$frequency),
    ' • Coût moyen : ',format_fr(row()$severity),' € • Prime annuelle : ',format_fr(row()$premium),' €'))
  output$support <- renderText(paste('Base d’apprentissage :',row()$policies,'contrats similaires, dont',row()$claims,
    'avec sinistre chiffré.',if(row()$claims<30)'Faible effectif, interpréter avec prudence.' else ''))
  output$comparison <- renderPlot({
    a <- row()
    b <- subset(grid,age==a$age & car==a$car & power==a$power)
    par(mar=c(4,5,3,1))
    barplot(b$premium*input$months/12,names.arg=b$bm,col=ifelse(b$bm==a$bm,'#3ddc97','#2541b2'),border=NA,
      main='Prime pure selon le bonus-malus',ylab='Euros',xlab='Coefficient')
  })
}
shinyApp(ui,server)
