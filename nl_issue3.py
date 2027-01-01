"""Newsletter, January 2027 (Front Porch Notes Issue 3 and Entre Vecinos): all the words and numbers for the two web pages.
Approved by J.R. Fri 1/1/2027. The emails are built from the full file in the Project, claude_newsletter_issue3_builder.py."""
NAME_ES = "Entre Vecinos"               # J.R. picked "Entre Vecinos con José", Tue 12/29/2026 10:43 AM. The word "porche" is not used anywhere in Spanish.
SUBJECT_EN = "Front Porch Notes, Issue 3: how is your asking price decided?"
SUBJECT_ES = NAME_ES + " con José: ¿cómo se decide el precio de su casa?"
# town: (sold 2025, sold 2026, typical price 2026). ALL adds the typical price 2025 at the end.
TOWNS = ["Landrum & Campobello", "Inman", "Boiling Springs", "Greer", "Lyman", "Duncan", "Wellford", "Travelers Rest", "Taylors"]
# From claude_Newsletter_Issue3_Towns.md, pulled Fri 1/1/2027, 11:02 to 11:18 AM
NUM = {'Landrum & Campobello': (55, 57, 360900),
       'Inman': (152, 160, 301790),
       'Boiling Springs': (112, 99, 299900),
       'Greer': (210, 179, 389000),
       'Lyman': (84, 58, 343750),
       'Duncan': (40, 40, 321000),
       'Wellford': (67, 54, 278389),
       'Travelers Rest': (79, 59, 478900),
       'Taylors': (136, 102, 350000)}
ALL = (935, 808, 335000, 329900)                              # (sold 2025, sold 2026, typical 2026, typical 2025)
HEAD_EN = "Fewer homes sold. Prices are up a little."
HEAD_ES = "Se vendieron menos casas. Los precios subieron un poco."
SUM_EN = "So fewer homes sold than a year ago, but the typical price went up a little. In some towns it went up, and in others it went down."
SUM_ES = "Es decir, se vendieron menos casas que hace un año, pero el precio típico subió un poco. En unos pueblos subió y en otros bajó."
RATE = ("7.25", "7.21", "December 31, 2026", "31 de diciembre de 2026", "up")   # freddiemac.com/pmms, read 1/1/2027. Look once more Tue 1/5.
#                           # (this week, last week, "January 7, 2027", "7 de enero de 2027", "up"/"down")
def B(t="____"): return f'<span style="background-color:#FFE680;">{t}</span>'
def n(x): return B() if x is None else f"{x:,}"
def d(x): return "$" + (B() if x is None else f"{x:,}")
a25, a26, p26, p25 = ALL or (None,) * 4
r1, r0, wk_en, wk_es, way = RATE or (None,) * 5
R = lambda x: B() if x is None else x
G = "https://jrresales.com/"
T = "?src=newsletter"
C = {
 "en": dict(name="Front Porch Notes", by="with J.R.", bar="Issue 3 &middot; January 2027", sign="J.R.",
  open=["Hi neighbor,", "Happy New Year! Here&rsquo;s January&rsquo;s Front Porch Notes: how much homes in our towns sold for at the end of the year, all my free guides in one place, and how your asking price gets decided.",
        "It&rsquo;s short on purpose. If you ever have a question about your home, just hit reply. I&rsquo;m the one who reads it."],
  k_towns="THIS MONTH IN OUR TOWNS", h_towns=HEAD_EN or B("Headline goes here: sales and prices, up or down"),
  towns=[f"From October through December, {n(a26)} homes sold in our ten towns. At the same time last year, {n(a25)} sold.",
         f"The typical home sold for {d(p26)}. Last year it was {d(p25)}. {SUM_EN or B('One plain sentence: did sales and prices go up or down?')}",
         "Want to know what this means for your street? Text me at 864-381-2326 and I&rsquo;ll pull the recent sales near you. It&rsquo;s free."],
  th=("Town", "Homes sold", "(last year)", "Typical price"), all="All 10 towns",
  src="Source: Greenville and Spartanburg MLS. Single-family homes, $150,000 to $800,000, sold October 1 to December 31, 2026. Last year&rsquo;s number is in parentheses. &ldquo;Typical price&rdquo; is the middle sale: half sold for more, half for less. Landrum &amp; Campobello includes Gowensville. Numbers pulled January 1, 2027. A few late December sales may not be counted yet.",
  k_guides="FREE GUIDES, ALL IN ONE PLACE", h_guides="Selling your home, your land, or on your own?",
  guides=["I wrote a free guide for each one, to help educate home sellers. When you know what&rsquo;s coming, you make better decisions.",
          "Pick the one that fits you. Each opens right away. No email needed."],
  g_links=[("guides" + T, "See my free guides")],
  k_tip="SELLER TIP", h_tip="How is my asking price decided?",
  tip=["I prepare a market analysis for your home. It compares your home to similar homes nearby: what sold, what&rsquo;s for sale now, and what didn&rsquo;t sell. You get a price range and the price I recommend. The final decision is yours.",
       "Starting too high usually costs you. Buyers pay the most attention in the first few weeks, and a high price puts your home next to nicer homes at that price."],
  tip_more=["The buyer&rsquo;s bank matters too. It won&rsquo;t lend more than its appraiser says the home is worth.",
            "Homes that sit get price cuts, and buyers wonder why.",
            "I&rsquo;ll always tell you honestly what I think your home will sell for, even when it&rsquo;s not what you hoped to hear."],
  more="Read more", page="newsletter/issue-3.html",
  k_rates="RATES THIS WEEK",
  rate=f"The national average 30-year fixed mortgage rate was <strong>{R(r1)}%</strong> for the week of {wk_en or B()}. That&rsquo;s {way or B('up or down')} from {R(r0)}% the week before. (Source: Freddie Mac.)",
  rate2="Your rate depends on you. A lender can tell you yours.",
  k_q="ONE QUICK QUESTION", q="What&rsquo;s one thing about selling a home you&rsquo;ve always wondered about? Hit reply. I&rsquo;ll answer you directly, and in a future issue."),
 "es": dict(name=NAME_ES, by="con José", bar="Enero de 2027 &middot; Primer número en español", sign="José",
  open=["Hola, y ¡feliz Año Nuevo!", "Este es mi primer boletín en español. Una vez al mes le cuento en cuánto se venden las casas en nuestros pueblos, y le doy un consejo por si piensa vender.",
        "Es corto a propósito. Si alguna vez tiene una pregunta sobre su casa, responda a este correo. Yo mismo lo leo."],
  k_towns="ESTE MES EN NUESTROS PUEBLOS", h_towns=HEAD_ES or B("Aquí va el título: ventas y precios, si subieron o bajaron"),
  towns=[f"De octubre a diciembre se vendieron {n(a26)} casas en nuestros diez pueblos. En las mismas fechas del año pasado se vendieron {n(a25)}.",
         f"El precio típico fue de {d(p26)}. El año pasado fue de {d(p25)}. {SUM_ES or B('Una frase sencilla: ¿subieron o bajaron las ventas y los precios?')}",
         "¿Quiere saber qué significa esto para su calle? Mándeme un texto al 864-381-2326 y le busco las ventas recientes cerca de usted. Es gratis."],
  th=("Pueblo", "Casas vendidas", "(año pasado)", "Precio típico"), all="Los 10 pueblos",
  src="Fuente: MLS de Greenville y de Spartanburg, los sistemas de propiedades que usan los agentes de la zona. Casas unifamiliares de $150,000 a $800,000, vendidas del 1 de octubre al 31 de diciembre de 2026. Entre paréntesis, las del año pasado. El &ldquo;precio típico&rdquo; es la venta del medio: la mitad se vendió por más y la mitad por menos. Landrum y Campobello incluye Gowensville. Datos tomados el 1 de enero de 2027. Puede que falten algunas ventas de finales de diciembre.",
  k_guides="GUÍAS GRATIS, TODAS EN UN SOLO LUGAR", h_guides="¿Piensa vender su casa o su terreno, con un agente o por su cuenta?",
  guides=["Escribí una guía gratis para cada caso, para ayudar a educar a los vendedores. Cuando usted sabe lo que viene, toma mejores decisiones.",
          "Escoja la que le sirva. Se abre enseguida. No hace falta dar su correo."],
  g_links=[("es/sellers-guide.html" + T, "Cómo vender su casa"), ("es/land-guide.html" + T, "Cómo vender su terreno"), ("es/fsbo-guide.html" + T, "Cómo vender su casa por su cuenta")],
  k_tip="CONSEJO PARA VENDEDORES", h_tip="¿Cómo se decide el precio de mi casa?",
  tip=["Preparo un análisis del mercado para su casa. Compara su casa con casas parecidas cerca: las que se vendieron, las que están a la venta ahora y las que no se vendieron. Usted recibe un rango de precios y el precio que yo recomiendo. La decisión final es suya.",
       "Empezar muy alto casi siempre le cuesta. Los compradores ponen más atención en las primeras semanas, y un precio alto pone su casa al lado de casas mejores a ese precio."],
  tip_more=["El banco del comprador también cuenta. No presta más de lo que su tasador dice que vale la casa.",
            "Las casas que no se venden terminan bajando de precio, y los compradores se preguntan por qué.",
            "Siempre le diré honestamente en cuánto creo que se venderá su casa, aunque no sea lo que usted esperaba oír."],
  more="Leer más", page="es/newsletter/issue-3.html",
  k_rates="LAS TASAS ESTA SEMANA",
  rate=f"El promedio nacional de la tasa hipotecaria fija a 30 años fue de <strong>{R(r1)}%</strong> en la semana del {wk_es or B()}. {({'up': 'Subió', 'down': 'Bajó'}.get(way) or B('Subió o bajó'))} desde {R(r0)}% la semana anterior. (Fuente: Freddie Mac.)",
  rate2="Su tasa depende de usted. Un prestamista le puede decir la suya.",
  k_q="UNA PREGUNTA RÁPIDA", q="¿Qué cosa sobre vender una casa siempre ha querido saber? Responda a este correo. Le contesto directamente a usted, y también en un próximo boletín."),
}
