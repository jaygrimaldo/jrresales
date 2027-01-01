#!/usr/bin/env python3
"""
jrresales.com site builder.

Everything that changes lives in one place: SITE (brand, contact, links)
and CONTENT (page text, listings, reviews). Run `python3 build.py` and the
finished site lands in /docs, ready for GitHub Pages.

To switch from NorthGroup to HomeSmart later: edit the BRAND block below
and rebuild. Nothing else changes.
"""
import json, os, shutil, html
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "docs"

# ---------------------------------------------------------------- SITE SETUP
BRAND = {
    "brokerage": "NorthGroup Real Estate",
    "brokerage_note": "NorthGroup Real Estate is now part of HomeSmart.",
    "brokerage_note_es": "NorthGroup Real Estate ahora es parte de HomeSmart.",
    "office": "P.O. Box 106, Landrum, SC 29356",
    "broker_in_charge": "Rick Markowski, Broker-in-Charge",
    "brokerage_site": "https://jrgrimaldo.northgroupre.com",
}

SITE = {
    "domain": "jrresales.com",
    "agent": "J.R. Grimaldo",
    "title_tag": "J.R. Grimaldo, Real Estate Professional – Upstate SC",
    "license": "SC License #95641",
    "phone": "864-381-2326",
    "phone_tel": "+18643812326",
    "email": "jr@jrREsales.com",
    "home_town": "Landrum, SC",
    # J.R.'s focus area (10/27/2026). He still takes listings elsewhere.
    "areas": ["Landrum", "Campobello", "Inman", "Boiling Springs", "Greer", "Lyman",
              "Duncan", "Wellford", "Travelers Rest", "Taylors"],
    # Added 12/28/2026: English (J.R., 10:19 AM), Spanish (J.R., 10:52 AM).
    "areas_more": ["Greenville", "Simpsonville", "Fountain Inn"],
    # Leave empty to send the valuation form by the visitor's own email app.
    # Paste a Formspree form ID (e.g. "xabcdefg") to send through Formspree.
    "formspree_id": "mdeenynr",
    "review_page": "https://jaygrimaldo.github.io/reviews",
    "valuation_domain": "jrrevalues.com",
    "facebook": "",
    # Profiles that point back to this site (checked 10/22/2026). Used in the
    # hidden "who is this agent" label Google reads (schema.org RealEstateAgent).
    "profiles": ["https://www.facebook.com/jrresales",
                 "https://www.zillow.com/profile/Jose%20Grimaldo3",
                 "https://www.instagram.com/jrgrimaldorealtor/"],
}

# ------------------------------------------------------------------ CONTENT
LISTINGS = [
    {
        "address": "300 Colony Rd, Travelers Rest, SC 29690",
        "price": "$309,999",
        "line": "Full brick ranch on a corner lot in Points North, built in 1978. Three bedrooms, two full baths, all on one level. USDA area: qualified buyers may put $0 down.",
        "line_es": "Casa de ladrillo de un solo nivel en lote de esquina en Points North, construida en 1978. Tres recámaras y dos baños completos. Zona USDA: los compradores que califiquen pueden comprar con $0 de enganche.",
        "mls": "Greenville MLS 1605021",
        "link": "https://jrgrimaldo.northgroupre.com/property/63-1605021-300-colony-road-travelers-rest-SC-29690",
        "photo": "300-colony-rd.jpg",
        "video": "https://youtu.be/FHupS4fN2ik",  # walkthrough tour, posted 12/16/2026
        # Back on the market (Active) 12/15/2026; banner removed 12/16 (J.R.).
    },
    {
        "address": "207 Penrith Ct, Simpsonville, SC 29681",
        "price": "$352,999",
        "role": "Repeat client",  # Berhane bought 1220 Cyndis Ln with J.R. in 2025, then listed Penrith
        "role_es": "Cliente previo",
        "line": "Investor opportunity: leased through May 31, 2027. The buyer takes over the lease. Four bedrooms, two and a half baths, about 1,980 sq ft on a cul-de-sac in Villages at Windsor. New roof in late 2024.",
        "line_es": "Oportunidad para inversionistas: rentada hasta el 31 de mayo de 2027. El comprador asume el contrato de alquiler. Cuatro recámaras, dos baños y medio, unos 1,980 pies cuadrados en una calle cerrada en Villages at Windsor. Techo nuevo a finales de 2024.",
        "mls": "Greenville MLS 1567172",
        "link": "https://jrgrimaldo.northgroupre.com/property/63-1567172-207-penrith-court-simpsonville-SC-29681",
        "photo": "207-penrith-ct.jpg",
    },
]

# Listings marked off_market still show (J.R.'s decision, 10/27/2026) but
# carry a "Temporarily off the market" banner across the photo, and come
# after the on-market listings.
ALL_LISTINGS = LISTINGS
LISTINGS = sorted(ALL_LISTINGS, key=lambda x: bool(x.get("off_market")))

# Newest or strongest first. No closing dates shown. "role" says which side
# J.R. represented. Only use photos from J.R.'s own listings; a home he sold
# for a buyer gets no photo unless J.R. took it himself.
SOLD = [
    {"address": "248 Page Creek Blvd, Landrum, SC 29356", "price": "Sold for $392,500",
     "role": "Sold for the seller \u00b7 Repeat client",
     "role_es": "Representé al vendedor \u00b7 Cliente previo",
     "line": "Three bedrooms, two baths in Landrum. I helped these same clients buy it seven years earlier.",
     "line_es": "Tres recámaras y dos baños en Landrum. Siete años antes, ayudé a estos mismos clientes a comprarla.",
     "photo": "248-page-creek-blvd.jpg"},
    {"address": "420 Cloverdale Ln, Simpsonville, SC 29681", "price": "Sold for $175,000",
     "role": "Sold for the seller \u00b7 Referred by a past client",  # Willimon, referred by her son Russell Beaver
     "role_es": "Representé al vendedor \u00b7 Recomendado por un cliente previo",
     "line": "Three bedrooms, one and a half baths in Simpsonville.",
     "line_es": "Tres recámaras y un baño y medio en Simpsonville.",
     "photo": "420-cloverdale-ln.jpg"},
    {"address": "140 Belshire Dr, Greer, SC 29650", "price": "Sold for $395,000",
     "role": "Sold for the seller \u00b7 Repeat client",
     "role_es": "Representé al vendedor \u00b7 Cliente previo",
     "line": "Three bedrooms, two and a half baths in Greer. I helped these same clients buy it two years earlier.",
     "line_es": "Tres recámaras y dos baños y medio en Greer. Dos años antes, ayudé a estos mismos clientes a comprarla.",
     "photo": "140-belshire-dr.jpg"},  # J.R.'s own listing photo 1 (Greenville MLS 1535838), closed 11/2024
    {"address": "304 Talbert Trail, Landrum, SC 29356", "price": "Sold for $290,000",
     "role": "Represented the buyer \u00b7 Repeat client",  # Bests, first bought Page Creek with J.R. in 2018
     "role_es": "Representé al comprador \u00b7 Cliente previo",
     "line": "Three bedrooms, two baths in Landrum.",
     "line_es": "Tres recámaras y dos baños en Landrum.",
     "photo": "304-talbert-trail.jpg"},  # owner's own photo, sent to J.R. 10/22/2026
]

# Google reviews (Kerri H., "Knight Vision", Jeff D.) copied word for word from
# J.R.'s Google Business Profile 10/22/2026. Others copied from the NorthGroup testimonials page (same four as the HomeSmart
# "What My Clients Say" page). Slava's uses the HomeSmart wording, which
# fixes a typo in the NorthGroup copy.
# More closed sales from J.R.'s dotloop (read 10/22/2026), newest first.
# The three with photos above are not repeated here. Closing dates kept in the
# comment only; the site shows no dates. side: "S" = sold for the seller,
# "B" = represented the buyer.
SOLD_MORE = [
    # Every closed sale from dotloop and OneDrive (checked with J.R. 10/23/2026),
    # newest first. The four photo cards above are not repeated here.
    # side: "S" sold for the seller, "B" represented the buyer, "SB" both sides.
    # tag: "repeat" = a later deal for a family that already closed one with J.R.
    # (J.R.'s rule: selling and buying in the same move is one hiring, not a
    # repeat). "referral" = referred by a past client. Dates in comments only.
    # Left off on purpose: 150 Buck Branch Rd, Mill Spring NC (J.R. no longer
    # holds an NC license), "2019 Grimaldo" (his own), 724 Ridge Dr (Cassar).
    ("1220 Cyndis Ln", "Greer", "B", "$304,990"),                  # 04/2025
    ("241 Pebble Springs Dr", "Taylors", "S", "$193,000"),         # 03/2025
    ("305 Pebble Springs Dr", "Taylors", "S", "$162,000"),         # 12/2024
    ("302 E. Faris Rd", "Greenville", "B", "$722,500", "repeat"),  # 12/2024
    ("248 Pebble Springs Dr", "Taylors", "S", "$185,000", "repeat"),  # 09/2024
    ("102 Ridge Rd", "Greenville", "S", "$275,000", "repeat"),     # 08/2024
    ("161 Dogwood Ave", "Spartanburg", "B", "$150,000"),           # 04/2024
    ("648 Cotton Branch Dr", "Boiling Springs", "B", "$219,000"),  # 03/2024
    ("1 Octavia Rd", "Taylors", "B", "$412,500", "repeat"),        # 11/2023
    ("102 Ridge Rd", "Greenville", "B", "$298,755", "repeat"),     # 04/2023
    ("15 Heron Dr", "Fountain Inn", "S", "$268,000", "repeat"),    # 04/2023
    ("406 Aniken Cir", "Boiling Springs", "B", "$255,100"),        # 09/2022
    ("361 Pewter Cir", "Simpsonville", "B", "$421,980", "repeat"), # 08/2022
    ("437 Buchanan Ridge Rd", "Taylors", "B", "$323,967", "referral"),  # 07/2022 Robinson, referred by Jeff DiStefano
    ("140 Belshire Dr", "Greer", "B", "$380,000", "referral"),     # 06/2022 Hawkins first deal, referred by Jeff DiStefano
    ("14 Garfield Ln", "Simpsonville", "S", "$299,999", "repeat"), # 06/2022
    ("410 Meadors Ave", "Greenville", "B", "$196,000"),            # 07/2021
    ("100 McCauley Rd Ext", "Travelers Rest", "S", "$245,000"),    # 07/2021
    ("501 Thorington Ct", "Greer", "S", "$370,000", "repeat"),     # 06/2021
    ("121 Bagwell Farm Rd", "Spartanburg", "S", "$334,900", "repeat"),  # 06/2021
    ("205 Noble St", "Greer", "B", "$273,000"),                    # 12/2020
    ("207 Pebble Springs Dr", "Taylors", "S", "$64,900"),          # 11/2020 seller Rosemary Covella Slate (manufactured home)
    ("2 Horseback Way", "Travelers Rest", "S", "$99,000", "repeat"),  # 11/2020
    ("307 Winding Willow Trl", "Taylors", "B", "$198,000"),        # 10/16/2020 buyer Rosemary Covella Slate (same move as her 207 Pebble Springs sale)
    ("214 Pebble Springs Dr", "Taylors", "S", "$93,000"),          # fall 2020 Peter Hildebrandt and Victoriano Mendez; two offers ($93,000 Posey, $93,500 Hartzig), no closing paper; lower one shown
    ("285 Pebble Springs Dr", "Taylors", "S", "$80,000"),          # 09/2020 manufactured home
    ("330 N Buncombe Rd", "Greer", "SB", "$108,000"),              # 06/2020 J.R. represented one side and handled the other as a transaction broker (customer, not client)
    ("334 N Buncombe Rd", "Greer", "S", "$110,000"),               # 06/2020
    ("4 Bullard Ct", "Greer", "B", "$287,500"),                    # 06/2020
    ("3704 Ballenger Rd", "Greer", "S", "$224,000"),               # 06/2020
    ("3702 Ballenger Rd", "Greer", "S", "$210,000"),               # 06/2020
    ("292 Pebble Springs Dr", "Taylors", "S", "$110,000", "repeat"),  # spring 2020 mobile home, listed 03/2020 at $110,500; J.R.: "sold for 110,000 something"
    ("304 Clemson Ave", "Greenville", "B", "$87,145"),             # 11/2019
    ("208 Buchanan Ridge Rd", "Taylors", "B", "$316,523"),         # 11/2019 new build, Lincoln Park lot 123 (DiStefano first deal)
    ("4 Twin Falls Dr", "Simpsonville", "B", "$162,000"),          # 10/2019
    ("14 Garfield Ln", "Simpsonville", "B", "$196,000"),           # 08/2019
    ("12 Uneeda Dr", "Greenville", "S", "$105,000", "repeat"),     # 05/2019
    ("15 Heron Dr", "Fountain Inn", "B", "$169,500", "repeat"),    # 2019
    ("101 S. Valley Ln", "Greenville", "B", "$37,000"),            # 05/2019 lot
    ("213 Brannon Ave", "Greer", "S", "$109,000"),                 # 04/2019
    ("930 Harmony Rd", "Ware Shoals", "B", "$142,000"),            # 04/2019
    ("325 Rock Quarry Rd", "Travelers Rest", "B", "$95,000"),      # 2019
    ("117 New Castle Pl", "Simpsonville", "S", "$98,000"),         # 09/2018
    ("1671 Hampton Rd", "Inman", "B", "$112,000"),                 # 2018
    ("102 Old Grove Rd", "Piedmont", "B", "$133,500"),             # 08/24/2018 buyer Dineene D. Hicks (J.R. confirmed 10/23)
    ("308 Covington Dr", "Inman", "S", "$192,900"),                # 08/2018 contract price
    ("309 Holly Oaks Ln", "Inman", "B", "$296,600"),               # 07/2018
    ("316 Covington Dr", "Inman", "S", "$200,000"),                # 07/2018
    ("128 Bonnie Woods Dr", "Greenville", "B", "$153,000"),        # 05/2018
    ("110 Birdie Ln", "Fountain Inn", "S", "$69,900"),             # 05/2018
    ("12 Uneeda Dr", "Greenville", "B", "$104,000"),               # 05/2018
    ("702 Watermarke Ln", "Anderson", "B", "$300,000"),            # 03/2018
    ("210 Legacy Dr", "Inman", "S", "$183,800"),                   # 03/2018
    ("248 Page Creek Blvd", "Landrum", "B", "$234,000"),           # 2018 contract price
    ("115 James Rd", "Campobello", "B", "$178,400"),               # 12/2017
    ("221 Ashley Danielle Dr", "Duncan", "B", "$128,000"),         # 12/2017 (county renumbered from 215; deed fix 7/2021)
    ("501 Thorington Ct", "Greer", "B", "$308,000", "repeat"),     # 09/2017
    ("407 Jewelwood Dr", "Lyman", "S", "$200,000", "repeat"),      # 2017
    ("318 Tearose Ln", "Simpsonville", "B", "$188,000", "referral"),  # 03/2017
    ("705 Cannon Ford Rd", "Inman", "B", "$45,700"),               # 2017
    ("516 Carey Dr", "Greer", "B", "$198,900"),                    # late 2016 contract price
    ("407 Jewelwood Dr", "Lyman", "B", "$198,500"),                # 08/2016
    ("2 Horseback Way", "Travelers Rest", "B", "$66,000"),         # 06/2016
    ("926 Winterhawk Cir", "Inman", "S", "$95,000"),               # 2016
]
REPEAT_FAMILIES = 10
# Google rating on the home page proof line. Checked on Google Maps 11/30/2026: 5.0 stars, 5 reviews.
# Update when the listing changes (J.R., 11/29/2026).
GOOGLE_RATING = "5.0"
# Three short reviews on the home page (J.R., 11/29/2026). Exact words from REVIEWS, shortened with "…".
# J.R. picked Brooke, Kerri and Darrell on 11/30/2026.
HOME_REVIEWS = [
    ("Brooke H.", "4 years later I've chosen JR to help me sell my home. It's been an excellent experience. He is very prompt with every detail of the process.",
     "4 años después, elegí a JR para ayudarme a vender mi casa. Ha sido una experiencia excelente. Es muy puntual con cada detalle del proceso."),
    ("Kerri H.", "We bought and sold and bought again from JR and the timing was like none other. … He's very hard working and will go the extra mile.",
     "Compramos, vendimos y volvimos a comprar con JR, y la coordinación fue como ninguna otra. … Es muy trabajador y hace el esfuerzo extra."),
    ("Darrell K.", "I truly appreciate you and what you did for us. … We couldn't be happier that we got everything completed in time for Mom to enjoy it.",
     "De verdad le agradezco lo que hizo por nosotros. … No podríamos estar más contentos de haber terminado todo a tiempo para que mamá lo disfrutara."),
]

REVIEWS = [
    {"quote": "Had a great first home buyers experience with this agent. He worked on my time frame and went over and above to get things going. I just closed on my first house and I couldn't have picked a better realtor! Thanks JR for all of your help! UPDATE: 4 years later I've chosen JR to help me sell my home. It's been an excellent experience. He uses a really neat drone for professional pictures for the listing. He is very prompt with every detail of the process. I'm very pleased and couldn't ask for a better realtor.",
     "quote_es": 'Tuve una gran experiencia como compradora de primera vivienda con este agente. Trabajó según mis tiempos y fue más allá para que todo avanzara. Acabo de cerrar la compra de mi primera casa y no pude haber elegido un mejor agente. ¡Gracias JR por toda tu ayuda! ACTUALIZACIÓN: 4 años después, elegí a JR para ayudarme a vender mi casa. Ha sido una experiencia excelente. Usa un dron muy bueno para tomar fotos profesionales de la propiedad. Es muy puntual con cada detalle del proceso. Estoy muy satisfecha y no podría pedir un mejor agente.',
     "name": "Brooke H.", "where": "bought, then sold"},
    {"quote": "JR did so much for me and my husband. JR was very punctual, able to be reached, willing to go the extra mile and was cheerful all the way through. We bought and sold and bought again from JR and the timing was like none other. It happened on same day where he told us bf closing of our new home that our old sold. So on the same day.. it was an awesome experience. He\u2019s very hard working and will go the extra mile (s)!!! I will not use another realtor as long as JR is around",
     "quote_es": 'JR hizo muchísimo por mí y por mi esposo. JR fue muy puntual, fácil de localizar, dispuesto a hacer un esfuerzo extra y de buen ánimo de principio a fin. Compramos, vendimos y volvimos a comprar con JR, y la coordinación fue como ninguna otra. Pasó el mismo día: antes del cierre de nuestra casa nueva nos avisó que la anterior ya se había vendido. Así que el mismo día... fue una experiencia increíble. Es muy trabajador y hace el esfuerzo extra (¡y más!). No usaré a otro agente mientras JR esté disponible.',
     "name": "Kerri H.", "where": "Google review"},
    {"quote": "J.R. Grimaldo helped my family more than I ever imagined and could ever repay. He not only got us into our dream home, he sold our home and my mother's home. He took care of all the details to make the selling process a breeze. J.R. was always there whenever we had questions or concerns. We will continue our relationship with J.R. for many years to come. We recommend J.R. to ANYONE looking to buy or sell.",
     "quote_es": 'J.R. Grimaldo ayudó a mi familia más de lo que jamás imaginé y más de lo que podría devolverle. No solo nos consiguió la casa de nuestros sueños, también vendió nuestra casa y la casa de mi madre. Se encargó de todos los detalles para que el proceso de venta fuera muy sencillo. J.R. siempre estuvo ahí cuando tuvimos preguntas o dudas. Seguiremos nuestra relación con J.R. por muchos años. Recomendamos a J.R. a CUALQUIERA que quiera comprar o vender.',
     "name": "Google reviewer", "where": "bought and sold"},
    {"quote": "A really great agent, if that is what you are searching for :) JR is a fantastic agent. He is very helpful and positive, as well as fair to everyone involved in the process. I always felt like we were in good hands with JR. As an agent he is always available, getting back to you if you have any questions or concerns in a prompt manner. I highly recommend JR as an agent. In our case he did take on a situation, manufactured homes in a place where residents don't actually own the land -- but do own their home -- despite not being that familiar with the arrangement. He caught on fast, was willing to tackle our situation and we had success. I guess in a nutshell JR takes a lot of the stress of selling or buying a home out of the process.",
     "quote_es": 'Un agente realmente excelente, si es eso lo que busca :) JR es un agente fantástico. Es muy servicial y positivo, y además justo con todos los involucrados en el proceso. Siempre sentí que estábamos en buenas manos con JR. Como agente siempre está disponible y responde pronto a cualquier pregunta o inquietud. Recomiendo mucho a JR como agente. En nuestro caso tomó una situación poco común: casas prefabricadas en un lugar donde los residentes no son dueños del terreno, pero sí de su casa, aunque no conocía bien ese tipo de arreglo. Aprendió rápido, estuvo dispuesto a tomar nuestro caso y tuvimos éxito. En resumen, JR le quita mucho del estrés a vender o comprar una casa.',
     "name": "Peter H.", "where": ""},
    {"quote": "I just wanted to thank you again for helping us so much! I was so against trying to sell our house until Rusty and Sarah sold and then \"poof!!\", they were moving. I truly appreciate you and what you did for us. God makes things happen at the right time and we couldn't be happier that we got everything completed in time for Mom to enjoy it.",
     "quote_es": 'Solo quería agradecerle otra vez por ayudarnos tanto. Yo estaba muy en contra de intentar vender nuestra casa, hasta que Rusty y Sarah vendieron la suya y, de pronto, ya se mudaban. De verdad le agradezco lo que hizo por nosotros. Dios hace que las cosas pasen en el momento correcto, y no podríamos estar más contentos de haber terminado todo a tiempo para que mamá lo disfrutara.',
     "name": "Darrell K.", "where": "seller"},
    {"quote": "JR was an excellent realtor to work with. Always on time, informative, professional and easy to communicate with. We had a great experience and would definitely recommend to our family and friends.",
     "quote_es": 'JR fue un agente excelente con quien trabajar. Siempre puntual, informativo, profesional y fácil de comunicarse. Tuvimos una gran experiencia y sin duda lo recomendaríamos a nuestra familia y amigos.',
     "name": "Slava S.", "where": ""},
    {"quote": "My wife and I were very pleased with J.R. Grimaldo's professionalism. He certainly is a credit to himself and his company!",
     "quote_es": 'Mi esposa y yo quedamos muy satisfechos con el profesionalismo de J.R. Grimaldo. Sin duda es un orgullo para él mismo y para su empresa.',
     "name": "Jeff D.", "where": "Google review"},
]

EN = {
    "lang": "en", "dir_prefix": "", "other_lang": "es", "other_label": "Español",
    # Menu cut from 11 links to 6 (J.R., 11/29/2026, claude/Website_Review_Decisions_2026-11-29.md item 4).
    # Newsletter, My Listings and Search Homes moved to the bottom of every page (FOOT_LINKS). "Home" link put back 11/30 (J.R.: most visitors won't know to tap his name).
    "nav": [("index.html", "Home"), ("home-value.html", "Home Value"), ("free-books.html", "Free Guides"),
            ("sold.html", "Sold Homes"), ("reviews.html", "Reviews"),
            ("about.html", "About J.R."), ("contact.html", "Contact")],
    "foot_links": [("newsletter.html", "Newsletter"), ("listings.html", "My Listings")],
    "hero_guide_btn": "Read my free seller guide. No email needed.",
    "proof": "{n} homes sold and bought since 2016. {r} families came back. {g} stars on Google.",
    "rev_h2": "What clients say",
    "rev_more": "Read all reviews",
    "search_label": "Search Homes",
    "hero_h1": "Thinking about selling your Upstate home? Start with a real number.",
    "hero_p": "Tell me the address. Within one business day, I'll prepare your valuation myself. I look at your home and the recent sales around it. Not a computer guess.",
    "hero_btn": "Get my home's value",
    "hero_addr": "Your home address",
    "truths": [
        ("Prepared by me", "I look at your home and the recent sales nearby myself. Automatic estimates skip that step."),
        ("One business day", "You get a written valuation by email. Fast enough to plan with, careful enough to trust."),
        ("Free, no strings", "No fee and no obligation. Use it to plan, or just to know."),
    ],
    "why_h2": "Quality over quantity.",
    "why_p": "I'd rather do a great job for each client than juggle as many as I can. Most of my clients are sellers. When you list with me, you're not one file in a stack.",
    "why_bullets": [
        "Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.",
        "Honest pricing, even when it isn't what you hoped to hear.",
        "A negotiator on your side from the first offer to the closing table.",
        "Drone photos and a neighbor mailing on every listing.",
        "Fluent in English and Spanish.",
    ],
    "why_btn": "More about J.R.",
    "listings_h2": "On the market now",
    "listings_btn": "See all my listings",
    "cta_h2": "Ready to talk it through?",
    "cta_p": "Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message. No pressure, no script.",
    "cta_btn": "Text J.R.",
    "hero_who": "J.R. Grimaldo, Real Estate Professional",
    "hero_where": "Landrum, SC · Hablo español",
    "hero_call": "Text 864-381-2326. Fastest way to reach me.",
    "text_btn": "Text J.R. at 864-381-2326",
    "text_fast": "Fastest way to reach me.",
    "val_btn": "Get my home's value",
    "hm_sold_h2": "Recently sold",
    "hm_sold_p": "A few of the homes I've sold for my clients.",
    "hm_sold_btn": "See all my sales",
    "hm_books_h2": "Free Guides & Books",
    "hm_books_p": "My Seller's Guide walks you through a home sale, step by step. It opens right away, no email needed. I also have two short printed books, one on selling and one for homes that didn't sell the first time. I'll mail those. No cost, no obligation.",
    "hm_books_btn": "See the guides and books",
    # home value page
    "hv_h1": "What's my home worth?",
    "hv_p": "Fill in what you can. I'll pull the recent sales around you, look at your home's details, and send you a written valuation within one business day.",
    "hv_fields": {
        "name": "Your name", "email": "Email", "phone": "Phone (optional)",
        "address": "Home address", "city": "City", "zip": "ZIP",
        "beds": "Bedrooms", "baths": "Bathrooms", "sqft": "Square feet (if known)",
        "year": "Year built (if known)", "updates": "Recent updates, condition, anything I should know",
        "timing": "When are you thinking of selling?",
        "timing_opts": ["Just curious", "In the next 3 months", "3 to 12 months", "More than a year"],
        "submit": "Send my request",
        "fine": "You'll also get my monthly newsletter. I never sell your information. I use it only to answer you and to send what you asked for.",
    },
    "hv_after_h2": "What happens next",
    # Required by SC Code 40-60-30(1) (checked on scstatehouse.gov 11/13/2026).
    "hv_law": "This is a Real Estate agent's opinion of value, not an appraisal. This valuation service may not be used for the purposes of obtaining financing in a federally related transaction.",
    "hv_after": [
        "Your request lands in my inbox.",
        "I pull the comparable sales and look at your home's details.",
        "You get a written valuation by email within one business day, with the sales I used so you can see the reasoning.",
    ],
    "hv_note": "I prepare every valuation myself. It is not an automatic estimate. I'm a licensed South Carolina Real Estate Professional. That's why it takes a day instead of a second.",
    # listings
    "li_h1": "My listings",
    "li_empty": "Nothing on the market under my name right now. New listings show up here first, before the postcards go out.",
    "li_mls": "MLS",
    "li_btn": "Details and photos",
    "so_h1": "Sold homes",
    "so_empty": "Recent sales will be listed here with their final prices. Ask me about any of them.",
    "so_intro": "Most of my business comes from past clients and the people they send my way. Here are recent sales, and which side I represented.",
    "so_story_h2": "Four homes, one agent.",
    "so_story": "C. and K. first bought a home with me in 2018. Since then they've come back three more times, in 2019, 2023, and 2024. Each time I sold the home they had and helped them buy the next one. Twice, we closed on the sale and the purchase on the same day.",
    "so_more_h2": "Every home I've helped sell and buy",
    "so_stats1": "homes sold and bought since 2016.",
    "so_stats2": "families have come back to work with me again.",
    "so_see_all": "See the rest of my sales",
    "so_fine": "Newest first.",
    "so_sides": {"S": "Sold for the seller", "B": "Represented the buyer", "SB": "Helped both buyer and seller"},
    "so_tags": {"repeat": "Repeat client", "referral": "Referred by a past client"},
    # about
    "ab_h1": "“Principles Before Profits”",
    "ab_p1": "Honesty and integrity are what you can expect when you hire me. I help people sell and buy homes across the Upstate, and I'm based in Landrum.",
    "ab_p2": "I give you a clear read on your situation, guide you through each step, and deal with problems before they grow. I negotiate for you from the first offer to closing.",
    "ab_p3": "Here's how I work. I'm genuinely concerned with my clients' best interest, and I don't let up on whatever comes up between the signed contract and closing day. My clients tend to stay friends long after the keys change hands. Ten families have come back to buy or sell with me again, and others have sent their friends and family my way.",
    "ab_p4": "If you plan to sell your home and buy another one in the area, ask me how I can save you real money.",
    "ab_p5": "I am fluent in English and Spanish.",
    "ab_why_h2": "Here's why my clients keep coming back",
    "ab_why": [
        "I believe in quality over quantity. Every client gets my full attention, from the first call to the closing table. Most of them are sellers.",
        "Most of the buyers I work with are past clients, or friends and family they send my way.",
        "Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.",
    ],
    "ab_facts_h2": "The details",
    "ab_facts": [
        ("Licensed", "Licensed South Carolina Real Estate Professional since 2016, SC License #95641"),  # licensed Feb 2016 (J.R.)
        ("Brokerage", BRAND["brokerage"]),
        ("Based in", "Landrum, SC"),
        ("Serving", ", ".join(SITE["areas"] + SITE["areas_more"])),
        ("Member", "Western Upstate Association of REALTORS®, South Carolina Association of REALTORS®, National Association of REALTORS®"),
        ("Languages", "English and Spanish"),
    ],
    # reviews
    "rv_h1": "What clients say",
    "rv_empty": "Client reviews are being gathered now. If you've worked with me, I'd be grateful for a few words.",
    "rv_btn": "Leave a review",
    "rv_ask": "Worked with me?",
    "rv_note": "",
    # contact
    "ct_h1": "Get in touch",
    "ct_p": "Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message. You won't be passed to an assistant or a call center.",
    "ct_call": "Text me (fastest)",
    "ct_email": "Email",
    "ct_office": "Mailing address",
    "ct_fine": "You'll also get my monthly newsletter. I never sell your information. I use it only to answer you and to send what you asked for.",
    "ct_form_h2": "Or send a note",
    "ct_fields": {"name": "Your name", "email": "Email", "phone": "Phone (optional)",
                  "message": "How can I help?", "submit": "Send"},
    # free books
    "bk_h1": "Free Guides & Books",
    "bk_p": "These are my books. Pick the ones you want and I'll mail them to you. Free. No cost, no obligation, and no sales call.",
    "bk_pick": "Which books would you like? Check one or more.",
    "bk_more": "About this book",
    "bk_h1_one": "Free book: {title}",
    "bk_req_h2": "Get your free copy",
    "bk_req_p": "I'll mail it to you. Want the others too? Check them as well.",
    "bk_back": "All guides and books",
    "bk_p_over": "Pick the one you want to know more about. Each page tells you what's inside and lets you ask for a copy. My two guides open right away, with no email needed. The two books are printed and mailed to you. All free, with no cost and no obligation.",
    "bk_fields": {"name": "Your name", "email": "Email", "phone": "Phone (optional)",
                  "street": "Street address", "city": "City", "state": "State", "zip": "ZIP",
                  "submit": "Mail me my books",
                  "fine": "You'll also get my monthly newsletter. I never sell your information. I use it only to answer you and to send what you asked for.",
                  "ok": "Thank you. I got your request. I'll mail it to you myself in the next few days.",
                  "need": "Please check at least one book."},
    # newsletter
    "nl_h1": "My monthly newsletter",
    "nl_p": "The first Wednesday of each month, I send a short email about homes in our part of the Upstate: what homes are selling for in our towns, whether sales are up or down, where mortgage rates stand, and a tip or two for homeowners. It's free, and you can stop it anytime.",
    "nl_sign_h2": "Get it by email",
    "nl_fields": {"name": "Your name", "email": "Email", "submit": "Sign me up",
                  "fine": "I never sell your information. I use it only to answer you and to send what you asked for.",
                  "ok": "Thank you. You're on the list. Watch for my next newsletter in your inbox."},
    "nl_past_h2": "Past issues",
    "nl_empty": "The first issue is coming soon. Sign up above and it will come straight to your inbox.",
    "nl_back": "All newsletters",
    "bk_after_h2": "What happens next",
    "bk_after": [
        "Your request lands in my inbox.",
        "I put your books in the mail, usually within a few days.",
        "That's it. If you ever want to talk about your home, text me at 864-381-2326. If not, enjoy the books.",
    ],
    "footer_rights": "All rights reserved.",
    "footer_eho": "Equal Housing Opportunity.",
}

ES = {
    "lang": "es", "dir_prefix": "es/", "other_lang": "en", "other_label": "English",
    "nav": [("index.html", "Inicio"), ("home-value.html", "Valor de su casa"), ("free-books.html", "Guías gratis"),
            ("sold.html", "Casas vendidas"), ("reviews.html", "Reseñas"),
            ("about.html", "Sobre J.R."), ("contact.html", "Contacto")],
    "foot_links": [("newsletter.html", "Boletín"), ("listings.html", "Mis propiedades")],
    "hero_guide_btn": "Lea mi guía gratis para vendedores. No hace falta dar su correo.",
    "proof": "{n} casas vendidas y compradas desde 2016. {r} familias regresaron. {g} estrellas en Google.",
    "rev_h2": "Lo que dicen mis clientes",
    "rev_more": "Leer todas las reseñas",
    "search_label": "Buscar casas",
    "hero_h1": "¿Piensa vender su casa en el Upstate? Empiece con un número real.",
    "hero_p": "Deme la dirección. En un día hábil, yo mismo le preparo su valuación. Reviso su casa y las ventas recientes a su alrededor. No es un cálculo de computadora.",
    "hero_btn": "Quiero saber el valor de mi casa",
    "hero_addr": "Dirección de su casa",
    "truths": [
        ("Preparada por mí", "Yo mismo reviso su casa y las ventas recientes cercanas. Los estimados automáticos se saltan ese paso."),
        ("Un día hábil", "Recibe una valuación por escrito en su correo. Rápida para planear, cuidadosa para confiar."),
        ("Gratis, sin compromiso", "Sin costo y sin obligación. Úsela para planear, o solo para saber."),
    ],
    "why_h2": "Calidad antes que cantidad.",
    "why_p": "Prefiero hacer un gran trabajo para cada cliente que atender a todos los que pueda. La mayoría de mis clientes son vendedores. Cuando me contrata para vender, usted no es un expediente más en la pila.",
    "why_bullets": [
        "Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje.",
        "Precios honestos, aunque no sea lo que esperaba oír.",
        "Un negociador de su lado desde la primera oferta hasta el cierre.",
        "Fotos con dron y envío postal a los vecinos en cada propiedad.",
        "Hablo inglés y español.",
    ],
    "why_btn": "Más sobre J.R.",
    "listings_h2": "En venta ahora",
    "listings_btn": "Ver todas mis propiedades",
    "cta_h2": "¿Listo para conversar?",
    "cta_p": "Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje. Sin presión.",
    "cta_btn": "Enviar texto a J.R.",
    "hero_who": "J.R. Grimaldo, Profesional de Bienes Raíces",
    "hero_where": "Landrum, SC · Hablo español",
    "hero_call": "Envíe un texto al 864-381-2326. Es lo más rápido.",
    "text_btn": "Envíe un texto a J.R. al 864-381-2326",
    "text_fast": "Es lo más rápido.",
    "val_btn": "Quiero saber el valor de mi casa",
    "hm_sold_h2": "Vendidas recientemente",
    "hm_sold_p": "Algunas de las casas que he vendido para mis clientes.",
    "hm_sold_btn": "Ver todas mis ventas",
    "hm_books_h2": "Guías y libros gratis",
    "hm_books_p": "Mi guía para vendedores le explica la venta de una casa, paso a paso, y está en español. Se abre enseguida, sin dar su correo. También tengo dos libros cortos impresos, en inglés: uno sobre vender y otro para casas que no se vendieron la primera vez. Esos se los envío por correo. Sin costo ni compromiso.",
    "hm_books_btn": "Ver las guías y libros",
    "hv_h1": "¿Cuánto vale mi casa?",
    "hv_p": "Llene lo que pueda. Yo busco las ventas recientes a su alrededor, reviso los detalles de su casa, y le envío una valuación por escrito en un día hábil.",
    "hv_fields": {
        "name": "Su nombre", "email": "Correo electrónico", "phone": "Teléfono (opcional)",
        "address": "Dirección de la casa", "city": "Ciudad", "zip": "Código postal",
        "beds": "Recámaras", "baths": "Baños", "sqft": "Pies cuadrados (si lo sabe)",
        "year": "Año de construcción (si lo sabe)", "updates": "Mejoras recientes, condición, cualquier cosa que deba saber",
        "timing": "¿Cuándo piensa vender?",
        "timing_opts": ["Solo por curiosidad", "En los próximos 3 meses", "De 3 a 12 meses", "En más de un año"],
        "submit": "Enviar mi solicitud",
        "fine": "También recibirá mi boletín mensual. Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.",
    },
    "hv_after_h2": "Qué pasa después",
    # Required by SC Code 40-60-30(1); the law's sentence is also given in English, word for word.
    "hv_law": "Esta es la opinión de valor de un agente de bienes raíces, no un appraisal (el informe de valor que pide el banco). Este servicio de valuación no se puede usar para obtener financiamiento en una transacción relacionada con el gobierno federal. En inglés, como lo dice la ley: <i lang=\"en\">This valuation service may not be used for the purposes of obtaining financing in a federally related transaction.</i>",
    "hv_after": [
        "Su solicitud llega a mi correo.",
        "Busco las ventas comparables y reviso los detalles de su casa.",
        "Recibe una valuación por escrito en un día hábil, con las ventas que usé para que vea el razonamiento.",
    ],
    "hv_note": "Yo mismo preparo cada valuación. No es un cálculo automático. Soy Profesional de Bienes Raíces con licencia en Carolina del Sur. Por eso toma un día y no un segundo.",
    "li_h1": "Mis propiedades",
    "li_empty": "Por ahora no tengo propiedades en venta a mi nombre. Las nuevas aparecen aquí primero, antes de que salgan las postales.",
    "li_mls": "MLS", "li_btn": "Detalles y fotos",
    "so_h1": "Casas vendidas",
    "so_empty": "Las ventas recientes aparecerán aquí con su precio final. Pregúnteme por cualquiera de ellas.",
    "so_intro": "La mayor parte de mi trabajo viene de clientes anteriores y de las personas que ellos me recomiendan. Aquí hay ventas recientes, y a qué lado representé.",
    "so_story_h2": "Cuatro casas, un solo agente.",
    "so_story": "C. y K. compraron su primera casa conmigo en 2018. Desde entonces han vuelto tres veces más, en 2019, 2023 y 2024. Cada vez vendí la casa que tenían y los ayudé a comprar la siguiente. Dos veces cerramos la venta y la compra el mismo día.",
    "so_more_h2": "Todas las casas que he ayudado a vender y comprar",
    "so_stats1": "casas vendidas y compradas desde 2016.",
    "so_stats2": "familias han vuelto a trabajar conmigo.",
    "so_see_all": "Ver el resto de mis ventas",
    "so_fine": "Las más recientes primero.",
    "so_sides": {"S": "Representé al vendedor", "B": "Representé al comprador", "SB": "Ayudé al comprador y al vendedor"},
    "so_tags": {"repeat": "Cliente previo", "referral": "Recomendado por un cliente previo"},
    "ab_h1": "“Principios Antes De Ganancias”",
    "ab_p1": "Honestidad e integridad es lo que puede esperar cuando me contrata. Ayudo a vender y comprar casas en todo el Upstate, y vivo en Landrum.",
    "ab_p2": "Le doy una idea clara de su situación, lo guío en cada paso y me ocupo de los problemas antes de que crezcan. Negocio por usted desde la primera oferta hasta el cierre.",
    "ab_p3": "Así trabajo yo. Me importa de verdad el interés de mis clientes, y no me detengo ante nada de lo que surja entre la firma del contrato y el día del cierre. Mis clientes suelen seguir siendo amigos mucho después de recibir las llaves. Diez familias han vuelto a comprar o vender conmigo, y otros me han recomendado a sus amigos y familiares.",
    "ab_p4": "Si piensa vender su casa y comprar otra en la zona, pregúnteme cómo puedo ahorrarle dinero de verdad.",
    "ab_p5": "Hablo inglés y español con fluidez.",
    "ab_why_h2": "Por qué mis clientes regresan",
    "ab_why": [
        "Creo en la calidad antes que la cantidad. Cada cliente recibe toda mi atención, desde la primera llamada hasta el cierre. La mayoría son vendedores.",
        "La mayoría de los compradores con quienes trabajo son clientes anteriores, o amigos y familiares que ellos me recomiendan.",
        "Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje.",
    ],
    "ab_facts_h2": "Los datos",
    "ab_facts": [
        ("Licencia", "Profesional de Bienes Raíces con licencia en Carolina del Sur desde 2016, Licencia de SC #95641"),
        ("Agencia", BRAND["brokerage"]),
        ("Vivo en", "Landrum, SC"),
        ("Zona de servicio", ", ".join(SITE["areas"] + SITE["areas_more"])),
        ("Miembro", "Western Upstate Association of REALTORS®, South Carolina Association of REALTORS®, National Association of REALTORS®"),
        ("Idiomas", "Inglés y español"),
    ],
    "rv_h1": "Reseñas",
    "rv_note": "Traducidas del inglés. Las reseñas originales están en la versión en inglés de esta página.",
    "rv_empty": "Estoy reuniendo reseñas de clientes. Si ha trabajado conmigo, le agradecería unas palabras.",
    "rv_btn": "Dejar una reseña",
    "rv_ask": "¿Trabajó conmigo?",
    "ct_h1": "Contacto",
    "ct_p": "Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje. No lo pasarán a un asistente ni a un centro de llamadas.",
    "ct_fine": "También recibirá mi boletín mensual. Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.",
    "ct_call": "Mensaje de texto (lo más rápido)", "ct_email": "Correo", "ct_office": "Dirección postal",
    "ct_form_h2": "O envíe un mensaje",
    "ct_fields": {"name": "Su nombre", "email": "Correo electrónico", "phone": "Teléfono (opcional)",
                  "message": "¿En qué puedo ayudarle?", "submit": "Enviar"},
    "bk_h1": "Guías y libros gratis",
    "bk_p": "Estos son mis libros. Elija los que quiera y se los envío por correo. Gratis. Sin costo, sin compromiso y sin llamada de ventas. Los libros están escritos en inglés.",
    "bk_pick": "¿Qué libros quiere? Marque uno o más.",
    "bk_more": "Sobre este libro",
    "bk_h1_one": "Libro gratis: {title}",
    "bk_req_h2": "Pida su copia gratis",
    "bk_req_p": "Se la envío por correo. ¿Quiere los otros también? Márquelos.",
    "bk_back": "Todas las guías y libros",
    "bk_p_over": "Elija el que quiera conocer. Cada página explica qué trae y le permite pedir una copia. Mis dos guías se abren enseguida, sin dar su correo: la guía para vendedores está en español, y la guía para dueños que venden por su cuenta está en inglés. Los dos libros están en inglés, y se los envío impresos por correo. Todo es gratis, sin costo y sin compromiso.",
    "bk_fields": {"name": "Su nombre", "email": "Correo electrónico", "phone": "Teléfono (opcional)",
                  "street": "Dirección", "city": "Ciudad", "state": "Estado", "zip": "Código postal",
                  "submit": "Envíenme mis libros",
                  "fine": "También recibirá mi boletín mensual. Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.",
                  "ok": "Gracias. Recibí su solicitud. Yo mismo se lo envío por correo en los próximos días.",
                  "need": "Por favor marque al menos un libro."},
    "nl_h1": "Entre Vecinos con José",
    "nl_p": "Este es mi boletín mensual en español. El primer miércoles de cada mes, envío un correo corto sobre las casas en nuestra parte del Upstate: en cuánto se venden las casas en nuestros pueblos, si las ventas suben o bajan, cómo están las tasas de hipoteca, y un consejo o dos para los dueños de casa. Es gratis, y puede cancelarlo cuando quiera.",
    "nl_sign_h2": "Recíbalo por correo",
    "nl_fields": {"name": "Su nombre", "email": "Correo electrónico", "submit": "Inscribirme",
                  "fine": "Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.",
                  "ok": "Gracias. Ya está en la lista. Busque mi próximo boletín en su correo."},
    "nl_past_h2": "Boletines anteriores",
    "nl_empty": "El primer boletín sale pronto. Inscríbase arriba y le llegará directo a su correo.",
    "nl_back": "Todos los boletines",
    "bk_after_h2": "Qué pasa después",
    "bk_after": [
        "Su solicitud llega a mi correo.",
        "Pongo sus libros en el correo, normalmente en unos días.",
        "Eso es todo. Si algún día quiere hablar de su casa, envíeme un texto al 864-381-2326. Si no, disfrute los libros.",
    ],
    "footer_rights": "Todos los derechos reservados.",
    "footer_eho": "Igualdad de oportunidades de vivienda.",
}

# The printed books J.R. offers (photographed 10/26/2026). All are in English.
# Remove a book here when he runs out of copies. "Complete Guide to Buying a Home"
# was taken off 10/26/2026: J.R. wants the site to draw sellers, not buyers.
# Its cover image (book-buyers.png) is kept in assets in case he wants it back.
BOOKS = [
    # Descriptions rewritten 10/26/2026 from the books' real tables of contents
    # (J.R. sent photos) and approved by J.R. Publisher claims in chapter titles
    # ("15% more money," "20% rule," "without dropping the price") are left out
    # on purpose: on J.R.'s site they would read as his promises.
    {"key": "How to Sell Homes Fast for Top Dollar", "slug": "free-book-sell-fast", "photo": "book-sellers.png",
     "title": "How to Sell Homes Fast for Top Dollar",
     "line": "For homeowners thinking about selling. How to get your home ready, find buyers, and negotiate the best price.",
     "line_es": "Para dueños que piensan vender. Cómo preparar su casa, encontrar compradores y negociar el mejor precio.",
     "about": [
         "This book walks you through selling your home in the order it happens. It starts with the first steps. Then it covers getting the house ready, getting it in front of buyers, and getting the best deal.",
         "Getting ready: how to make the outside look inviting from the street, how to set up rooms so buyers can picture living there, and which upgrades pay back what they cost. One chapter covers the 80/20 rule: a few jobs make most of the difference, so do those first.",
         "Selling: how to market your home and find buyers, the mistakes sellers make most often, and lessons from sellers who learned the hard way. The last two chapters are about negotiating: how to stand firm, and what to do and not do when offers come in.",
     ],
     "about_es": [
         "Este libro lo guía para vender su casa en el orden en que pasan las cosas. Empieza con los primeros pasos. Luego explica cómo preparar la casa, cómo hacer que los compradores la vean, y cómo lograr el mejor trato.",
         "La preparación: cómo hacer que la casa se vea atractiva desde la calle, cómo arreglar los cuartos para que los compradores se imaginen viviendo ahí, y qué mejoras recuperan lo que cuestan. Un capítulo explica la regla del 80/20: unos pocos trabajos hacen la mayor diferencia, así que hágalos primero.",
         "La venta: cómo promover su casa y encontrar compradores, los errores más comunes de los vendedores, y lecciones de quienes aprendieron por las malas. Los dos últimos capítulos tratan de la negociación: cómo mantenerse firme, y qué hacer y qué no hacer cuando llegan las ofertas. El libro está en inglés.",
     ]},
    {"key": "Expired!? A Guide for Selling Homes Others Couldn't Sell", "slug": "free-book-expired", "photo": "book-expired.png",
     "title": "Expired!? A Guide for Selling Homes Others Couldn't Sell",
     "line": "For owners whose home was listed and didn't sell. Why it happens, and what to change before you try again.",
     "line_es": "Para dueños cuya casa estuvo en venta y no se vendió. Por qué pasa, y qué cambiar antes de intentarlo otra vez.",
     "about": [
         "Your home was on the market, and the listing ran out without a sale. That's frustrating, and it happens to good homes too. This short book explains why.",
         "It covers whether the listing price really matters, what to avoid, how easy it is to sell a home for less than it's worth, and what stops even well-kept homes from selling.",
         "Then it turns to the second try: what you can change besides the price, how to catch buyers' attention, and why staging (setting up the rooms for showings) really matters. If your home didn't sell, read this before you sign with anyone again, including me.",
     ],
     "about_es": [
         "Su casa estuvo en venta y el contrato terminó sin una venta. Es frustrante, y también les pasa a casas buenas. Este libro corto explica por qué.",
         "Trata de si el precio de venta de verdad importa, qué evitar, lo fácil que es vender una casa por menos de lo que vale, y qué impide que se vendan aun las casas bien cuidadas.",
         "Luego habla del segundo intento: qué puede cambiar además del precio, cómo captar la atención de los compradores, y por qué de verdad importa preparar la casa para las visitas. Si su casa no se vendió, léalo antes de firmar con alguien otra vez, incluso conmigo. El libro está en inglés.",
     ]},
]

# ------------------------------------------------------------------- HTML
CSS = r"""
:root{
  --ink:#1b2730; --ink-2:#4a5a66; --ridge:#2f4b5f; --ridge-deep:#213746;
  --haze:#e9eef1; --paper:#ffffff; --stone:#eef3f6; --gold:#b98a2c; --gold-ink:#7a5a17;
  --line:#d8dde1; --focus:#b98a2c;
  --maxw:1080px; --gutter:20px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Source Serif 4",Georgia,"Times New Roman",serif;font-size:18px;line-height:1.55}
img{max-width:100%;display:block}
a{color:var(--ridge);text-decoration-thickness:1px;text-underline-offset:3px}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
h1,h2,h3{font-weight:600;line-height:1.15;margin:0 0 .5em;letter-spacing:-.01em}
h1{font-size:clamp(2rem,5.5vw,3.2rem)}
h2{font-size:clamp(1.5rem,3.6vw,2.1rem)}
h3{font-size:1.15rem}
p{margin:0 0 1em;max-width:62ch}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 var(--gutter)}
/* header */
.top{background:var(--ridge-deep);color:#fff}
.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:64px}
.brand{color:#fff;text-decoration:none;font-weight:600;font-size:1.2rem;letter-spacing:.01em;white-space:nowrap}
.brand small{display:block;font-weight:400;font-size:.8rem;opacity:.8}
nav.menu{display:none}
nav.menu a{color:#fff;text-decoration:none;margin-left:14px;font-size:1rem;white-space:nowrap;border-bottom:2px solid transparent;padding:4px 0}
nav.menu a[aria-current]{border-color:var(--gold)}
nav.menu a.lang{border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:3px 10px;margin-left:16px}
.burger{background:none;border:1px solid rgba(255,255,255,.4);color:#fff;border-radius:6px;padding:8px 10px;font:inherit;font-size:.95rem;cursor:pointer}
.topright{display:flex;align-items:center;gap:8px}
.lang-m{color:#fff;text-decoration:none;border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:6px 12px;font-size:.92rem;white-space:nowrap}
@media(max-width:340px){.brand{font-size:1.1rem}.brand small{font-size:.75rem}.topright{gap:6px}.topright .lang-m,.topright .burger{font-size:.85rem;padding-left:8px;padding-right:8px}}
.drawer{display:none;background:var(--ridge);padding:8px 0 14px}
.drawer.open{display:block}
.drawer a{display:block;color:#fff;text-decoration:none;padding:12px var(--gutter);border-top:1px solid rgba(255,255,255,.12);font-size:1.05rem}
.drawer a[aria-current]{color:#f3d58a}
@media(min-width:1024px){.top .wrap{flex-wrap:wrap;row-gap:0;padding-top:12px}nav.menu{display:flex;align-items:center;flex-wrap:wrap;width:100%;border-top:1px solid rgba(255,255,255,.14);margin-top:10px;padding-block:8px 10px;row-gap:4px}nav.menu a{margin-left:0;margin-right:12px;font-size:.86rem}@media(max-width:1180px){nav.menu a{font-size:.8rem;margin-right:10px}}nav.menu{flex-wrap:nowrap!important}nav.menu a.srch{margin-left:auto}nav.menu a.lang{margin-left:4px;margin-right:0}.burger,.drawer,.topright{display:none!important}}
/* hero */
.hero{background:linear-gradient(180deg,var(--ridge-deep) 0,var(--ridge) 100%);color:#fff;padding:48px 0 56px}
.hero h1{max-width:18ch}
.hero p{color:#dfe7ec;max-width:52ch;font-size:1.08rem}
.addr{display:flex;flex-direction:column;gap:10px;margin-top:22px;max-width:560px}
.contact-grid a.ct-alt,.ct-alt{display:block;font-size:.9rem;font-weight:400;margin-top:6px}
/* Layout review 11/13/2026 */
.hero-call{margin:12px 0 0;display:flex;flex-direction:column;gap:6px;max-width:560px}
.hero-call span{font-size:.95rem;color:#dfe7ec}
.btn.btn-text{background:transparent;color:#fff;border:2px solid #fff;text-align:center;white-space:normal}
.btn.btn-text:hover{background:rgba(255,255,255,.12)}
.btn.btn-text.dark{color:var(--ridge-deep);border-color:var(--ridge-deep)}
.btn.btn-text.dark:hover{background:var(--haze)}
@media(min-width:620px){.hero-call{flex-direction:row;align-items:center;gap:14px}}
@media(max-width:719px){.hero-truths{grid-template-columns:repeat(3,1fr);gap:10px;padding:14px}.hero-truths p{display:none}.hero .hero-truths h3{font-size:.95rem;margin:0}.hero-truths>div{padding-top:8px}}
.sold-strip.mini{grid-template-columns:repeat(2,1fr);max-width:640px}
.sold-strip .tag.off{background:#9b1c1c}
.me-head{display:flex;align-items:center;gap:16px;margin-bottom:10px}
.me-head img{width:72px;height:72px;border-radius:50%;object-fit:cover;border:2px solid var(--gold);flex:none}
.me-head h1{margin:0}
.me-head .me-by{margin:2px 0 0;color:var(--ink-2);font-size:.98rem}
.hv-grid{display:grid;gap:28px}
.hv-side{background:var(--stone);border-radius:12px;padding:20px 22px}
@media(min-width:960px){.hv-grid{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:48px;align-items:start}.hv-side{position:sticky;top:24px}}
details.more-boxes{border:1.5px solid var(--line);border-radius:10px;padding:12px 14px}
details.more-boxes>summary{cursor:pointer;font-weight:600;color:var(--ridge)}
details.more-boxes[open]>summary{margin-bottom:12px}
details.more-boxes label{margin-top:10px}
.stats.top{margin:6px 0 18px;font-size:1.05rem}
.rv-grid{display:grid;gap:0 24px}
@media(min-width:900px){.rv-grid{grid-template-columns:1fr 1fr}.rv-grid blockquote{max-width:none}}
.ct-wrap{display:grid;gap:32px}
@media(min-width:900px){.ct-wrap{grid-template-columns:1fr 1fr;gap:56px;align-items:start}}
.ct-btns{display:grid;gap:12px;max-width:440px;margin-top:8px}
.btn.btn-big{font-size:1.15rem;padding:18px 22px;text-align:center;white-space:normal}
.ct-small{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.ct-small .btn{text-align:center}
@media(max-width:719px){.shelf{grid-template-columns:1fr 1fr;gap:12px}.shelf a{padding:12px;gap:8px}.shelf img{width:100%;max-width:120px}.shelf b{font-size:.95rem}.shelf span:not(.go){font-size:.85rem}}
.shelf .go.btn{display:block;text-decoration:none;font-size:.95rem;padding:10px 12px;white-space:normal;margin-top:4px}
.f-contact{list-style:none;margin:0 0 10px;padding:0;display:grid;gap:10px}
.f-contact a{font-size:1rem}
.f-towns{line-height:1.9}
.hv-law{margin:16px 0 0;max-width:70ch}
.addr input{font:inherit;font-size:1.05rem;padding:14px 16px;border:1px solid #fff;border-radius:8px;width:100%}
@media(min-width:620px){.addr{flex-direction:row}.addr input{flex:1}}
.btn{display:inline-block;background:var(--gold);color:#1b1503;font:inherit;font-weight:600;font-size:1.02rem;padding:14px 22px;border-radius:8px;border:0;text-decoration:none;cursor:pointer;white-space:nowrap}
.btn:hover{background:#cf9b34}
.btn.quiet{background:transparent;color:var(--ridge);border:1.5px solid var(--ridge)}
.btn.quiet:hover{background:var(--haze)}
/* home redesign */
/* Hero photo: Blue Ridge Mountains at sunset, by Sara Parlier on Unsplash
   (unsplash.com/photos/mmVBTYA45ok). Unsplash License: free for business use, no credit required. */
.hero{position:relative;overflow:hidden;padding:64px 0 48px;
  background:linear-gradient(180deg,rgba(12,24,36,.55) 0%,rgba(12,24,36,.42) 35%,rgba(12,24,36,.30) 65%,rgba(12,24,36,.35) 100%),
             url(hero-mountains-1200.jpg) 40% 100%/auto 150% no-repeat #21384c}
@media(min-width:900px){.hero{padding:96px 0 72px;
  background:linear-gradient(90deg,rgba(12,24,36,.86) 0%,rgba(12,24,36,.62) 42%,rgba(12,24,36,.18) 78%,rgba(12,24,36,.10) 100%),
             url(hero-mountains.jpg) center 65%/cover no-repeat #21384c}}
.hero .wrap{position:relative;z-index:1}
.hero-grid{display:grid;gap:32px;align-items:center}
@media(min-width:900px){.hero-grid{grid-template-columns:1fr 330px;gap:56px}}
.hero-me{display:none;text-align:center;color:#dfe7ec}
@media(min-width:900px){.hero-me{display:block}}
.hero-me img{width:280px;height:280px;border-radius:50%;object-fit:cover;margin:0 auto 14px;border:4px solid var(--gold);box-shadow:0 18px 40px rgba(0,0,0,.35)}
.hero-me b{display:block;color:#fff;font-size:1.1rem}
.hero-me span{font-size:.95rem}
.hero-me-m{display:flex;align-items:center;gap:12px;margin-bottom:18px;color:#dfe7ec;font-size:.95rem}
.hero-me-m img{width:64px;height:64px;border-radius:50%;object-fit:cover;border:2px solid var(--gold)}
.hero-me-m b{display:block;color:#fff}
@media(min-width:900px){.hero-me-m{display:none}}

.hero h1,.hero p{text-shadow:0 1px 12px rgba(10,22,32,.45)}
.truths > div{border-top:3px solid var(--gold);padding-top:14px}
.hero-truths{margin-top:44px;padding:20px 22px 22px;background:rgba(12,24,36,.58);border-radius:12px;-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px)}
.hero .hero-truths h3{color:#fff}
.hero .hero-truths p{color:#e6edf2;text-shadow:none}
@media(min-width:900px){.hero-truths{margin-top:56px}}
.sold-strip{display:grid;gap:16px;grid-template-columns:repeat(2,1fr)}
@media(min-width:900px){.sold-strip{grid-template-columns:repeat(4,1fr)}}
.sold-strip figure{margin:0;border-radius:12px;overflow:hidden;background:#fff;border:1px solid var(--line)}
.sold-strip .im{position:relative;aspect-ratio:4/3}
.sold-strip img{width:100%;height:100%;object-fit:cover}
.sold-strip .tag{position:absolute;left:10px;top:10px;background:var(--ridge-deep);color:#fff;font-size:.78rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;padding:4px 9px;border-radius:4px}
.sold-strip figcaption{padding:10px 12px 12px;font-size:.92rem;color:var(--ink-2)}
.sold-strip figcaption b{display:block;color:var(--ridge-deep);font-size:1.05rem}
.towns-band{border-bottom:1px solid #dde5ea}
.towns-band .town-btns{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:18px}
@media(min-width:640px){.towns-band .town-btns{grid-template-columns:repeat(3,1fr)}}
@media(min-width:1000px){.towns-band .town-btns{grid-template-columns:repeat(5,1fr)}}
.town-btns a{display:block;text-align:center;padding:13px 10px;border:1.5px solid var(--ridge);border-radius:8px;color:var(--ridge);text-decoration:none;font-weight:600;font-size:1rem;background:#fff}
.town-btns a:hover,.town-btns a:focus-visible{background:var(--ridge);color:#fff}
.towns-band .note{font-size:.92rem;color:var(--ink-2);margin-top:14px}
.gtop{padding-top:18px;padding-bottom:26px}
.ghead{display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:center}
.ghead img{width:74px;height:auto;border-radius:3px;box-shadow:0 3px 10px rgba(0,0,0,.2)}
.ghead .kick{font-size:.82rem;color:var(--ink-2);margin:0 0 2px}
.ghead h1{font-size:1.45rem;margin:0;line-height:1.15}
.gtop .gline{margin:12px 0 14px;font-size:1rem}
.gtop form.sheet{gap:10px}
.gtop form.sheet .fine{margin:0;font-size:.85rem}
.gtop form.sheet input{padding:10px 12px}
.glong{max-width:70ch}
.gshort-h{margin:12px 0 2px;font-size:.82rem;font-weight:600;color:var(--ink-2);text-transform:uppercase;letter-spacing:.06em}
.gshort{margin:0;padding-left:1.1em;font-size:.95rem;line-height:1.35}
.gshort li{margin:2px 0}
.gagain{margin-top:24px}
.gopenp{margin:4px 0 10px}.gopenp .btn{display:block;max-width:420px}
.gextra-h{margin:10px 0 2px;font-weight:600}.gextra{margin:0 0 6px;padding-left:1.1em}.gextra li{margin:6px 0}.gextra span{font-size:.9rem;color:var(--ink-2)}
.gshare{margin:14px 0;padding:12px 14px;border:1px dashed var(--ridge);border-radius:8px;max-width:560px}.gshare p{margin:0 0 8px}
.morehelp{margin-top:22px;padding:16px 18px;background:var(--haze);border-radius:10px;max-width:640px}.morehelp h2{font-size:1.15rem;margin:0 0 4px}.morehelp>p{margin:0 0 8px;font-size:.92rem;color:var(--ink-2)}.morehelp ul{margin:0;padding-left:1.1em}.morehelp li{margin:8px 0}.morehelp li span{font-size:.9rem;color:var(--ink-2)}
/* Seller's Guide pages carry the short bullets; tighten so the button stays near the first phone screen */
@media(max-width:799px){.gtop.has-short{padding-top:10px}.gtop.has-short .ghead img{width:60px}.gtop.has-short .ghead h1{font-size:1.3rem}
.gtop.has-short .gshort-h{margin-top:8px}.gtop.has-short .gline{margin:8px 0 10px;font-size:.95rem}
.gtop.has-short form.sheet{gap:8px}.gtop.has-short form.sheet label{gap:3px;font-size:.92rem}.gtop.has-short form.sheet input{padding:8px 12px}}
.pair{display:grid;grid-template-columns:1.7fr 1fr;gap:10px}
@media(min-width:800px){.gtop{padding-top:40px}.ghead img{width:150px}.ghead{gap:28px}.ghead h1{font-size:2.4rem}.gtop .gline{font-size:1.1rem;margin:18px 0}}
.guidehero{display:grid;gap:26px;align-items:center}
.guidehero img{width:100%;max-width:180px;height:auto;border-radius:6px;box-shadow:0 8px 24px rgba(0,0,0,.18)}
@media(min-width:800px){.guidehero img{max-width:260px}.guidehero.has-cover{grid-template-columns:260px 1fr;gap:44px}}
.guidehero > div{max-width:720px}
.books-band{background:var(--ridge-deep);color:#fff}
.books-band .wrap{display:grid;gap:28px;align-items:center}
@media(min-width:900px){.books-band .wrap{grid-template-columns:1fr 1fr;gap:48px}}
.books-band p{color:#dfe7ec}
.books-row{display:flex;justify-content:center;align-items:flex-end;gap:6px}
.books-row a{flex:1;max-width:190px}
.books-row img{width:100%;height:auto;transition:transform .2s}
.books-row a.guide{padding:0 8px 4.5%}
.books-row a.guide img{border-radius:3px;box-shadow:0 6px 16px rgba(0,0,0,.35)}
.books-row a:hover img,.books-row img:hover{transform:translateY(-6px)}
.why-one ul.plain{max-width:820px}
.why-one ul.plain{columns:1}
@media(min-width:760px){.why-one ul.plain{columns:2;column-gap:40px}.why-one ul.plain li{break-inside:avoid}}
.quote-band blockquote{background:none;margin:0 auto;padding:0;max-width:46rem;text-align:center}
.quote-band blockquote p{font-size:clamp(1.25rem,2.6vw,1.6rem);font-style:italic;line-height:1.45;margin:0 auto .6em;max-width:none}
.hero-hl{color:#1b1503;font-weight:700;background:var(--gold);padding:1px 6px;border-radius:3px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.proof{margin:18px 0 0;font-weight:600;color:#fff;font-size:1.02rem;max-width:560px}
.hero-guide{margin:12px 0 0;max-width:560px}.hero-guide .btn{white-space:normal;text-align:center}
.f-links a{white-space:nowrap}
.quote-band.reviews3 h2{text-align:center}
.q3{display:grid;gap:22px;margin:10px auto 18px;max-width:72rem}
@media(min-width:860px){.q3{grid-template-columns:repeat(3,1fr)}}
.quote-band .q3 blockquote{text-align:left;max-width:none;background:#fff;border-radius:10px;padding:18px 20px;box-shadow:0 2px 10px rgba(0,0,0,.06)}
.quote-band .q3 blockquote p{font-size:1.05rem;margin:0 0 .5em}
.quote-band.reviews3>.wrap>p{text-align:center;margin-left:auto;margin-right:auto}
.quote-band .mark{font-size:4rem;line-height:.5;color:var(--gold);display:block;margin-bottom:10px}
/* sections */
section{padding:48px 0}
section.alt{background:var(--stone)}
.truths{display:grid;gap:22px}
.truths h3{margin-bottom:.25em}
.truths p{margin:0;color:var(--ink-2);font-size:1rem}
@media(min-width:720px){.truths{grid-template-columns:repeat(3,1fr);gap:32px}}
.split{display:grid;gap:28px;align-items:start}
@media(min-width:800px){.split{grid-template-columns:260px 1fr;gap:48px}}
.portrait{border-radius:14px;width:100%;max-width:300px;box-shadow:0 10px 30px rgba(33,55,70,.18)}
@media(max-width:480px){main .btn.quiet{white-space:normal;max-width:100%;box-sizing:border-box;text-align:center}}
.town-line{font-style:italic;font-size:1.12rem;border-left:3px solid var(--gold);padding-left:14px;margin:22px 0 0;max-width:62ch}.town-line .fine{font-style:normal}
ul.plain{padding-left:1.15em;margin:0 0 1.2em}
ul.plain li{margin-bottom:.45em}
/* listings */
.cards{display:grid;gap:20px}
@media(min-width:720px){.cards{grid-template-columns:repeat(2,1fr)}}
.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.card .ph{aspect-ratio:4/3;background:var(--haze) repeating-linear-gradient(45deg,transparent 0 14px,rgba(47,75,95,.06) 14px 28px);display:flex;align-items:center;justify-content:center;color:var(--ink-2);font-size:.95rem}
.card .ph img{width:100%;height:100%;object-fit:cover}
.card .ph{position:relative}
.card .offmk{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);background:rgba(155,28,28,.88);color:#fff;font-weight:600;font-size:1.05rem;letter-spacing:.04em;text-transform:uppercase;text-align:center;padding:12px 10px}
.card .body{padding:16px 18px 20px}
.more-sold{margin-top:40px}
.sold-list .rep{display:inline-block;margin-left:6px;font-size:.78rem;font-weight:600;color:#fff;background:var(--ridge);border-radius:999px;padding:1px 8px}
.more-sold h2{margin-bottom:.3em}
.more-sold .stats{font-size:1.1rem;line-height:1.6}
.more-sold .stats b{font-size:1.35rem;color:var(--ridge-deep)}
.all-sales summary{cursor:pointer;display:inline-block;font-weight:600;color:var(--ridge);border:1px solid var(--ridge);border-radius:8px;padding:10px 18px;list-style:none}
.all-sales summary::-webkit-details-marker{display:none}
.all-sales[open] summary{margin-bottom:8px}
.sold-list{list-style:none;padding:0;margin:16px 0 0;display:grid;gap:0;max-width:820px}
.sold-list li{display:grid;grid-template-columns:1fr auto;grid-template-areas:"a pr" "sd sd";gap:2px 16px;padding:12px 0;border-top:1px solid var(--line)}
.sold-list .a{grid-area:a}.sold-list .pr{grid-area:pr}.sold-list .sd{grid-area:sd}
.sold-list li:last-child{border-bottom:1px solid var(--line)}
.sold-list .a{font-weight:600}
.sold-list .c{color:var(--ink-2);font-weight:400}
.sold-list .pr{font-weight:600;color:var(--ridge-deep);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.sold-list .sd{font-size:.9rem;color:var(--gold-ink)}
@media(min-width:640px){.sold-list li{grid-template-columns:1fr 300px 110px;grid-template-areas:"a sd pr";align-items:baseline}}
.card .role{display:inline-block;font-size:.85rem;font-weight:600;color:var(--gold-ink);background:#f6edd9;border-radius:999px;padding:3px 10px;margin:0 0 10px}
.card{align-self:start}
.card .price{font-size:1.4rem;font-weight:600;color:var(--ridge-deep);margin:0 0 .15em}
.card .addr-l{margin:0 0 .5em;font-weight:600}
.card p{font-size:1rem;color:var(--ink-2)}
.card .mls{font-size:.85rem;color:var(--ink-2);margin-bottom:.9em}
.empty{background:var(--stone);border-radius:12px;padding:28px 24px;max-width:62ch}
/* forms */
form.sheet{display:grid;gap:14px;max-width:640px}
form.sheet label{display:grid;gap:6px;font-size:.98rem}
form.sheet input,form.sheet select,form.sheet textarea{font:inherit;font-size:1.02rem;padding:12px 14px;border:1px solid #9aa7b0;border-radius:8px;width:100%;background:#fff}
form.sheet textarea{min-height:120px}
.two{display:grid;gap:14px}
@media(min-width:560px){.two{grid-template-columns:1fr 1fr}.three{grid-template-columns:1fr 1fr 1fr}}
.three{display:grid;gap:14px}
.three.nums{grid-template-columns:1fr 1fr 1.3fr;gap:10px}
form.sheet label.consent{display:flex;gap:12px;align-items:flex-start;font-weight:600;background:#f4f7f9;border:1px solid #9aa7b0;border-radius:8px;padding:12px 14px;line-height:1.45}
form.sheet label.consent input{width:24px;height:24px;flex:0 0 24px;margin:2px 0 0;padding:0;accent-color:var(--gold-ink)}
.oh-price{font-size:1.9rem;font-weight:600;margin:.2em 0}
.oh-facts{font-size:1.1rem;margin:0 0 1em}
.oh-photos{display:grid;gap:10px;grid-template-columns:1fr}
.oh-photos img{width:100%;height:auto;border-radius:8px;display:block}
@media(min-width:720px){.oh-photos{grid-template-columns:1fr 1fr}.oh-photos img:first-child{grid-column:1/-1}}
.oh-owner{border:2px solid var(--gold-ink);border-radius:10px;padding:16px;margin:18px 0}
.oh-owner .oh-phone{font-size:2rem;font-weight:600;margin:.1em 0 .4em}
.oh-owner .btn{margin:4px 8px 4px 0}
.oh-disc{border:1px solid #9aa7b0;background:#f4f7f9;border-radius:10px;padding:16px 18px;font-size:1.02rem;line-height:1.55;margin-top:24px}
.oh-disc p{margin:0 0 .6em}.oh-disc p:last-child{margin:0;font-weight:600}
.fine{font-size:.9rem;color:var(--ink-2)}
.nl-list{list-style:none;padding:0;margin:0;max-width:720px}
.nl-list li{padding:14px 0;border-top:1px solid var(--line)}
.nl-list li:last-child{border-bottom:1px solid var(--line)}
.nl-list a{text-decoration:none}
.nl-body{max-width:65ch}
.nl-body h2{font-size:clamp(1.5rem,3.6vw,2.1rem);margin-top:0}
.nl-body h3{font-size:1.25rem;margin:0 0 .6em;color:var(--ridge-deep)}
.nl-kicker{font-size:.85rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--gold-ink);margin:0 0 .4em}
.nl-head h1{margin-bottom:.35em}
section[id]{scroll-margin-top:12px}
.tbl-wrap{overflow-x:auto;margin:6px 0 18px;border:1px solid var(--line);border-radius:10px;-webkit-overflow-scrolling:touch}
.nl-table{border-collapse:collapse;width:100%;min-width:640px;font-size:.97rem;font-variant-numeric:tabular-nums}
.nl-table caption{text-align:left;font-weight:600;padding:12px 14px 6px;color:var(--ink-2);font-size:.92rem}
.nl-table th,.nl-table td{padding:10px 14px;text-align:right;border-top:1px solid var(--line);white-space:nowrap}
.nl-table thead th{font-size:.85rem;color:var(--ink-2);font-weight:600;background:var(--stone)}
.nl-table th[scope=row],.nl-table thead th:first-child{text-align:left;position:sticky;left:0;background:var(--paper)}
.nl-table thead th:first-child{background:var(--stone)}
.nl-table tr.tot th,.nl-table tr.tot td{font-weight:700;background:#f6edd9}
.nl-table tr.tot th[scope=row]{background:#f6edd9}
.nl-sign{font-size:.92rem;color:var(--ink-2);margin-top:22px}
.nl-boxes{display:none;list-style:none;padding:0;margin:6px 0 18px}
.nl-boxes li{display:grid;gap:2px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;margin-bottom:8px;font-variant-numeric:tabular-nums}
.nl-boxes li span{color:var(--ink-2);font-size:.97rem}
.nl-boxes li.tot{background:#f6edd9;border-color:#e3d3ad}
.nl-boxes li.cap{border:0;padding:0 2px 4px;color:var(--ink-2);font-size:.9rem;font-weight:600}
@media(max-width:700px){.tbl-wrap{display:none}.nl-boxes{display:block}}
.books{display:grid;gap:18px;margin:0 0 6px}
@media(min-width:720px){.books{grid-template-columns:repeat(2,1fr);max-width:640px}}
.book{position:relative;display:grid;grid-template-columns:96px 1fr;gap:14px;align-items:start;padding:14px;border:1.5px solid var(--line);border-radius:12px;background:#fff;cursor:pointer}
@media(min-width:720px){.book{grid-template-columns:1fr;text-align:center}.book img{margin:0 auto}}
.book img{width:96px;height:auto}
@media(min-width:720px){.book img{width:150px}}
.book:has(input:checked){border-color:var(--gold);background:#fbf6ea;box-shadow:0 0 0 2px var(--gold)}
form.sheet .book input[type=checkbox]{position:absolute;top:12px;right:12px;width:24px;height:24px;padding:0;accent-color:var(--gold-ink);margin:0}
@media(min-width:720px){form.sheet .book input[type=checkbox]{left:12px;right:auto}}
.book b{display:block;font-size:1.02rem;margin-bottom:4px}
.book span{display:block;font-size:.95rem;color:var(--ink-2)}
form.sheet .books label{display:grid}
.gall .wrap{max-width:760px}.grow{display:grid;grid-template-columns:112px 1fr;gap:16px;align-items:center;padding:16px 0;border-top:1px solid var(--line)}
.grow img{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:4px}.grow h3{margin:0 0 4px;font-size:1.12rem;line-height:1.25}.grow p{margin:0 0 10px;font-size:.95rem;color:var(--ink-2);line-height:1.4}
.gall .ges{margin:26px 0 12px}@media(min-width:640px){.grow{grid-template-columns:140px 1fr;gap:24px}}
.shelf{display:grid;gap:18px}
@media(min-width:720px){.shelf{grid-template-columns:repeat(2,1fr);max-width:760px}}
@media(max-width:359px){.shelf{grid-template-columns:1fr}}
.shelf a{display:grid;gap:10px;padding:18px;border:1.5px solid var(--line);border-radius:12px;text-decoration:none;color:var(--ink);text-align:center;background:#fff}
.shelf a:hover{border-color:var(--gold);background:#fbf6ea}
.shelf img{width:170px;height:auto;margin:0 auto}
.shelf b{font-size:1.05rem}
.shelf span{font-size:.95rem;color:var(--ink-2)}
.shelf .go{color:var(--ridge);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.bookhero{display:grid;gap:24px;align-items:start}
@media(min-width:800px){.bookhero{grid-template-columns:300px 1fr;gap:48px}}
.bookhero img{width:130px;height:auto;margin:0}
@media(min-width:800px){.bookhero img{width:100%;max-width:320px;margin:0 auto}}
@media(max-width:799px){.bookhero{gap:14px}.bookhero h1{font-size:1.65rem}}
.form-err{font-size:.8rem;color:var(--ink-2);margin:4px 0 0;word-break:break-word}
.form-msg{padding:16px 18px;border-radius:8px;font-size:1.05rem;max-width:62ch;margin:0}
.form-msg.ok{background:#e6f1ea;color:#1d4a2e;border-left:4px solid #2f7a4a}
.form-msg.bad{background:#fbeaea;color:#6b1f1f;border-left:4px solid #b03a3a}
[hidden]{display:none!important}
.note{border-left:4px solid var(--gold);padding:12px 18px;background:var(--stone);max-width:62ch;margin:24px 0}
.note.story h2{font-size:1.3rem;margin:0 0 .3em}.note.story p{margin:0}
ol.steps{padding-left:1.2em;max-width:62ch}
ol.steps li{margin-bottom:.6em}
.facts{display:grid;gap:12px;max-width:720px}
.facts div{display:grid;grid-template-columns:120px 1fr;gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.facts div:last-child{border-bottom:1px solid var(--line)}
.facts b{font-weight:600;color:var(--ridge-deep)}
.contact-grid{display:grid;gap:18px;max-width:720px}
@media(min-width:720px){.contact-grid{grid-template-columns:repeat(3,1fr)}}
.contact-grid a{font-size:1.1rem;font-weight:600;text-decoration:none}
.contact-grid small{display:block;color:var(--ink-2);font-size:.9rem;margin-bottom:4px}
blockquote{margin:0 0 24px;padding:20px 22px;background:var(--stone);border-radius:12px;max-width:62ch}
blockquote p{font-size:1.05rem}
blockquote footer{color:var(--ink-2);font-size:.95rem}
/* footer */
footer.site{background:var(--ridge-deep);color:#cfd9e0;padding:36px 0 40px;font-size:.92rem}
footer.site .wrap{display:grid;gap:18px}
footer.site a{color:#fff}
footer.site .merge{color:#f3d58a;font-weight:600;font-size:1rem}
footer.site p{margin:0;max-width:none}
.privacy{max-width:680px}.privacy h2{font-size:1.25rem;margin:26px 0 6px}.privacy p{margin:0 0 10px}
@media(min-width:800px){footer.site .wrap{grid-template-columns:1fr 1fr}}
/* Footer newsletter sign-up: small and quiet, under the footer text (J.R., 11/10/2026). */
footer.site .nl-foot{grid-column:1/-1;border-top:1px solid rgba(255,255,255,.14);padding-top:14px;margin-top:2px;font-size:.86rem}
footer.site .nl-foot p.t{margin:0 0 8px;color:#cfd9e0}footer.site .nl-foot b{color:#fff;font-weight:600}
footer.site .nl-foot .row{display:flex;gap:8px;flex-wrap:wrap;max-width:460px}
footer.site .nl-foot label{flex:1 1 200px;display:block}
footer.site .nl-foot input[type=email]{width:100%;font:inherit;font-size:16px;padding:8px 10px;border-radius:6px;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);color:#fff}
footer.site .nl-foot input[type=email]::placeholder{color:#9fb0bc}
footer.site .nl-foot button{font:inherit;font-size:.88rem;font-weight:600;padding:8px 14px;border-radius:6px;border:1px solid rgba(255,255,255,.4);background:transparent;color:#fff;cursor:pointer;white-space:nowrap}
footer.site .nl-foot .form-msg{font-size:.88rem;padding:8px 10px;margin-top:8px;max-width:460px}
footer.site .nl-foot .form-err{color:#cfd9e0}
.hp{position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

JS = r"""
document.addEventListener('DOMContentLoaded',function(){
  var b=document.querySelector('.burger'),d=document.querySelector('.drawer');
  if(b&&d){b.addEventListener('click',function(){var o=d.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');});}
  var h=document.getElementById('hero-addr');
  if(h){h.addEventListener('submit',function(e){e.preventDefault();var v=(h.querySelector('input').value||'').trim(),ok=false;
    // The address goes to the next page through this visit's storage, not the page address (kept out of the Meta Pixel).
    try{sessionStorage.setItem('jr_addr',v);ok=true;}catch(err){}
    location.href=h.getAttribute('data-to')+(!ok&&v?'?address='+encodeURIComponent(v):'');});}
  var f=document.getElementById('addr-field');
  if(f){var q=new URLSearchParams(location.search).get('address');if(!q){try{q=sessionStorage.getItem('jr_addr');sessionStorage.removeItem('jr_addr');}catch(err){}}if(q)f.value=q;}
  // Source tag (J.R., 11/10/2026): a link like ?src=fbad marks where the visitor came from.
  // The tag is kept for the visit (sessionStorage), so it survives clicks to other pages,
  // and is written into each form's "source" field when it sends. No tag: the page's own source.
  var tag='';
  try{
    var qs=new URLSearchParams(location.search).get('src');
    // Nextdoor strips "src=" and leaves "?nextdoor" (J.R., 11/25/2026): a bare ?nextdoor counts as src=nextdoor.
    if(qs===null&&/^\?nextdoor(?:[&=]|$)/i.test(location.search))qs='nextdoor';
    if(qs!==null){qs=qs.trim().slice(0,60);if(qs){try{sessionStorage.setItem('jr_src',qs);}catch(e){}tag=qs;}}
    if(!tag){try{tag=sessionStorage.getItem('jr_src')||'';}catch(e){}}
  }catch(e){}
  // Guide opens (J.R., 11/29/2026): each tap on an open button sends a Meta Pixel event "GuideOpen"
  // with the guide's name and the source tag. Nothing about the visitor is sent.
  document.querySelectorAll('a.gopen').forEach(function(a){a.addEventListener('click',function(){
    var g=a.getAttribute('data-guide'),src=tag||(location.pathname==='/fsbo-guide.html'?'letter':'website');
    try{if(window.fbq)fbq('trackCustom','GuideOpen',{content_name:g,source:src});}catch(e){}
    // Google Analytics (12/21/2026): one event name per guide (open_land_guide, open_sellers_guide_es, ...)
    // so the guide shows in the plain Events report; the source tag rides along as "source".
    try{if(window.gtag)gtag('event','open_'+String(g||'guide').replace(/[^a-z0-9]+/gi,'_').toLowerCase(),{source:src,guide:g});}catch(e){}});});
  // Share button: the phone's own share menu, or copy the address.
  document.querySelectorAll('.js-share').forEach(function(b){b.addEventListener('click',function(){
    var u=b.getAttribute('data-url');
    if(navigator.share){navigator.share({url:u}).catch(function(){});return;}
    try{navigator.clipboard.writeText(u).then(function(){b.textContent=b.getAttribute('data-ok');});}catch(e){}});});
  document.querySelectorAll('form.js-fs').forEach(function(form){
    var sf=form.querySelector('input[name=source]');
    if(!sf){sf=document.createElement('input');sf.type='hidden';sf.name='source';sf.value='website';form.appendChild(sf);}
    sf.dataset.base=sf.value;
    if(tag)sf.value=tag;
    // Which form this is (same name the Pixel 'Lead' uses), sent as "form" so every entry says where it came from.
    var pg=(location.pathname.split('/').pop()||'index.html').replace(/\.html$/,'');
    var fname=(form.id==='nl-foot'?'footer':(pg==='index'?'home':pg))+(document.documentElement.lang==='es'?'-es':'');
    // Robot protection (J.R., 11/10/2026), nothing a person sees or has to do:
    // 1) a second hidden "honeypot" box that people never see; robots that fill every box fill it;
    // 2) the form only sends after a real person typed, tapped or clicked in it (robots' fake events don't count);
    // 3) a send less than 2 seconds after the page opened is treated as a robot.
    // Trap box (J.R., 11/20/2026): truly hidden (display:none) and a name autofill doesn't recognize.
    var hp=document.createElement('div');hp.className='hp';hp.style.display='none';hp.setAttribute('aria-hidden','true');
    hp.innerHTML='<input type="text" name="jr_hp_x7" tabindex="-1" autocomplete="off" value="">';
    form.appendChild(hp);
    var touched=false,opened=Date.now();
    ['input','keydown','pointerdown','touchstart','change'].forEach(function(ev){form.addEventListener(ev,function(x){if(x.isTrusted)touched=true;},true);});
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var btn=form.querySelector('button[type=submit]'),msg=form.querySelector('.form-msg'),label=btn.textContent;
      // No send without a real email, whatever started the send (a robot can skip the browser's own check).
      var em=form.querySelector('input[name=email]'),ev=em?(em.value||'').trim():'';
      if(!em||!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(ev)||!form.checkValidity()){
        if(e.isTrusted&&form.reportValidity)form.reportValidity();
        return;
      }
      // Robot checks (J.R., 11/20/2026): never throw a request away quietly. If a check trips, the request
      // still goes to J.R., marked "suspected_robot: yes" with the reason(s); the Monday check lists these separately.
      var why=[];
      if(((form.querySelector('input[name=jr_hp_x7]')||{}).value)||((form.querySelector('input[name=_gotcha]')||{}).value))why.push('trap box filled');
      if(Date.now()-opened<2000)why.push('sent too fast');
      if(!touched)why.push('no real tap');
      if(form.dataset.need&&!form.querySelector('input[name=books]:checked')){
        msg.className='form-msg bad';msg.textContent=form.dataset.need;msg.hidden=false;
        form.querySelector('.books').scrollIntoView({block:'center'});return;
      }
      if(btn.disabled)return;
      btn.disabled=true;btn.textContent=form.dataset.sending;msg.hidden=true;
      var old=form.querySelector('.form-err');if(old)old.remove();
      // One ID per request, kept across retries and taps, so any repeat is easy to spot (J.R., 11/5/2026).
      if(!form.dataset.rid)form.dataset.rid=Date.now().toString(36)+Math.random().toString(36).slice(2,8);
      var src=new FormData(form),base=[],errs=[];
      try{
        var g=function(k){return (src.get(k)||'').toString().trim();};
        var r={t:form.id==='hv-form'?'v':(form.id==='bk-form'?'b':(form.id.indexOf('nl-')===0?'n':(form.id==='sg-form'?'g':(form.id==='fg-form'?'f':(form.id==='sl-form'?'s':(form.id==='bg-form'?'y':(form.id==='fp-form'?'p':'c'))))))),l:document.documentElement.lang==='es'?'es':'en',
               n:g('name'),p:g('phone'),e:g('email'),a:[g('address')||g('street'),g('city')].filter(Boolean).join(', ')};
        base.push(['tap_to_reply',location.origin+'/reply.html#'+new URLSearchParams(r).toString()]);
      }catch(err){}
      if(!src.get('_subject'))src.set('_subject','Website form ('+fname+') from jrREsales.com');
      src.set('form',fname);
      src.delete('jr_hp_x7');
      // Formspree silently drops anything with _gotcha filled, so it never leaves the page filled.
      src.delete('_gotcha');
      if(why.length){
        src.set('_subject','[Suspected robot] '+src.get('_subject'));
        src.set('suspected_robot','yes');
        src.set('suspected_robot_reason',why.join(', '));
      }
      src.forEach(function(v,k){base.push([k,v]);});
      if(tag&&sf.dataset.base!==tag)base.push(['source_without_tag',sf.dataset.base]);
      base.push(['request_id',form.dataset.rid]);
      function done(){
        // Meta Pixel 'Lead' for sign-up forms (not the contact form). Only the form's name goes to Facebook.
        try{
          if(window.fbq&&form.id!=='ct-form'&&!why.length){
            fbq('track','Lead',{content_name:fname});
          }
        }catch(err){}
        form.querySelectorAll('label,.two,.three,.pair,.fine,button').forEach(function(el){el.hidden=true;});
        msg.className='form-msg ok';msg.textContent=form.dataset.ok;msg.hidden=false;
        msg.scrollIntoView({block:'center'});
      }
      function fail(code){
        btn.disabled=false;btn.textContent=label;
        msg.className='form-msg bad';msg.textContent=form.dataset.bad;msg.hidden=false;
        var sm=document.createElement('p');sm.className='form-err';sm.textContent='Error code: '+code;msg.insertAdjacentElement('afterend',sm);
      }
      function send(n){
        var fd=new FormData();base.forEach(function(kv){fd.append(kv[0],kv[1]);});
        fd.append('attempt',String(n));
        if(errs.length)fd.append('earlier_try_error',errs.join(' | '));
        var ctl=('AbortController' in window)?new AbortController():null,tm=ctl?setTimeout(function(){ctl.abort();},15000):null;
        fetch(form.dataset.fs,{method:'POST',body:fd,headers:{'Accept':'application/json'},signal:ctl?ctl.signal:undefined})
          .then(function(res){
            if(tm)clearTimeout(tm);
            if(res.ok){done();return;}
            return res.text().then(function(t){
              var code='HTTP '+res.status+(t?' '+t.slice(0,120):'');
              // Retry only when the problem may be passing; a 4xx answer means Formspree refused this request.
              if(res.status>=500||res.status===429)retry(n,code);else fail(code);
            });
          })
          .catch(function(err){
            if(tm)clearTimeout(tm);
            retry(n,(err&&err.name==='AbortError')?'timeout after 15 seconds':'network: '+((err&&err.message)||err));
          });
      }
      function retry(n,code){
        errs.push('try '+n+': '+code);
        if(n<3)setTimeout(function(){send(n+1);},1000*n);else fail(code);
      }
      send(1);
    });
  });
});
"""

def esc(s): return html.escape(s, quote=True)

import hashlib as _hl
# Added to the style and script links (site.css?v=...). It changes whenever the
# CSS or JS changes, so browsers never mix a new page with an old saved style file.
ASSET_V = _hl.sha1((CSS + JS).encode()).hexdigest()[:8]

def mail_form(T, lang, subject, fields_html, submit_label, form_id="", ok=None):
    """Formspree if an ID is set, otherwise a mailto that opens the visitor's mail app."""
    if SITE["formspree_id"]:
        ok_custom = ok
        action = f'https://formspree.io/f/{SITE["formspree_id"]}'
        hidden = (f'<input type="hidden" name="_subject" value="{esc(subject)}">'
                  f'<input type="hidden" name="language" value="{"Spanish" if lang == "es" else "English"}">'
                  + ('<input type="hidden" name="newsletter_label" value="NewsletterSpanish">' if lang == "es" else "") +
                  '<div style="display:none" aria-hidden="true"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off" value=""></div>')
        if lang == "es":
            ok = "Gracias. Su solicitud llegó a J.R. Recibirá respuesta en un día hábil."
            bad = "No se pudo enviar. Por favor envíe un texto a J.R. al " + SITE["phone"] + "."
            sending = "Enviando…"
        else:
            ok = "Thank you. Your request reached J.R. You'll hear back within one business day."
            bad = "That didn't go through. Please text J.R. at " + SITE["phone"] + "."
            sending = "Sending…"
        if ok_custom:
            ok = ok_custom
        return (f'<form class="sheet js-fs" id="{form_id}" data-fs="{action}" method="POST" '
                f'data-ok="{esc(ok)}" data-bad="{esc(bad)}" data-sending="{esc(sending)}">{hidden}{fields_html}'
                f'<button class="btn" type="submit">{esc(submit_label)}</button>'
                f'<p class="form-msg" role="status" aria-live="polite" hidden></p></form>')
    action = f'mailto:{SITE["email"]}?subject={esc(subject)}'
    return f'<form class="sheet" id="{form_id}" action="{action}" method="POST" enctype="text/plain">{fields_html}<button class="btn" type="submit">{esc(submit_label)}</button></form>'

AUTOFILL = {"name": "name", "email": "email", "phone": "tel", "street": "street-address", "address": "street-address",
            "city": "address-level2", "state": "address-level1", "zip": "postal-code"}

def field(name, label, typ="text", req=False, opts=None, textarea=False, fid=None):
    r = " required" if req else ""
    i = f' id="{fid}"' if fid else ""
    if name in AUTOFILL and not textarea and not opts:
        i += f' autocomplete="{AUTOFILL[name]}"'
    if textarea:
        return f'<label>{esc(label)}<textarea name="{name}"{r}></textarea></label>'
    if opts:
        o = "".join(f'<option>{esc(x)}</option>' for x in opts)
        return f'<label>{esc(label)}<select name="{name}">{o}</select></label>'
    return f'<label>{esc(label)}<input type="{typ}" name="{name}"{i}{r}></label>'

import json as _json
def _agent_ld(areas): return _json.dumps({
    "@context": "https://schema.org",
    "@type": "RealEstateAgent",
    "name": "J.R. Grimaldo",
    "jobTitle": "Real Estate Professional",
    "url": "https://" + SITE["domain"] + "/",
    "image": "https://" + SITE["domain"] + "/assets/jr-headshot.jpg",
    "telephone": SITE["phone_tel"],
    "email": SITE["email"],
    "address": {"@type": "PostalAddress", "streetAddress": "P.O. Box 106",
                "addressLocality": "Landrum", "addressRegion": "SC", "postalCode": "29356", "addressCountry": "US"},
    "areaServed": [{"@type": "City", "name": a + ", SC"} for a in areas],
    "knowsLanguage": ["en", "es"],
    "slogan": "“Principles Before Profits”",
    "parentOrganization": {"@type": "RealEstateAgent", "name": BRAND["brokerage"]},
    "sameAs": SITE["profiles"],
}, ensure_ascii=False).replace("</", "<\\/")
AGENT_LD = {"en": _agent_ld(SITE["areas"] + SITE["areas_more"]), "es": _agent_ld(SITE["areas"] + SITE["areas_more"])}

# Meta Pixel (J.R., 11/10/2026), exactly as J.R. gave it, plus his autoConfig line (a second lock
# against Facebook reading form fields on its own; added 11/10 at his request). Goes in the <head> of every layout() page.
META_PIXEL = """<!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('set','autoConfig',false,'1432161975184837');
fbq('init', '1432161975184837');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=1432161975184837&ev=PageView&noscript=1"
/></noscript>
<!-- End Meta Pixel Code -->"""

# Google tag for Google Analytics (J.R., 12/21/2026): the website's own visit counter, so J.R. can see
# which guide was opened and where visitors came from (Facebook's tracking page hides those details).
# Account "J.R. Grimaldo Real Estate" under jaygrimaldo4@gmail.com; property jrREsales.com; Google's
# optional data sharing turned off. Snippet exactly as Google gave it (container GTM-PZDSR9CG).
GOOGLE_TAG = """<!-- Google tag -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-PZDSR9CG"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<!-- End Google tag -->"""

# Runs before the Pixel: if a street address arrived in the page address (?address=..., from an
# old link), move it into this visit's storage and take it out of the address bar, so the Pixel
# never sends a street address to Facebook as part of the page address.
ADDR_SCRUB = ("<script>(function(){try{var u=new URL(location.href),a=u.searchParams.get('address');"
              "if(a!==null){try{sessionStorage.setItem('jr_addr',a);}catch(e){}u.searchParams.delete('address');"
              "history.replaceState(null,'',u.pathname+u.search+u.hash);}}catch(e){}})();</script>")

# Pages kept out of search and the sitemap: the unlisted Buyer's Guide page, and the letter-only
# FSBO page (fsbo-guide-info.html is the FSBO page for Google). Matched by file name, so es/fsbo-guide.html
# is hidden too, ON PURPOSE (J.R., 12/18/2026). A Spanish Buyer's Guide page, if ever made, must be added here.
NOINDEX_PAGES = {"buyers-guide.html", "fsbo-guide.html", "guides.html"}

# Share pictures (og:image) that differ from the default share.jpg: the guide pages show
# their own cover when shared on Facebook (J.R., 11/10/2026). Key: (language, page).
OG_IMAGES = {("en", "sellers-guide.html"): "share-sellers-guide.jpg",
             ("es", "sellers-guide.html"): "share-guia-vendedores.jpg",
             ("en", "fsbo-guide.html"): "share-fsbo-guide.jpg",
             ("en", "fsbo-guide-info.html"): "share-fsbo-guide.jpg",
             ("en", "buyers-guide.html"): "share-buyers-guide.jpg",
             ("en", "land-guide.html"): "share-land-guide.jpg",
             ("es", "land-guide.html"): "share-guia-terrenos.jpg"}

def footer_signup(T):
    """Small newsletter sign-up in every footer. Same Formspree form and subject as the newsletter page; source=footer."""
    es = T["lang"] == "es"
    if not SITE["formspree_id"]:
        return ""
    subj = "Newsletter sign-up from " + SITE["domain"] if not es else "Inscripción al boletín desde " + SITE["domain"]
    if es:
        line = (NL3.NAME_ES + " con José", ": una nota mensual breve sobre lo que se vendieron las casas en nuestros pueblos. Solo su correo.")
        btn, lab, ph = "Suscribirme", "Su correo electrónico", "Su correo"
        ok = T["nl_fields"]["ok"]
        bad = "No se pudo enviar. Por favor envíe un texto a J.R. al " + SITE["phone"] + "."
        sending = "Enviando…"
    else:
        line = ("Front Porch Notes", ": a short monthly note on what homes in our towns sold for. Your email, nothing else.")
        btn, lab, ph = "Sign me up", "Your email", "Your email"
        ok = T["nl_fields"]["ok"]
        bad = "That didn't go through. Please text J.R. at " + SITE["phone"] + "."
        sending = "Sending…"
    return (f'<form class="nl-foot js-fs" id="nl-foot" data-fs="https://formspree.io/f/{SITE["formspree_id"]}" method="POST" '
            f'data-ok="{esc(ok)}" data-bad="{esc(bad)}" data-sending="{esc(sending)}">'
            f'<input type="hidden" name="_subject" value="{esc(subj)}">'
            f'<input type="hidden" name="language" value="{"Spanish" if es else "English"}">'
            + ('<input type="hidden" name="newsletter_label" value="NewsletterSpanish">' if es else "") +
            '<input type="hidden" name="source" value="footer">'
            '<div style="display:none" aria-hidden="true"><input type="text" name="_gotcha" tabindex="-1" autocomplete="off" value=""></div>'
            f'<p class="t"><b>{esc(line[0])}</b>{esc(line[1])}</p>'
            f'<div class="row"><label><span class="vh">{esc(lab)}</span><input type="email" name="email" required placeholder="{esc(ph)}" autocomplete="email"></label>'
            f'<button type="submit">{esc(btn)}</button></div>'
            '<p class="form-msg" role="status" aria-live="polite" hidden></p></form>')

# Layout review 11/13/2026: smaller photo copies for phones (name-600.jpg) and photos far down the page
# load only when the visitor scrolls near them. No visible change.
import re as _re
def _img_opt(html_s):
    def fix(m):
        tag = m.group(0)
        src = _re.search(r'src="([^"]+)"', tag)
        if not src: return tag
        u = src.group(1)
        if "headshot" not in u and "loading=" not in tag:
            tag = tag.replace("<img ", '<img loading="lazy" ', 1)
        base = u.rsplit("/", 1)[-1]
        if base.endswith(".jpg") and "-600" not in base and "headshot" not in base:
            small = base[:-4] + "-600.jpg"
            if (SRC / "assets" / small).exists() and "srcset=" not in tag:
                su = u[:-len(base)] + small
                tag = tag.replace('<img ', f'<img srcset="{su} 600w, {u} 1200w" sizes="(max-width: 899px) 50vw, 600px" ', 1)
        return tag
    return _re.sub(r'<img [^>]*>', fix, html_s)

def _cover_v(html):
    """Guide covers get a version tag from their contents, so browsers and Facebook fetch a new cover
    after it changes. File names stay the same (11/16/2026)."""
    import re as _re
    def f(m):
        fp = SRC / "assets" / m.group(2)
        return m.group(1) + m.group(2) + ("?v=" + _hl.sha1(fp.read_bytes()).hexdigest()[:8] if fp.exists() else "")
    return _re.sub(r'(assets/)([a-z-]+-cover\.jpg)(?![?\w-])', f, html)

def layout(T, page, title, body, lang_switch, desc=None, alt=None):
    body = _cover_v(_img_opt(body))
    p = T["dir_prefix"]
    up = "../" if p else ""
    nav_links = ""
    drawer = ""
    for href, label in T["nav"]:
        cur = ' aria-current="page"' if href.endswith(page) and not href.startswith("..") else ""
        nav_links += f'<a href="{href}"{cur}>{esc(label)}</a>'
        drawer += f'<a href="{href}"{cur}>{esc(label)}</a>'
    search = ""
    fx = "../" if T["nav"][0][0].startswith("../") else ""
    foot_links = " · ".join(f'<a href="{fx}{h}">{esc(l)}</a>' for h, l in T["foot_links"]) + \
        f' · <a href="{BRAND["brokerage_site"]}" rel="noopener">{esc(T["search_label"])}</a>'
    lang = f'<a class="lang" href="{lang_switch}" lang="{T["other_lang"]}">{T["other_label"]}</a>'
    note = BRAND["brokerage_note"] if T["lang"] == "en" else BRAND["brokerage_note_es"]
    root = "https://" + SITE["domain"] + "/"
    canon = root + p + ("" if page == "index.html" else page)
    hreflang = ""
    if alt is not None:
        en_url = canon if T["lang"] == "en" else root + ("" if alt == "index.html" else alt)
        es_url = canon if T["lang"] == "es" else root + "es/" + ("" if alt == "index.html" else alt)
        hreflang = (f'\n<link rel="alternate" hreflang="en" href="{en_url}">'
                    f'\n<link rel="alternate" hreflang="es" href="{es_url}">'
                    f'\n<link rel="alternate" hreflang="x-default" href="{en_url}">')
    towns_links = " · ".join(f'<a href="{up}{k}.html">{esc(TOWNS[k]["name"])}</a>' for k in TOWN_PAGES)
    towns_label = "Selling your home in" if T["lang"] == "en" else "Vender su casa en"
    return f"""<!doctype html>
<html lang="{T['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc or T['hero_p'])}">{'<meta name="robots" content="noindex,nofollow">' if page in NOINDEX_PAGES else ''}
<meta property="og:type" content="website">
<meta property="og:site_name" content="J.R. Grimaldo, Real Estate Professional">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc or T['hero_p'])}">
<meta property="og:image" content="{('https://jrREsales.com/assets/' + OG_IMAGES[(T['lang'], page)] + '?v=' + _hl.sha1((SRC / 'assets' / OG_IMAGES[(T['lang'], page)]).read_bytes()).hexdigest()[:8]) if (T['lang'], page) in OG_IMAGES else ('https://' + SITE['domain'] + '/assets/share.jpg?v=' + _hl.sha1((SRC / 'assets' / 'share.jpg').read_bytes()).hexdigest()[:8])}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{canon}">
<link rel="canonical" href="{canon}">{hreflang}
<script type="application/ld+json">{AGENT_LD[T["lang"]]}</script>
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap">
<link rel="stylesheet" href="{up}assets/site.css?v={ASSET_V}">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
{ADDR_SCRUB}
{META_PIXEL}
{GOOGLE_TAG}
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{up if p else ''}{'index.html' if not p else 'index.html'}">{esc(SITE['agent'])}<small>{esc(BRAND['brokerage'])}</small></a>
    <nav class="menu" aria-label="Main">{nav_links}{search}{lang}</nav>
    <div class="topright"><a class="lang-m" href="{lang_switch}" lang="{T["other_lang"]}">{T["other_label"]}</a><button class="burger" aria-expanded="false" aria-controls="drawer">Menu</button></div>
  </div>
  <div class="drawer" id="drawer">{drawer}{search}</div>
</header>
<main>
{body}
</main>
<footer class="site">
  <div class="wrap">
    <div>
      <p class="merge">{esc(note)}</p>
      <p>{esc(SITE['agent'])}, {'Profesional de Bienes Raíces · Licencia de SC #95641' if T['lang'] == 'es' else 'Real Estate Professional · ' + esc(SITE['license'])}</p>
      <p>{esc(BRAND['brokerage'])} · {'Rick Markowski, Corredor a cargo (Broker-in-Charge)' if T['lang'] == 'es' else esc(BRAND['broker_in_charge'])}</p>
      <p>{esc(BRAND['office'])}</p>
    </div>
    <div>
      <ul class="f-contact">
        <li><a href="sms:{SITE['phone_tel']}">{'Envíe un texto al 864-381-2326. Es lo más rápido.' if T['lang'] == 'es' else 'Text 864-381-2326. Fastest way to reach me.'}</a></li>
        <li><a href="tel:{SITE['phone_tel']}">{'Llamar al' if T['lang'] == 'es' else 'Call'} {SITE['phone']}</a></li>
        <li><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
      </ul>
      <p class="f-links">{foot_links}</p>
      <p class="f-towns">{esc(towns_label)}:<br>{towns_links}</p>
      <p>{esc(T['footer_eho'])} © 2026 {esc(SITE['agent'])}. {esc(T['footer_rights'])} · <a href="{'privacy.html' if p in ('', 'es/') else '../privacy.html'}">{'Privacidad' if T['lang'] == 'es' else 'Privacy'}</a></p>
    </div>
    {footer_signup(T)}
  </div>
</footer>
<script src="{up}assets/site.js?v={ASSET_V}"></script>
</body>
</html>"""

def card(it, T):
    if "photo" in it and it["photo"] is None:
        phdiv = ""
    else:
        ph = f'<img src="{"../" if T["dir_prefix"] else ""}assets/{it["photo"]}" alt="{esc(it["address"])}">' if it.get("photo") else "Photo coming"
        ban = ""
        if it.get("off_market"):
            ban = ('<span class="offmk">' + ("Temporalmente fuera del mercado" if T["lang"] == "es" else "Temporarily off the market") + '</span>')
        phdiv = f'<div class="ph">{ph}{ban}</div>'
    es = T["lang"] == "es"
    role_t = it.get("role_es") if es and it.get("role_es") else it.get("role")
    line_t = it.get("line_es") if es and it.get("line_es") else it.get("line", "")
    price_t = it["price"]
    if es and price_t.startswith("Sold for "):
        price_t = "Vendida en " + price_t[len("Sold for "):]
    role = f'<p class="role">{esc(role_t)}</p>' if role_t else ""
    return f"""<article class="card">{phdiv}<div class="body">{role}
<p class="price">{esc(price_t)}</p><p class="addr-l">{esc(it['address'])}</p>
<p>{esc(line_t)}</p>{('<p class="mls">'+esc(it['mls'])+'</p>') if it.get('mls') else ''}
{('<a class="btn quiet" href="'+it['link']+'">'+esc(T['li_btn'])+'</a>') if it.get('link') else ''}{(' <a class="btn quiet" href="'+it['video']+'">'+('Ver el video' if T['lang']=='es' else 'Watch the video tour')+'</a>') if it.get('video') else ''}</div></article>"""

def _ridge_art():
    """Layered Blue Ridge silhouettes, back (hazy, light) to front (dark).
    Drawn from a fixed seed so every build looks the same."""
    import random, math
    rnd = random.Random(29356)  # Landrum ZIP
    W, H = 1440, 420
    layers = [  # (base height from top, roughness, color, opacity)
        (205, 95, "#c7d3dc", 1), (238, 90, "#a3b6c5", 1), (272, 80, "#7d97ab", 1),
        (306, 66, "#57748d", 1), (340, 50, "#395770", 1), (378, 28, "#243f54", 1)]
    def line(base, rough):
        # midpoint displacement for a natural ridge line
        pts = [base + rnd.uniform(-rough, rough * .3), base + rnd.uniform(-rough, rough * .3)]
        r = rough
        for _ in range(7):
            new = []
            for i in range(len(pts) - 1):
                new += [pts[i], (pts[i] + pts[i + 1]) / 2 + rnd.uniform(-r, r)]
            new.append(pts[-1]); pts = new; r *= .52
        n = len(pts) - 1
        return [(W * i / n, max(40, min(H, y))) for i, y in enumerate(pts)]
    out = []
    for base, rough, col, op in layers:
        pts = line(base, rough)
        d = "M0 %d " % H + " ".join("L%.0f %.0f" % (x, y) for x, y in pts) + " L%d %d Z" % (W, H)
        out.append(f'<path d="{d}" fill="{col}"/>')
    # soft foothill that hands off to the white page below
    out.append(f'<path d="M0 {H} L0 398 C360 380 720 410 1080 392 C1260 384 1380 396 {W} 390 L{W} {H} Z" fill="#ffffff"/>')
    return ('<svg class="ridges" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            + "".join(out) + "</svg>")
RIDGES_SVG = _ridge_art()

# Photo strip on the home page: J.R.'s own sold listings, from SOLD.
HOME_SOLD = ["248 Page Creek Blvd", "140 Belshire Dr", "420 Cloverdale Ln", "304 Talbert Trail"]

def page_home(T):
    up = "../" if T["dir_prefix"] else ""
    es = T["lang"] == "es"
    truths = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in T["truths"])
    bullets = "".join(f'<li>{esc(x)}</li>' for x in T["why_bullets"])
    def mini(it):
        street = it["address"].split(",")[0]; town = it["address"].split(",")[1].strip()
        tag = ("Temporalmente fuera del mercado" if es else "Temporarily off the market") if it.get("off_market") else ("En venta" if es else "For sale")
        return (f'<figure><div class="im"><img src="{up}assets/{it["photo"]}" alt="{esc(it["address"])}" loading="lazy">'
                f'<span class="tag{" off" if it.get("off_market") else ""}">{tag}</span></div>'
                f'<figcaption><b>{esc(it["price"])}</b>{esc(street)}, {esc(town)}</figcaption></figure>')
    minis = "".join(mini(x) for x in LISTINGS[:2] if x.get("photo"))
    cards = "".join(card(x, T) for x in LISTINGS[:2]) if LISTINGS else f'<div class="empty"><p>{esc(EN["li_empty"] if T["lang"]=="en" else "Por ahora no tengo propiedades en venta. Las nuevas aparecen aquí primero.")}</p></div>'
    listings_href = "listings.html"
    figs = ""
    for it in SOLD:
        street = it["address"].split(",")[0]
        if street not in HOME_SOLD or not it.get("photo"): continue
        town = it["address"].split(",")[1].strip()
        price = it["price"].replace("Sold for ", "")
        figs += (f'<figure><div class="im"><img src="{up}assets/{it["photo"]}" alt="{esc(it["address"])}" loading="lazy">'
                 f'<span class="tag">{"Vendida" if es else "Sold"}</span></div>'
                 f'<figcaption><b>{esc(price)}</b>{esc(street)}, {esc(town)}</figcaption></figure>')
    g_alt = GUIDE_ES["title"] if es else "Selling Your Home, Step by Step"
    covers = (f'<a class="guide" href="sellers-guide.html"><img src="{up}{GUIDE_ES["cover"] if es else GUIDE["cover"]}" alt="{esc(g_alt)}" loading="lazy"></a>'
              + "".join(f'<a href="{b["slug"]}.html"><img src="{up}assets/{b["photo"]}" alt="{esc(b["title"])}" loading="lazy"></a>' for b in BOOKS))
    town_btns = "".join(f'<a href="{up}{k}.html">{esc(TOWNS[k]["name"])}</a>' for k in TOWN_PAGES)
    if es:
        towns_band = (f'<section class="towns-band"><div class="wrap"><h2>Ayudo a vendedores en todo el Upstate</h2>'
                      f'<p>Desde Landrum hasta Simpsonville, usted trabaja directamente conmigo de principio a fin. Toque un pueblo para saber más sobre cómo vender su casa allí.</p>'
                      f'<div class="town-btns">{town_btns}</div>'
                      f'<p class="note">Las páginas de los pueblos están en inglés.</p></div></section>')
    else:
        towns_band = (f'<section class="towns-band"><div class="wrap"><h2>I help sellers all across the Upstate</h2>'
                      f'<p>From Landrum to Simpsonville, you work directly with me from start to finish. Tap a town to learn more about selling your home there.</p>'
                      f'<div class="town-btns">{town_btns}</div></div></section>')
    # Order (J.R., 11/29/2026): hero + proof line, three reviews, free guides, recently sold,
    # quality over quantity, towns, then the rest. The video goes third once J.R. records it.
    # "Not a computer guess." stands out in gold bold (J.R., 11/30/2026: "I think it's important").
    hero_p = esc(T["hero_p"])
    for k in ("Not a computer guess.", "No es un cálculo de computadora."):
        hero_p = hero_p.replace(esc(k), f'<strong class="hero-hl">{esc(k)}</strong>')
    proof = T["proof"].format(n=len(SOLD) + len(SOLD_MORE), r=REPEAT_FAMILIES, g=GOOGLE_RATING)
    revs = "".join(f'<blockquote><p>“{esc(e if es else en)}”</p><footer>{esc(nm)}</footer></blockquote>'
                   for nm, en, e in HOME_REVIEWS)
    return f"""
<section class="hero"><div class="wrap"><div class="hero-grid"><div>
  <div class="hero-me-m"><img src="{up}assets/jr-headshot-400.jpg" alt="" width="64" height="64"><div><b>{esc(T['hero_who'])}</b>{esc(T['hero_where'])}</div></div>
  <h1>{esc(T['hero_h1'])}</h1>
  <p>{hero_p}</p>
  <form class="addr" id="hero-addr" data-to="home-value.html">
    <label class="visually-hidden" style="position:absolute;left:-9999px" for="hero-input">{esc(T['hero_addr'])}</label>
    <input id="hero-input" type="text" placeholder="{esc(T['hero_addr'])}" autocomplete="street-address">
    <button class="btn" type="submit">{esc(T['hero_btn'])}</button>
  </form>
  <p class="hero-guide"><a class="btn btn-text" href="sellers-guide.html">{esc(T['hero_guide_btn'])}</a></p>
  <p class="hero-call"><a class="btn btn-text" href="sms:{SITE['phone_tel']}">{esc(T['text_btn'])}</a><span>{esc(T['text_fast'])}</span></p></div>
  <div class="hero-me"><img src="{up}assets/jr-headshot-600.jpg" alt="{esc(SITE['agent'])}" width="280" height="280"><b>{esc(T['hero_who'])}</b><span>{esc(T['hero_where'])}</span></div>
</div>
<p class="proof">{esc(proof)}</p>
<div class="truths hero-truths">{truths}</div></div></section>
<section class="alt quote-band reviews3"><div class="wrap"><h2>{esc(T['rev_h2'])}</h2><div class="q3">{revs}</div>
<p><a class="btn quiet" href="reviews.html">{esc(T['rev_more'])}</a></p></div></section>
<section class="books-band"><div class="wrap">
  <div><h2>{esc(T['hm_books_h2'])}</h2><p>{esc(T['hm_books_p'])}</p><a class="btn" href="free-books.html">{esc(T['hm_books_btn'])}</a></div>
  <div class="books-row">{covers}</div>
</div></section>
<section><div class="wrap"><h2>{esc(T['hm_sold_h2'])}</h2><p>{esc(T['hm_sold_p'])}</p>
<div class="sold-strip">{figs}</div>
<p style="margin-top:22px"><a class="btn quiet" href="sold.html">{esc(T['hm_sold_btn'])}</a></p></div></section>
<section class="alt"><div class="wrap why-one">
  <h2>{esc(T['why_h2'])}</h2><p>{esc(T['why_p'])}</p><ul class="plain">{bullets}</ul>
  <a class="btn quiet" href="about.html">{esc(T['why_btn'])}</a>
</div></section>
{towns_band}
<section><div class="wrap"><h2>{esc(T['listings_h2'])}</h2>{('<div class="sold-strip mini">' + minis + '</div>') if minis else ('<div class="cards">' + cards + '</div>')}
<p style="margin-top:22px"><a class="btn quiet" href="{listings_href}">{esc(T['listings_btn'])}</a></p></div></section>
<section class="alt"><div class="wrap"><h2>{esc(T['cta_h2'])}</h2><p>{esc(T['cta_p'])}</p>
<a class="btn btn-text dark" href="sms:{SITE['phone_tel']}">{esc(T['cta_btn'])}</a></div></section>"""

def page_home_value(T):
    F = T["hv_fields"]
    # Layout review 11/13/2026: four boxes first; the 8 optional ones stay, behind one line.
    more_lbl = "Agregar detalles de su casa (opcional)" if T["lang"] == "es" else "Add details about your home (optional)"
    fields = (
        '<div class="two">' + field("name", F["name"], req=True) + field("email", F["email"], "email", req=True) + '</div>'
        + field("address", F["address"], req=True, fid="addr-field")
        + field("city", F["city"], req=True)
        + f'<details class="more-boxes"><summary>{esc(more_lbl)}</summary>'
        + field("phone", F["phone"], "tel")
        + field("zip", F["zip"])
        + '<div class="three">' + field("bedrooms", F["beds"]) + field("bathrooms", F["baths"]) + field("square_feet", F["sqft"]) + '</div>'
        + field("year_built", F["year"])
        + field("updates", F["updates"], textarea=True)
        + field("timing", F["timing"], opts=F["timing_opts"])
        + '</details>'
        + f'<p class="fine">{esc(F["fine"])}</p>'
    )
    subj = "Home valuation request from " + SITE["domain"] if T["lang"] == "en" else "Solicitud de valuación desde " + SITE["domain"]
    form = mail_form(T, T["lang"], subj, fields, F["submit"], "hv-form")
    steps = "".join(f'<li>{esc(x)}</li>' for x in T["hv_after"])
    up = "../" if T["dir_prefix"] else ""
    me = "Preparada por mí, J.R. Grimaldo" if T["lang"] == "es" else "Prepared by me, J.R. Grimaldo"
    return f"""
<section><div class="wrap hv-grid"><div>
<div class="me-head"><img src="{up}assets/jr-headshot-400.jpg" alt="" width="72" height="72"><div><h1>{esc(T['hv_h1'])}</h1><p class="me-by">{esc(me)}</p></div></div>
<p>{esc(T['hv_p'])}</p>{form}</div>
<aside class="hv-side"><h2>{esc(T['hv_after_h2'])}</h2><ol class="steps">{steps}</ol>
<p class="fine hv-law">{T['hv_law']}</p>
<div class="note"><p style="margin:0">{esc(T['hv_note'])}</p></div></aside></div></section>"""

def _book_form(T, checked_key=None):
    F = T["bk_fields"]
    up = "../" if T["dir_prefix"] else ""
    es = T["lang"] == "es"
    picks = "".join(
        f'<label class="book"><img src="{up}assets/{b["photo"]}" alt="{esc(b["title"])}" width="396" height="601">'
        f'<div><b><input type="checkbox" name="books" value="{esc(b["key"])}"{" checked" if b["key"] == checked_key else ""}>{esc(b["title"])}</b>'
        f'<span>{esc(b["line_es"] if es else b["line"])}</span></div></label>' for b in BOOKS)
    fields = (
        f'<p class="fine" style="font-size:1.02rem;color:var(--ink)">{esc(T["bk_pick"])}</p>'
        f'<div class="books">{picks}</div>'
        + '<div class="two">' + field("name", F["name"], req=True) + field("email", F["email"], "email", req=True) + '</div>'
        + field("phone", F["phone"], "tel")
        + field("street", F["street"], req=True)
        + '<div class="three">' + field("city", F["city"], req=True)
        + f'<label>{esc(F["state"])}<input type="text" name="state" value="SC" required></label>'
        + field("zip", F["zip"], req=True) + '</div>'
        + f'<p class="fine">{esc(F["fine"])}</p>'
    )
    subj = "Free book request from " + SITE["domain"] if not es else "Solicitud de libro gratis desde " + SITE["domain"]
    form = mail_form(T, T["lang"], subj, fields, F["submit"], "bk-form", ok=F["ok"])
    return form.replace('<form ', f'<form data-need="{esc(F["need"])}" ', 1)

def page_books(T):
    """Overview: the three books, each linking to its own page."""
    up = "../" if T["dir_prefix"] else ""
    es = T["lang"] == "es"
    guide = (f'<a href="sellers-guide.html"><img src="{up}{GUIDE_ES["cover"] if es else GUIDE["cover"]}" alt="" width="400" height="518">'
             f'<b>{esc(GUIDE_ES["title"] if es else "Selling Your Home, Step by Step")}</b>'
             f'<span>{esc("Una guía de 8 páginas para vender su casa, desde prepararla hasta el día del cierre. En español. Se abre enseguida, sin dar su correo." if es else "My 8-page guide to selling your home, from getting ready to closing day. Opens right away, no email needed.")}</span>'
             f'<span class="go btn quiet">{esc("Obtener esta guía" if es else "Get this guide")}</span></a>')
    fsbo = (f'<a href="{"fsbo-guide.html" if es else up + "fsbo-guide-info.html"}"><img src="{up}{FSBO_GUIDE_ES["cover"] if es else FSBO_GUIDE["cover"]}" alt="" width="400" height="518">'
            f'<b>{esc(FSBO_GUIDE_ES["title"] if es else "Selling Your Home on Your Own, Step by Step")}</b>'
            f'<span>{esc("Para dueños que venden su casa por su cuenta. Una guía gratis de 8 páginas, en español, con el formulario de divulgación de Carolina del Sur. Se abre enseguida, sin dar su correo." if es else "For owners selling their home on their own. A free 8-page guide, plus the South Carolina disclosure form. Opens right away, no email needed.")}</span>'
            f'<span class="go btn quiet">{esc("Obtener esta guía" if es else "Get this guide")}</span></a>')
    LG = LAND_GUIDE_ES if es else LAND_GUIDE
    land = (f'<a href="land-guide.html"><img src="{up}{LG["cover"]}" alt="" width="400" height="518">'
            f'<b>{esc(LG["title"])}</b>'
            f'<span>{esc("Para dueños de terrenos: lo que revisan los compradores, qué papeles juntar, cómo se pone el precio y a quién llamar. En español. Se abre enseguida, sin dar su correo." if es else "For landowners: what buyers check, what papers to gather, how land is priced, and who to call. Opens right away, no email needed.")}</span>'
            f'<span class="go btn quiet">{esc("Obtener esta guía" if es else "Get this guide")}</span></a>')
    shelf = guide + fsbo + land + "".join(
        f'<a href="{b["slug"]}.html"><img src="{up}assets/{b["photo"]}" alt="" width="396" height="601">'
        f'<b>{esc(b["title"])}</b><span>{esc(b["line_es"] if es else b["line"])}</span>'
        f'<span class="go btn quiet">{esc("Obtener este libro" if es else "Get this book")}</span></a>' for b in BOOKS)
    return f"""
<section><div class="wrap"><h1>{esc(T['bk_h1'])}</h1><p>{esc(T['bk_p_over'])}</p>
<div class="shelf">{shelf}</div></div></section>"""

def page_all_guides():
    """jrREsales.com/guides: every free guide on one page, one tap each, for scan codes. No books, no Buyer's Guide."""
    def row(G, gid, line, btn, lang=""):
        return (f'<div class="grow"{lang}><a href="{G["pdf"]}" target="_blank" rel="noopener" class="gopen" data-guide="{gid}" tabindex="-1" aria-hidden="true">'
                f'<img src="{G["cover"]}" alt="" width="400" height="518"></a><div><h3>{esc(G["title"])}</h3><p>{esc(line)}</p>{open_btn(G["pdf"], btn, gid, big=False)}</div></div>')
    en, es, eb = "Open the guide now", "Abrir la guía ahora", ' lang="es"'
    return f"""
<section class="gall"><div class="wrap"><div class="me-head"><img src="assets/jr-headshot-400.jpg" alt="" width="72" height="72"><div><h1>Free guides</h1><p class="me-by">J.R. Grimaldo, Landrum, SC</p></div></div>
<p>Tap a guide and it opens right away. No email needed. I wrote them to help educate home sellers. When you know what's coming, you make better decisions.</p>
{row(GUIDE, "sellers-guide", "Selling your home, from getting ready to closing day. 8 pages.", en)}
{row(LAND_GUIDE, "land-guide", "For landowners: what buyers check, papers to gather, price, and who to call. 7 pages.", en)}
{row(FSBO_GUIDE, "fsbo-guide", "For owners selling their home on their own. 8 pages.", en)}
<h2 lang="es" class="ges">En español</h2>
{row(GUIDE_ES, "sellers-guide-es", "Para vender su casa, desde prepararla hasta el día del cierre. 8 páginas.", es, eb)}
{row(LAND_GUIDE_ES, "land-guide-es", "Para dueños de terrenos: lo que revisan los compradores, papeles, precio y a quién llamar. 7 páginas.", es, eb)}
{row(FSBO_GUIDE_ES, "fsbo-guide-es", "Para dueños que venden su casa por su cuenta. 8 páginas.", es, eb)}
</div></section>
<section class="alt"><div class="wrap"><h2>Questions?</h2><p>Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.</p></div></section>"""

def page_book(T, b):
    """One book: what's in it, then the request form with this book pre-checked."""
    up = "../" if T["dir_prefix"] else ""
    es = T["lang"] == "es"
    about = "".join(f"<p>{esc(x)}</p>" for x in (b["about_es"] if es else b["about"]))
    steps = "".join(f'<li>{esc(x)}</li>' for x in T["bk_after"])
    return f"""
<section><div class="wrap"><p class="fine"><a href="free-books.html">&larr; {esc(T['bk_back'])}</a></p>
<div class="bookhero"><img src="{up}assets/{b["photo"]}" alt="{esc(b["title"])}" width="396" height="601">
<div><h1>{esc(T['bk_h1_one'].format(title=b['title']))}</h1>{about}
<p><a class="btn" href="#request">{esc(T['bk_req_h2'])}</a></p></div></div></div></section>
<section class="alt" id="request"><div class="wrap"><h2>{esc(T['bk_req_h2'])}</h2><p>{esc(T['bk_req_p'])}</p>{_book_form(T, b["key"])}</div></section>
<section><div class="wrap"><h2>{esc(T['bk_after_h2'])}</h2><ol class="steps">{steps}</ol></div></section>"""

# Monthly newsletter, "Front Porch Notes with J.R." Each issue has its own page
# under /newsletter/ (issue-1.html, issue-2.html, ...), newest first in this list.
# The email shows short teasers; its "Read more" links jump to #towns, #story
# and #tip on the issue page. Issues are in English; the Spanish archive links to them.
# Texts come from the project docs (Newsletter_Issue1_Towns.md, Newsletter_Issue1_Story.md,
# Newsletter_Seller_Tips.md), approved by J.R. Never publish the "Real facts" notes.

# Issue 1 town table: Greenville MLS and Spartanburg MLS combined (Paragon), pulled 10/29/2026.
# Same search both years: single-family, sold, $150,000-$800,000, closing date Aug 1 - Oct 28.
# A home listed in both systems is counted once. Details: project doc Newsletter_Issue1_Towns.md.
# J.R. 10/29: show last year's home count in words, not a percent change (a "-30%" next to a
# town reads like a loss in value). Price change stays.
# (town, sold 2025, sold 2026, typical price 2025, typical price 2026)
ISSUE1_TOWNS = [
    ("Landrum & Campobello", 50, 66, 333300, 364900),
    ("Inman", 150, 160, 312505, 299000),
    ("Boiling Springs", 141, 121, 297500, 306000),
    ("Greer", 233, 220, 395000, 400000),
    ("Lyman", 74, 72, 310945, 335000),
    ("Duncan", 32, 48, 377500, 334500),
    ("Wellford", 71, 50, 290000, 289450),
    ("Travelers Rest", 83, 83, 462500, 519000),
    ("Taylors", 142, 102, 326000, 339000),
]
ISSUE1_ALL = ("All 10 towns", 976, 922, 334175, 344350)

def _pct(a, b):
    v = round((b - a) / a * 100)
    return ("+" if v > 0 else "") + str(v) + "%" if v else "0%"

def page_issue1():
    def row(r, cls=""):
        t, s25, s26, p25, p26 = r
        return (f'<tr{cls}><th scope="row">{esc(t)}</th><td>{s26}</td><td>{s25}</td>'
                f'<td>${p25:,}</td><td>${p26:,}</td><td>{_pct(p25, p26)}</td></tr>')
    rows = "".join(row(r) for r in ISSUE1_TOWNS) + row(ISSUE1_ALL, ' class="tot"')
    def box(r, cls=""):
        t, s25, s26, p25, p26 = r
        return (f'<li{cls}><b>{esc(t)}</b><span>Homes sold: {s26} ({s25} the same time last year)</span>'
                f'<span>Typical price: ${p25:,} → ${p26:,} ({_pct(p25, p26)})</span></li>')
    boxes = "".join(box(r) for r in ISSUE1_TOWNS) + box(ISSUE1_ALL, ' class="tot"')
    return f"""
<section class="nl-head"><div class="wrap">
<p class="fine"><a href="../newsletter.html">&larr; All newsletters</a></p>
<p class="nl-kicker">Front Porch Notes with J.R. · Issue 1 · November 2026</p>
<h1>Front Porch Notes with J.R.</h1>
<p>News about homes in our part of the Upstate, once a month. Jump to: <a href="#towns">This month in our towns</a> · <a href="#story">One home, one story</a> · <a href="#tip">Seller tip</a></p>
</div></section>

<section id="towns"><div class="wrap nl-body">
<h2>This month in our towns</h2>
<h3>Are home sales up or down around here?</h3>
<p>922 homes sold across our towns from August 1 through October 28. Last year at the same time, 976 sold.</p>
<p>The typical price rose about 3%, to $344,350. And most homes still sold in about a month.</p>
<p>Here's how your town compares.</p>
</div><div class="wrap"><div class="tbl-wrap"><table class="nl-table">
<caption>Homes sold August 1 to October 28, 2026, compared with the same time in 2025</caption>
<thead><tr><th scope="col">Town</th><th scope="col">Homes sold 2026</th><th scope="col">Same time 2025</th>
<th scope="col">Typical price 2025</th><th scope="col">Typical price 2026</th><th scope="col">Price change</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<ul class="nl-boxes"><li class="cap">August 1 to October 28, 2026 compared with 2025</li>{boxes}</ul></div>
<div class="wrap nl-body">
<p class="fine">In smaller towns (Landrum &amp; Campobello, Duncan, Wellford, Lyman), a few sales can swing the typical price a lot from one year to the next. It depends on which homes happened to sell.</p>
<p class="fine">Where the numbers come from: the Greenville MLS and the Spartanburg MLS together, with each home counted once. Single-family homes sold from August 1 to October 28 of each year, priced from $150,000 to $800,000. "Typical price" is the middle price: half the homes sold for more, half for less.</p>
</div></section>

<section class="alt" id="story"><div class="wrap nl-body">
<h2>One home, one story</h2>
<h3>The house with the wrong kind of deed</h3>
<p>A seller in Travelers Rest called me about selling his home. I'll call him Joe. That's not his real name.</p>
<p>Joe had bought the house at a tax sale. That's when the county sells a property because the taxes weren't paid. But the deed you get from a tax sale isn't the kind most buyers can close on.</p>
<p>Before Joe could sell, an attorney had to make sure nobody else had any claim to the property. That's a legal process of its own, and it takes time.</p>
<p>We talked about this before we ever listed. So we got the attorney started right away.</p>
<p>The title work took longer than anyone expected. Our first buyer couldn't wait. The closing date moved again and again, and in the end that contract ended. We kept going.</p>
<p>Our second buyer had a deadline of his own. He was doing a 1031 exchange. That's a tax rule for people selling an investment property: they must buy the next one by a set date. By then, the title work was almost finished. The buyer agreed to close on time, and the attorney finished the work shortly after. Today the new owner has the right kind of deed.</p>
<p>That same month, I helped Joe buy his next home.</p>
<p>Joe and I still work together.</p>
<p><b>The lesson for sellers:</b> if anything about how you got your home is unusual, talk to an agent before you list. Problems with the deed can be fixed, but they take time. It's much easier to start early than to explain a delay to a buyer who's waiting.</p>
<p>Have a question like that about your own home? Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me.</p>
</div></section>

<section id="tip"><div class="wrap nl-body">
<h2>Seller tip</h2>
<h3>Fix it, or leave it?</h3>
<p>Sellers ask me this all the time. My answer has three parts.</p>
<p><b>Fix what's broken.</b> Roof leaks, plumbing problems, anything structural, anything clearly wrong. A buyer's inspection will find these, and you'll likely have to fix them before closing anyway. Fixing them first means fewer surprises, and buyers feel better about the home.</p>
<p><b>Clean everything.</b> A deep clean, carpet cleaning where it's needed, and clearing clutter. It costs little, and the home looks its best in photos and showings.</p>
<p><b>Hold off on updates that are a matter of taste.</b> Paint colors, new carpet, new flooring. You might paint the rooms when your buyer would rather have new carpet. You might pick yellow when your buyer loves blue. Wait and see what your buyer actually wants.</p>
<p>If a buyer asks for one of those updates, we can handle it in the deal. Usually that's a credit toward the buyer's closing costs, or a lower price, so the buyer can make the change their own way. If the buyer has a mortgage, the lender sets limits on credits, and I'll walk you through them.</p>
<p>That way, you spend money only where it matters.</p>
<p>Not sure which list something in your home belongs on? Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me.</p>
</div></section>

<section id="rates"><div class="wrap nl-body">
<h2>Rates this week</h2>
<p>The national average 30-year fixed mortgage rate was <b>7.18%</b> for the week of November 5, 2026. That's down from 7.24% the week before. (Source: Freddie Mac.)</p>
<p>Your rate depends on you. A lender can tell you yours.</p>
</div></section>

<section class="alt"><div class="wrap">
<h2>What's your home worth today?</h2>
<p>Tell me the address. I'll look at your home and the recent sales around it, and send you a written valuation within one business day. I prepare each one myself. It's not an automatic estimate. Free, no obligation.</p>
<p><a class="btn" href="../home-value.html">What's your home worth today?</a></p>
<p class="nl-sign">“Principles Before Profits” · J.R. Grimaldo, Real Estate Professional · SC License #95641 · {esc(BRAND['brokerage'])} · {esc(BRAND['office'])} · Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. · <a href="mailto:{SITE['email']}">jr@jrREsales.com</a> · <a href="../index.html">jrREsales.com</a> · Hablo español.</p>
<p class="fine">Got this from a friend? <a href="../newsletter.html">Sign up to get Front Porch Notes by email.</a></p>
</div></section>"""

# Issue 2 (December 2026), web copy of the email J.R. approved and sent 12/3/2026. Left out on the web (J.R., 12/18/2026):
# the lender's name and contact details (no lender names on the site) and the "what should I cover in January" question.
# Numbers: project doc Newsletter_Issue2_Towns.md. (town, sold 2025, sold 2026, typical price 2025, typical price 2026)
ISSUE2_TOWNS = [
    ("Landrum & Campobello", 53, 63, 351700, 367500),
    ("Inman", 157, 162, 315000, 299500),
    ("Boiling Springs", 115, 106, 292000, 302500),
    ("Greer", 214, 198, 384950, 395000),
    ("Lyman", 75, 65, 304900, 344900),
    ("Duncan", 31, 43, 350000, 330000),
    ("Wellford", 65, 49, 289900, 284900),
    ("Travelers Rest", 81, 70, 476900, 499950),
    ("Taylors", 140, 98, 325500, 349250),
]
ISSUE2_ALL = ("All 10 towns", 931, 854, 329500, 342250)

def page_issue2():
    def row(r, cls=""):
        t, s25, s26, p25, p26 = r
        return (f'<tr{cls}><th scope="row">{esc(t)}</th><td>{s26}</td><td>{s25}</td><td>${p26:,}</td></tr>')
    rows = "".join(row(r) for r in ISSUE2_TOWNS) + row(ISSUE2_ALL, ' class="tot"')
    def box(r, cls=""):
        t, s25, s26, p25, p26 = r
        return (f'<li{cls}><b>{esc(t)}</b><span>Homes sold: {s26} ({s25} the same time last year)</span>'
                f'<span>Typical price: ${p26:,}</span></li>')
    boxes = "".join(box(r) for r in ISSUE2_TOWNS) + box(ISSUE2_ALL, ' class="tot"')
    return f"""
<section class="nl-head"><div class="wrap">
<p class="fine"><a href="../newsletter.html">&larr; All newsletters</a></p>
<p class="nl-kicker">Front Porch Notes with J.R. · Issue 2 · December 2026</p>
<h1>Front Porch Notes with J.R.</h1>
<p>How much homes in our towns sold for this fall, one story from my own work, and a tip if you're thinking about selling this winter. Jump to: <a href="#towns">This month in our towns</a> · <a href="#story">One home, one story</a> · <a href="#tip">Seller tip</a></p>
</div></section>

<section id="towns"><div class="wrap nl-body">
<h2>This month in our towns</h2>
<h3>Fewer sales this fall, but prices held up</h3>
<p>From September through November, 854 homes sold in our ten towns. At the same time last year, 931 sold.</p>
<p>The typical home sold for $342,250. Last year it was $329,500. So prices went up a little, even with fewer sales.</p>
</div><div class="wrap"><div class="tbl-wrap"><table class="nl-table">
<caption>Homes sold September 1 to November 29, 2026, compared with the same time in 2025</caption>
<thead><tr><th scope="col">Town</th><th scope="col">Homes sold 2026</th><th scope="col">Same time 2025</th><th scope="col">Typical price 2026</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<ul class="nl-boxes"><li class="cap">September 1 to November 29, 2026</li>{boxes}</ul></div>
<div class="wrap nl-body">
<p class="fine">Source: Greenville and Spartanburg MLS. Single-family homes, $150,000 to $800,000, sold September 1 to November 29, 2026. "Typical price" is the middle sale: half sold for more, half for less. Landrum &amp; Campobello includes Gowensville.</p>
<p>Want to know what this means for your street? Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a> and I'll pull the recent sales near you. It's free.</p>
</div></section>

<section class="alt" id="story"><div class="wrap nl-body">
<h2>One home, one story</h2>
<h3>One family, four homes</h3>
<p>One family first bought a home with me in 2018. Since then, they've come back three more times.</p>
<p>Each time, I sold the home they had and helped them buy the next one. Twice, we closed on the sale and the purchase on the same day.</p>
<p>The part I'm proudest of isn't the sales. It's that they keep coming back. Selling and buying in the area? Ask me how I can save you real money.</p>
<p><a href="../sold.html">See the homes I've sold</a></p>
</div></section>

<section id="tip"><div class="wrap nl-body">
<h2>Seller tip</h2>
<h3>Selling in December? Let the light in.</h3>
<p>It's dark by suppertime now, and lots of showings happen after work. A few cheap things help buyers see your home at its best:</p>
<p>Turn on the porch light and every lamp inside. In the daytime, open the curtains. Clear the leaves from the walk. Warm the house up before buyers arrive. Then step out for a while, so they can look around freely.</p>
<p>If life says it's time to move, the season shouldn't stop you. My free Seller's Guide walks through the whole sale, from getting ready to closing day. It opens right away, free. No email needed.</p>
<p><a href="../sellers-guide.html">Open the free Seller's Guide</a></p>
</div></section>

<section id="rates"><div class="wrap nl-body">
<h2>Rates this week</h2>
<p>The national average 30-year fixed mortgage rate was <b>7.21%</b> for the week of November 25, 2026. That's down from 7.28% the week before. (Source: Freddie Mac.)</p>
<p>Your rate depends on you. A lender can tell you yours.</p>
</div></section>

<section class="alt"><div class="wrap">
<h2>What's your home worth today?</h2>
<p>Send me your address. Within one business day I'll prepare a written valuation. I look at your home and the recent sales around it. I prepare each one myself. It's not an automatic estimate. Free, with no obligation.</p>
<p><a class="btn" href="../home-value.html">Get my free valuation</a></p>
<p class="nl-sign">“Principles Before Profits” · J.R. Grimaldo, Real Estate Professional · SC License #95641 · {esc(BRAND['brokerage'])} · {esc(BRAND['office'])} · Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. · <a href="mailto:{SITE['email']}">jr@jrREsales.com</a> · <a href="../index.html">jrREsales.com</a> · Hablo español.</p>
<p class="fine">Got this from a friend? <a href="../newsletter.html">Sign up to get Front Porch Notes by email.</a></p>
</div></section>"""

import nl_issue3 as NL3

def page_issue3(es=False):
    """Issue 3, first one in both languages. All the words live in nl_issue3.py. Links are written as if from es/ (Spanish) or newsletter/ (English)."""
    c = NL3.C["es" if es else "en"]
    up = "" if es else "../"
    ps = lambda xs: "".join(f"<p>{x}</p>" for x in xs)
    n, d = NL3.n, NL3.d
    h = c["th"]
    names = [(t, NL3.NUM[t]) for t in NL3.TOWNS] + [(c["all"], NL3.ALL)]
    yr = ("Mismas fechas de 2025", "Se vendieron: {} ({} en las mismas fechas del año pasado)", "Del 1 de octubre al 31 de diciembre de 2026") if es else ("Same time 2025", "Homes sold: {} ({} the same time last year)", "October 1 to December 31, 2026")
    tot = lambda t: ' class="tot"' if t == c["all"] else ""
    rows = "".join(f'<tr{tot(t)}><th scope="row">{esc(t)}</th><td>{n(x and x[1])}</td><td>{n(x and x[0])}</td><td>{d(x and x[2])}</td></tr>' for t, x in names)
    boxes = "".join(f'<li{tot(t)}><b>{esc(t)}</b><span>{yr[1].format(n(x and x[1]), n(x and x[0]))}</span><span>{h[3]}: {d(x and x[2])}</span></li>' for t, x in names)
    if es:
        back, jump, val, valp, btn = "Todos los boletines", "Vaya a", "¿Cuánto vale su casa hoy?", "Deme la dirección. En un día hábil le preparo una valuación por escrito. Reviso su casa y las ventas recientes a su alrededor. Yo mismo preparo cada valuación. No es un cálculo automático. Gratis y sin compromiso.", "Quiero saber el valor de mi casa"
        sign = f"“Principios Antes De Ganancias” · José “J.R.” Grimaldo, Profesional de Bienes Raíces · Licencia de SC #95641 · {esc(BRAND['brokerage'])} · {esc(BRAND['office'])} · Envíeme un texto al <a href=\"sms:{SITE['phone_tel']}\">{SITE['phone']}</a>. Es la forma más rápida de comunicarse conmigo."
        friend = f'¿Se lo mandó un amigo? <a href="newsletter.html">Inscríbase para recibir {esc(NL3.NAME_ES)} con José por correo.</a>'
        title = f"{NL3.NAME_ES} {c['by']}"
    else:
        back, jump, val, valp, btn = "All newsletters", "Jump to", "What's your home worth today?", "Send me your address. Within one business day I'll prepare a written valuation. I look at your home and the recent sales around it. I prepare each one myself. It's not an automatic estimate. Free, with no obligation.", "Get my free valuation"
        sign = f"“Principles Before Profits” · J.R. Grimaldo, Real Estate Professional · SC License #95641 · {esc(BRAND['brokerage'])} · {esc(BRAND['office'])} · Text me at <a href=\"sms:{SITE['phone_tel']}\">{SITE['phone']}</a>. It's the fastest way to reach me. · Hablo español."
        friend = 'Got this from a friend? <a href="../newsletter.html">Sign up to get Front Porch Notes by email.</a>'
        title = "Front Porch Notes with J.R."
    cap = lambda k: k[0] + k[1:].lower()
    glinks = "".join(f'<p><a href="{up}{u.split("?")[0].replace("es/", "", 1)}">{t}</a></p>' for u, t in c["g_links"])
    return f"""
<section class="nl-head"><div class="wrap">
<p class="fine"><a href="{up}newsletter.html">&larr; {back}</a></p>
<p class="nl-kicker">{title} · {c["bar"]}</p>
<h1>{title}</h1>
<p>{jump}: <a href="#towns">{cap(c["k_towns"])}</a> · <a href="#guides">{cap(c["k_guides"].split(",")[0])}</a> · <a href="#tip">{cap(c["k_tip"])}</a></p>
</div></section>
<section id="towns"><div class="wrap nl-body"><h2>{cap(c["k_towns"])}</h2><h3>{c["h_towns"]}</h3>{ps(c["towns"][:2])}</div>
<div class="wrap"><div class="tbl-wrap"><table class="nl-table"><caption>{yr[2]}</caption>
<thead><tr><th scope="col">{h[0]}</th><th scope="col">{h[1]} 2026</th><th scope="col">{yr[0]}</th><th scope="col">{h[3]} 2026</th></tr></thead><tbody>{rows}</tbody></table></div>
<ul class="nl-boxes"><li class="cap">{yr[2]}</li>{boxes}</ul></div>
<div class="wrap nl-body"><p class="fine">{c["src"].replace(" Last year&rsquo;s number is in parentheses.", "").replace(" Entre paréntesis, las del año pasado.", "")}</p><p>{c["towns"][2]}</p></div></section>
<section class="alt" id="guides"><div class="wrap nl-body"><h2>{cap(c["k_guides"].split(",")[0])}</h2><h3>{c["h_guides"]}</h3>{ps(c["guides"])}{glinks}</div></section>
<section id="tip"><div class="wrap nl-body"><h2>{cap(c["k_tip"])}</h2><h3>{c["h_tip"]}</h3>{ps(c["tip"] + c["tip_more"])}</div></section>
<section id="rates"><div class="wrap nl-body"><h2>{cap(c["k_rates"])}</h2><p>{c["rate"]}</p><p>{c["rate2"]}</p></div></section>
<section class="alt"><div class="wrap"><h2>{val}</h2><p>{valp}</p><p><a class="btn" href="{up}home-value.html">{btn}</a></p>
<p class="nl-sign">{sign}</p><p class="fine">{friend}</p></div></section>"""

NEWSLETTERS = [
    {"path": "newsletter/issue-3.html", "date": "January 2027", "title": "Front Porch Notes, Issue 3", "es": "es/newsletter/issue-3.html",
     "summary": "How much homes in our towns sold for at the end of the year. Plus how your asking price gets decided, and all my free guides in one place.",
     "date_es": "Enero de 2027", "title_es": NL3.NAME_ES + " con José",
     "summary_es": "En cuánto se vendieron las casas en nuestros pueblos al final del año. Además, cómo se decide el precio de su casa, y mis guías gratis.",
     "builder": page_issue3},
    {"path": "newsletter/issue-2.html", "date": "December 2026",
     "title": "Front Porch Notes, Issue 2",
     "summary": "How much homes in our towns sold for this fall. Plus one family and four homes, and a tip for selling in December.",
     "builder": page_issue2},
    {"path": "newsletter/issue-1.html", "date": "November 2026",
     "title": "Front Porch Notes, Issue 1",
     "summary": "Are home sales up or down in our towns? Plus the house with the wrong kind of deed, and when to fix it or leave it before you sell.",
     "builder": page_issue1},
]

def page_newsletter(T):
    F = T["nl_fields"]
    es = T["lang"] == "es"
    up = "../" if T["dir_prefix"] else ""
    fields = ('<div class="two">' + field("name", F["name"], req=True) + field("email", F["email"], "email", req=True) + '</div>'
              + f'<p class="fine">{esc(F["fine"])}</p>')
    subj = "Newsletter sign-up from " + SITE["domain"] if not es else "Inscripción al boletín desde " + SITE["domain"]
    form = mail_form(T, T["lang"], subj, fields, F["submit"], "nl-form", ok=F["ok"])
    if NEWSLETTERS:
        items = "".join(f'<li><a href="{up}{n["path"]}"><b>{esc(n["title"])}</b></a>'
                        f'<span class="c"> · {esc(n["date"])}</span><br><span class="fine">{esc(n.get("summary", ""))}</span></li>' for n in NEWSLETTERS)
        if es:
            items = ("".join(f'<li><a href="newsletter/{n["es"].rsplit("/", 1)[1]}"><b>{esc(n["title_es"])}</b></a><span class="c"> · {esc(n["date_es"])}</span><br><span class="fine">{esc(n["summary_es"])}</span></li>' for n in NEWSLETTERS if n.get("es"))
                     + "".join(f'<li><a href="{up}{n["path"]}"><b>{esc(n["title"])}</b></a><span class="c"> · {esc(n["date"])} · en inglés</span></li>' for n in NEWSLETTERS))
        past = f'<ul class="nl-list">{items}</ul>'
    else:
        past = f'<div class="empty"><p style="margin:0">{esc(T["nl_empty"])}</p></div>'
    return f"""
<section><div class="wrap"><h1>{esc(T['nl_h1'])}</h1><p>{esc(T['nl_p'])}</p></div></section>
<section class="alt"><div class="wrap"><h2>{esc(T['nl_sign_h2'])}</h2>{form}</div></section>
<section><div class="wrap"><h2>{esc(T['nl_past_h2'])}</h2>{past}</div></section>"""

def page_list(T, h1, items, empty, intro=""):
    cards = "".join(card(x, T) for x in items)
    body = f'<div class="cards">{cards}</div>' if items else f'<div class="empty"><p style="margin:0">{esc(empty)}</p></div>'
    lead = f'<p>{esc(intro)}</p>' if (intro and items) else ""
    return f'<section><div class="wrap"><h1>{esc(h1)}</h1>{lead}{body}</div></section>'

def page_sold(T=EN):
    base = page_list(T, T["so_h1"], SOLD, T["so_empty"], T["so_intro"])
    n_all = len(SOLD) + len(SOLD_MORE)
    stats_top = (f'<p class="stats top"><b>{n_all}</b> {esc(T["so_stats1"])}<br>'
                 f'<b>{REPEAT_FAMILIES}</b> {esc(T["so_stats2"])}</p>')
    base = base.replace('</h1>', '</h1>' + stats_top, 1)
    story = (f'<div class="note story"><h2>{esc(T["so_story_h2"])}</h2>'
             f'<p>{esc(T["so_story"])}</p></div>')
    # Chris Roberts and Kerri Hogan. J.R., 10/23/2026: husband's initial first; the
    # 2019 and 2023 moves closed the same day, the 2024 move did not.
    base = base.replace('<div class="cards">', story + '<div class="cards">', 1)
    if not SOLD_MORE:
        return base
    sides = T["so_sides"]
    tags = T["so_tags"]
    def row(r):
        a, c, sd, pr = r[:4]
        t = tags.get(r[4]) if len(r) > 4 else None
        tag = f' <span class="rep">{esc(t)}</span>' if t else ""
        return (f'<li><span class="a">{esc(a)}, <span class="c">{esc(c)}</span></span>'
                f'<span class="sd">{esc(sides[sd])}{tag}</span><span class="pr">{esc(pr)}</span></li>')
    rows = "".join(row(r) for r in SOLD_MORE)
    n = len(SOLD) + len(SOLD_MORE)
    more = (f'<div class="more-sold"><h2>{esc(T["so_more_h2"])}</h2>'
            f'<details class="all-sales"><summary>{esc(T["so_see_all"].format(n=n))}</summary>'
            f'<p class="fine">{esc(T["so_fine"])}</p>'
            f'<ul class="sold-list">{rows}</ul></details>'
            f'<p style="margin-top:28px"><a class="btn" href="home-value.html">{esc(T["val_btn"])}</a></p></div>')
    i = base.rfind("</div></section>")
    return base[:i] + more + base[i:]

PRIVACY = {
    "en": {
        "h1": "Privacy",
        "intro": "This page says what this site collects and what I do with it.",
        "sections": [
            ("What I collect", [
                "I collect only what you type into a form: your name, email, phone number, your home or mailing address, and anything you tell me about your home.",
                "I get it only when you send a form. If you don't send a form, I don't get any of it."]),
            ("Why", [
                "I use it to send you the guide or book you asked for, to send you my monthly newsletter, and to answer you.",
                "I don't sell or rent anyone's information."]),
            ("Unsubscribe", [
                "Every newsletter has an unsubscribe link. You can also email me at jr@jrREsales.com, and I'll take you off the list."]),
            ("Facebook", [
                "This site uses the Meta Pixel, a tool from Facebook, to count visits and to measure how well our Facebook ads work. It does not send your name, email or phone number to Facebook."]),
            # Added 11/20/2026 for the lead ad (first made directly in docs/, commit d25329b); kept here so builds keep it.
            ("Facebook sign-up forms", [
                "If you sign up through one of my ads on Facebook or Instagram, Facebook sends me what you put in that form: your name, email and town. I use it the same way: to send you what you asked for and my monthly newsletter."]),
            ("Forms", [
                "The forms on this site are handled by Formspree. Formspree is the service that delivers what you send to my email."]),
        ],
        "contact_h": "Contact",
    },
    "es": {
        "h1": "Privacidad",
        "intro": "Esta página explica qué recoge este sitio y qué hago con eso.",
        "sections": [
            ("Lo que recojo", [
                "Recojo solo lo que usted escribe en un formulario: su nombre, correo electrónico, teléfono, la dirección de su casa o su dirección postal, y lo que me cuente sobre su casa.",
                "Lo recibo solo cuando usted envía un formulario. Si no envía un formulario, no recibo nada de eso."]),
            ("Para qué", [
                "Lo uso para enviarle la guía o el libro que pidió, para enviarle mi boletín mensual y para contestarle.",
                "No vendo ni alquilo la información de nadie."]),
            ("Cancelar la suscripción", [
                "Cada boletín trae un enlace para cancelar la suscripción. También puede escribirme a jr@jrREsales.com y lo quito de la lista."]),
            ("Facebook", [
                "Este sitio usa el Meta Pixel, una herramienta de Facebook, para contar las visitas y medir qué tan bien funcionan nuestros anuncios en Facebook. No envía su nombre, correo electrónico ni número de teléfono a Facebook."]),
            ("Formularios de registro en Facebook", [
                "Si se registra mediante uno de mis anuncios en Facebook o Instagram, Facebook me envía lo que usted puso en ese formulario: su nombre, correo electrónico y ciudad. Lo uso de la misma manera: para enviarle lo que pidió y mi boletín mensual."]),
            ("Formularios", [
                "Los formularios de este sitio los maneja Formspree. Formspree es el servicio que me entrega por correo electrónico lo que usted envía."]),
        ],
        "contact_h": "Contacto",
    },
}

def page_privacy(T):
    P = PRIVACY[T["lang"]]
    secs = "".join(f'<h2>{esc(h)}</h2>' + "".join(f'<p>{esc(x)}</p>' for x in ps) for h, ps in P["sections"])
    contact = (f'<p>J.R. Grimaldo<br>{esc(BRAND["brokerage"])}<br>{esc(BRAND["office"])}<br>'
               f'<a href="mailto:{SITE["email"]}">jr@jrREsales.com</a><br>'
               f'<a href="sms:{SITE["phone_tel"]}">{"Texto" if T["lang"] == "es" else "Text"}: {SITE["phone"]}</a></p>')
    return f"""
<section><div class="wrap privacy">
  <h1>{esc(P['h1'])}</h1>
  <p>{esc(P['intro'])}</p>
  {secs}
  <h2>{esc(P['contact_h'])}</h2>
  {contact}
</div></section>"""

def page_about(T):
    up = "../" if T["dir_prefix"] else ""
    facts = "".join(f'<div><b>{esc(a)}</b><span>{esc(b)}</span></div>' for a, b in T["ab_facts"])
    return f"""
<section><div class="wrap split">
  <img class="portrait" src="{up}assets/jr-headshot.jpg" alt="{esc(SITE['agent'])}">
  <div><h1>{esc(T['ab_h1'])}</h1>
  <p>{esc(T['ab_p1'])}</p><p>{esc(T['ab_p2'])}</p><p>{esc(T['ab_p4'])}</p>
  <p><a class="btn" href="home-value.html">{esc(T['hero_btn'])}</a></p>
  <p>{esc(T['ab_p3'])}</p><p>{esc(T['ab_p5'])}</p></div>
</div></section>
<section class="alt"><div class="wrap"><h2>{esc(T['ab_why_h2'])}</h2>{"".join(f"<p>{esc(x)}</p>" for x in T["ab_why"])}</div></section>
<section><div class="wrap"><h2>{esc(T['ab_facts_h2'])}</h2><div class="facts">{facts}</div></div></section>"""

_WHERE_ES = {"bought, then sold": "compró, luego vendió", "Google review": "reseña en Google",
             "bought and sold": "compró y vendió", "seller": "vendedor"}
def _where(w, T):
    return _WHERE_ES.get(w, w) if T["lang"] == "es" else w

def page_reviews(T):
    if REVIEWS:
        note = f'<p class="fine">{esc(T["rv_note"])}</p>' if T.get("rv_note") else ""
        order = sorted(REVIEWS, key=lambda r: len(r["quote"]))  # shortest first (layout review 11/13); words unchanged
        body = note + '<div class="rv-grid">' + "".join(f'<blockquote><p>{esc(r["quote_es"] if T["lang"] == "es" and r.get("quote_es") else r["quote"])}</p><footer>{esc(r["name"])}{(", "+esc(_where(r["where"], T))) if r.get("where") else ""}</footer></blockquote>' for r in order) + '</div>'
        body += f'<p style="margin:8px 0 26px"><a class="btn" href="home-value.html">{esc(T["val_btn"])}</a></p>'
        body += f'<p>{esc(T["rv_ask"])} <a class="btn quiet" href="{SITE["review_page"]}">{esc(T["rv_btn"])}</a></p>'
    else:
        body = f'<div class="empty"><p>{esc(T["rv_empty"])}</p><a class="btn quiet" href="{SITE["review_page"]}">{esc(T["rv_btn"])}</a></div>'
    return f'<section><div class="wrap"><h1>{esc(T["rv_h1"])}</h1>{body}</div></section>'

# Town pages for local search ("sell my house in Greer"). Sales are pulled
# automatically from SOLD and SOLD_MORE, so a new sale shows up on its town page.
# Only J.R.'s real sales; no dates; no claims about other agents.
# J.R., 10/23/2026: "Go ahead and do anything ... to promote this."
# Focus towns, in J.R.'s order (10/27/2026): footer links and "Other towns I work in".
TOWN_ORDER = ["landrum", "campobello", "inman", "boiling-springs", "greer", "lyman",
              "duncan", "wellford", "travelers-rest", "taylors"]
# J.R., 12/28/2026, 10:19 AM: now linked after the ten, on the home page, in the footer and in
# the town lists (English, then Spanish at 10:52 AM). This replaces his 11/10 decision to keep them unlinked. In the
# sitemap too since 12/28/2026, 11:44 AM (J.R.).
TOWN_EXTRA = ["greenville", "simpsonville", "fountain-inn"]
TOWN_PAGES = TOWN_ORDER + TOWN_EXTRA
TOWNS = {
    "landrum": {"name": "Landrum",
        "intro": ["I live in Landrum, and I've been helping folks across the Upstate buy and sell homes since 2016.",
                  "When you sell with me, you get an agent who knows the streets, the neighborhoods, and what buyers here are looking for. I also work in the towns around us, including Campobello, Inman, and Lyman."],
        "note": "The same family on all three. They bought Page Creek with me, then came back years later to sell it and buy Talbert Trail."},
    "campobello": {"name": "Campobello"},
    "boiling-springs": {"name": "Boiling Springs"},
    "lyman": {"name": "Lyman"},
    "duncan": {"name": "Duncan"},
    "wellford": {"name": "Wellford"},
    "greer": {"name": "Greer"},
    "taylors": {"name": "Taylors"},
    "greenville": {"name": "Greenville"},
    "simpsonville": {"name": "Simpsonville"},
    "inman": {"name": "Inman"},
    "travelers-rest": {"name": "Travelers Rest"},
    "fountain-inn": {"name": "Fountain Inn"},
}
TOWN_HOW = [
    "A written valuation within one business day, prepared by me, not a computer.",
    "Drone photos and a mailing to your neighbors on every listing.",
    "Honest pricing, even when it isn't what you hoped to hear.",
    "Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.",
]
_SIDES = {"S": "Sold for the seller", "B": "Represented the buyer", "SB": "Helped both buyer and seller"}
_TAGS = {"repeat": "Repeat client", "referral": "Referred by a past client"}

def town_sales(name):
    rows = []
    for it in SOLD:
        parts = [x.strip() for x in it["address"].split(",")]
        if parts[1] == name:
            role = it["role"].split(" · ")
            rows.append((parts[0], role[0], it["price"].replace("Sold for ", ""), role[1] if len(role) > 1 else None))
    for r in SOLD_MORE:
        if r[1] == name:
            rows.append((r[0], _SIDES[r[2]], r[3], _TAGS.get(r[4]) if len(r) > 4 else None))
    return rows

def town_listings(name):
    return [x for x in LISTINGS if [p.strip() for p in x["address"].split(",")][1] == name]

def sold_for_a_seller(name):
    """True when J.R. has helped a seller in this town. Where he has only helped buyers, the page must not
    say "buy and sell" (J.R., 12/18/2026). Never write that he hasn't sold in a town."""
    return any("seller" in r[1] for r in town_sales(name))

# The longer town pages (J.R. approved 12/18/2026; final text: project doc claude_Town_Page_Drafts_TP3_2026-12-18.md).
# "sold" comes from the newest Front Porch Notes issue: update it, TOWN_ISSUE and the numbers on
# page_sell_landrum() every month. "like" is U.S. Census Bureau, ACS 2019-2023, table DP04.
# Fair housing: homes, prices, places and facts only.
TOWN_ISSUE = ("newsletter/issue-2.html#towns", "From Front Porch Notes, Issue 2")
TOWN_SOURCE = ("Source: Greenville and Spartanburg MLS (the listing databases agents use). Single-family homes sold for $150,000 to $800,000. "
               "Typical price is the middle sale: half sold for more, half for less. These areas are bigger than the town limits.")
USDA_MAP = "https://eligibility.sc.egov.usda.gov"
EPA_LEAD = "https://www.epa.gov/lead/real-estate-disclosures-about-potential-lead-hazards"
TOWN_MORE = {
    "landrum": {
        "sold": 'In Landrum and Campobello together, 63 homes sold from September 1 to November 29, 2026. The same time last year, 53 sold. The typical price was $367,500, up about 4% from a year ago.',
        "like": 'Inside the town limits, about 4 in 5 homes are single-family houses (78%). Most were built before 1980 (63%). About 6 in 10 have three or more bedrooms (58%). About 8% are mobile homes.',
        "know": [
            'Landrum is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            'Water and sewer in town come from Spartanburg Water. Outside the town limits, some homes have public water and a septic tank, like mine. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Landrum showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            'Many homes here were built before 1978. If yours was, federal law says you must give buyers a lead-based paint disclosure.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "line": "I live in Landrum. When I talk about homes here, I'm talking about my own town."},
    "campobello": {
        "sold": 'In Landrum and Campobello together, 63 homes sold from September 1 to November 29, 2026. The same time last year, 53 sold. The typical price was $367,500, up about 4% from a year ago.',
        "like": 'Inside the town limits, about 9 in 10 homes are single-family houses (94%). Most were built before 1980 (56%). About 3 in 4 have three or more bedrooms (74%). About 5% are mobile homes.',
        "know": [
            'Campobello is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            "A Campobello mailing address doesn't always mean the home is inside the town limits. The Spartanburg County Assessor's website shows which it is.",
            'Water here comes from the Inman-Campobello Water District. Some homes use a septic tank. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Campobello showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            'Many homes here were built before 1978. If yours was, federal law says you must give buyers a lead-based paint disclosure.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "line": "Campobello is just down the road from me in Landrum, so I'm close by for showings and questions."},
    "inman": {
        "sold": 'In Inman, 162 homes sold from September 1 to November 29, 2026. The same time last year, 157 sold. The typical price was $299,500, down about 5% from a year ago.',
        "like": 'Inside the town limits, about 2 in 3 homes are single-family houses (69%). Almost half were built before 1980 (48%), and about 2 in 5 in 2000 or later (40%). More than half have three or more bedrooms (55%). About 7% are mobile homes.',
        "know": [
            'Inman is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            "The City of Inman runs the sewer in town. The Inman-Campobello Water District supplies the water. Outside the city's sewer area, some homes use a septic tank. Check your property records.",
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Inman showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            'Many homes here were built before 1978. If yours was, federal law says you must give buyers a lead-based paint disclosure.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "line": "I've helped folks buy and sell in Inman, and I watch every sale here for my newsletter."},
    "boiling-springs": {
        "sold": 'In Boiling Springs, 106 homes sold from September 1 to November 29, 2026. The same time last year, 115 sold. The typical price was $302,500, up about 4% from a year ago.',
        "like": 'In the area the Census counts as Boiling Springs, about 3 in 4 homes are single-family houses (75%). Most were built in 2000 or later (66%). About 4 in 5 have three or more bedrooms (80%).',
        "know": [
            'Boiling Springs is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            'Boiling Springs has no town limits, so water and sewer depend on the street. Some homes have public sewer and some have a septic tank. Check your property records or ask your water provider.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, most spots checked showed as eligible, but not toward Spartanburg. Each address is checked on its own, and buyers confirm with their lender.',
            'Lots of newer homes here. If yours is in a neighborhood with an HOA (a homeowners association), have its contact and rules ready.',
        ],
        "line": 'Most homes in Boiling Springs are newer, so buyers here compare yours with other newer homes. Pricing it right matters.'},
    "greer": {
        "sold": 'In Greer, 198 homes sold from September 1 to November 29, 2026. The same time last year, 214 sold. The typical price was $395,000, up about 3% from a year ago.',
        "like": 'Inside the city limits, about 7 in 10 homes are single-family houses (71%). Most were built in 2000 or later (56%). About 2 in 3 have three or more bedrooms (68%).',
        "know": [
            "Greer sits in two counties, Greenville and Spartanburg. Which tax office handles your home depends on which side of the county line it's on: the Greenville County Tax Collector or the Spartanburg County Treasurer.",
            "Greer CPW, the city's utility company, supplies water and sewer in and around the city. Some homes farther out use a septic tank. Check your property records.",
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, the city spots checked were not eligible, but an outer spot on the east side was. Each address is checked on its own, and buyers confirm with their lender.',
        ],
        "line": "Greer is where I've helped the most folks buy and sell."},
    "lyman": {
        "sold": 'In Lyman, 65 homes sold from September 1 to November 29, 2026. The same time last year, 75 sold. The typical price was $344,900, up about 13% from a year ago. In a small town, a few sales can swing the typical price a lot.',
        "like": 'Inside the town limits, about 9 in 10 homes are single-family houses (93%). Most were built in 2000 or later (56%). About 4 in 5 have three or more bedrooms (79%).',
        "know": [
            'Lyman is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            'The Town of Lyman runs the sewer. SJWD Water District supplies the water. Outside the sewer area, some homes use a septic tank. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Lyman showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            'Lots of newer homes here. If yours is in a neighborhood with an HOA (a homeowners association), have its contact and rules ready.',
        ],
        "line": 'Lyman has grown fast. Nearly half its homes were built since 2010.'},
    "duncan": {
        "sold": 'In Duncan, 43 homes sold from September 1 to November 29, 2026. The same time last year, 31 sold. The typical price was $330,000, down about 6% from a year ago. In a small town, a few sales can swing the typical price a lot.',
        "like": 'Inside the town limits, about 6 in 10 homes are single-family houses (62%). Most were built in 2000 or later (52%). About 2 in 3 have three or more bedrooms (67%). About 14% are mobile homes.',
        "know": [
            'Duncan is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            'Some homes here have public sewer and some use a septic tank. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Duncan showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
            'Lots of newer homes here. If yours is in a neighborhood with an HOA (a homeowners association), have its contact and rules ready.',
        ],
        "line": "Duncan is a short drive from me. I've helped a buyer find a home there, and I'd be glad to help you sell yours."},
    "wellford": {
        "sold": 'In Wellford, 49 homes sold from September 1 to November 29, 2026. The same time last year, 65 sold. The typical price was $284,900, down about 2% from a year ago.',
        "like": 'Inside the city limits, about 7 in 10 homes are single-family houses (69%). About 2 in 5 were built before 1980 (38%), and a bit more, about 45%, in 2000 or later. About 2 in 3 have three or more bedrooms (66%). About 13% are mobile homes.',
        "know": [
            'Wellford is in Spartanburg County. Property taxes go through the Spartanburg County Treasurer.',
            'SJWD Water District, based in Wellford, supplies water here. Some homes have public sewer and some use a septic tank. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Wellford showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
            'Lots of newer homes here. If yours is in a neighborhood with an HOA (a homeowners association), have its contact and rules ready.',
        ],
        "line": 'Wellford is a short drive from me in Landrum, and I track every Wellford sale for my newsletter.'},
    "travelers-rest": {
        "sold": 'In Travelers Rest, 70 homes sold from September 1 to November 29, 2026. The same time last year, 81 sold. The typical price was $499,950, up about 5% from a year ago.',
        "like": 'Inside the city limits, about 6 in 10 homes are single-family houses (63%). About 37% were built before 1980, and about 37% in 2000 or later. About 6 in 10 have three or more bedrooms (59%). About 7% are mobile homes.',
        "know": [
            'Travelers Rest is in Greenville County. Property taxes go through the Greenville County Tax Collector.',
            'In the city, Greenville Water supplies the water and the city has its own sewer lines. Farther out, some homes use a septic tank, and some have wells. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Travelers Rest showed as eligible. Each address is checked on its own, and buyers confirm with their lender.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "line": 'This fall, Travelers Rest had the highest typical price of all the towns in my newsletter.'},
    "taylors": {
        "sold": 'In Taylors, 98 homes sold from September 1 to November 29, 2026. The same time last year, 140 sold. The typical price was $349,250, up about 7% from a year ago.',
        "like": 'In the area the Census counts as Taylors, about 3 in 4 homes are single-family houses (74%). Almost half were built before 1980 (45%), and about 1 in 4 in 2000 or later (23%). About 4 in 5 have three or more bedrooms (80%). About 7% are mobile homes.',
        "know": [
            'Taylors is in Greenville County. Property taxes go through the Greenville County Tax Collector.',
            'Taylors has no town limits. Depending on the street, water comes from Greenville Water or Blue Ridge Rural Water. Some homes have public sewer and some use a septic tank. Check your property records.',
            'USDA loans are home loans backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, the spots checked in Taylors were not eligible. Each address is checked on its own, and buyers confirm with their lender.',
            'Many homes here were built before 1978. If yours was, federal law says you must give buyers a lead-based paint disclosure.',
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "line": "After Greer, Taylors is where I've helped the most folks buy and sell."},
    "greenville": {
        "like": 'Inside the city limits, about 2 in 5 homes are single-family houses (43%). About 42% were built before 1980, and about 37% in 2000 or later. About 2 in 5 have three or more bedrooms (41%).',
        "know": [
            'Property taxes go through the Greenville County Tax Collector.',
            'Many homes here were built before 1978. If yours was, federal law says you must give buyers a lead-based paint disclosure.',
        ],
        "line": "I've helped folks buy and sell in Greenville, and I'm glad to help you too."},
    "simpsonville": {
        "like": 'Inside the city limits, about 7 in 10 homes are single-family houses (69%). About 1 in 4 were built before 1980 (25%), and about half in 2000 or later (49%). About 2 in 3 have three or more bedrooms (66%).',
        "know": [
            'Simpsonville is in Greenville County. Property taxes go through the Greenville County Tax Collector.',
        ],
        "line": "I've helped folks buy and sell in Simpsonville, and I'm glad to help you too."},
    "fountain-inn": {
        "like": 'Inside the city limits, about 7 in 10 homes are single-family houses (69%). About 1 in 3 were built before 1980 (31%), and about 45% in 2000 or later. About 4 in 5 have three or more bedrooms (78%).',
        "know": [
            "Fountain Inn sits in two counties, Greenville and Laurens. Which tax office handles your home depends on which side of the county line it's on.",
            'Lots of newer homes here. If yours is in a neighborhood with an HOA (a homeowners association), have its contact and rules ready.',
        ],
        "line": "I've helped folks buy and sell in Fountain Inn, and I'm glad to help you too."},
}

def town_more(key):
    """Homes sold lately, What homes here are like, What sellers here should know, A line from J.R."""
    m = TOWN_MORE[key]
    def item(x):
        h = esc(x)
        if x.startswith("USDA loans"): h += f' <a href="{USDA_MAP}" rel="noopener">USDA map</a>'
        if "lead-based paint" in x: h += f' <a href="{EPA_LEAD}" rel="noopener">EPA page on lead paint</a>'
        return f"<li>{h}</li>"
    sold = (f'''<section><div class="wrap"><h2>Homes sold lately</h2><p>{esc(m["sold"])}</p>
<p class="fine"><a href="{TOWN_ISSUE[0]}">{esc(TOWN_ISSUE[1])}</a>. {esc(TOWN_SOURCE)}</p></div></section>''') if m.get("sold") else ""
    how = ('<p><a href="sell-my-house-landrum.html">How do I sell my house in Landrum, SC? Here are the steps.</a></p>'
           if key == "landrum" and SELL_LANDRUM_LIVE else "")
    if key in SELL_TOWNS_LIVE:
        nm = TOWNS[key]["name"]
        how = f'<p><a href="sell-my-house-{key}.html">How do I sell my house in {esc(nm)}, SC? Here are the steps.</a></p>'
    return sold, f'''<section><div class="wrap"><h2>What homes here are like</h2><p>{esc(m["like"])}</p>
<p class="fine">Source: U.S. Census Bureau, 2019 to 2023 survey.</p></div></section>
<section class="alt"><div class="wrap"><h2>What sellers here should know</h2><ul class="plain">{"".join(item(x) for x in m["know"])}</ul>{how}
<p class="town-line">“{esc(m["line"])}”<br><span class="fine">J.R. Grimaldo</span></p></div></section>'''

SELL_LANDRUM_LIVE = True

# "How do I sell my house in Landrum, SC?" (J.R. approved 12/18/2026, project doc claude_Town_Page_Drafts_TP3_2026-12-18.md).
# The steps come from his Seller's Guide. The for-sale-by-owner part stays (J.R.: it shows goodwill).
SELL_LANDRUM_META = ("How Do I Sell My House in Landrum, SC? – J.R. Grimaldo",
    "How to sell a house in Landrum, SC, in six plain steps: value, repairs, papers, listing, offers and closing. From J.R. Grimaldo, who lives in Landrum.")
SELL_LANDRUM_STEPS = [
    ("Find out what it's worth.", "Tell me the address. I look at your home and the recent sales around it, and I send you a written value within one business day. I prepare each one myself. It's free. It's my opinion of value as a Real Estate agent, not an appraisal."),
    ("Get the house ready.", "Fix what's broken, like a roof leak or a plumbing problem. Clean everything. Wait on paint and carpet until a buyer asks, unless something really stands out."),
    ("Gather a few papers.", "You'll need your loan information, the state disclosure form, and the age of your roof, heating and cooling, and water heater. If your home has a septic tank or a well, find those records too. Homes built before 1978 also need a federal lead paint form."),
    ("Put it on the market.", "I take the listing photos, put your home in the MLS (the listing system agents search), and post it on my website and Facebook. I also mail your neighbors and put up a yard sign."),
    ("Go over the offers.", "I'll send you every offer, along with a plain summary of it. Then we'll go over them together. You can accept it, turn it down, or make a counteroffer. After that, the buyer usually gets about two weeks to look the home over."),
    ("Close.", "Most closings take 4 to 6 weeks from the day we agree on an offer. In South Carolina, an attorney handles the closing. You sign, the attorney pays off your loan, and you get the rest of your money."),
]

def page_sell_landrum():
    steps = "".join(f"<li><b>{esc(h)}</b> {esc(x)}</li>" for h, x in SELL_LANDRUM_STEPS)
    return f"""
<section><div class="wrap"><div class="me-head"><img src="assets/jr-headshot-400.jpg" alt="" width="72" height="72"><div><h1>How do I sell my house in Landrum, SC?</h1><p class="me-by">J.R. Grimaldo, Landrum, SC</p></div></div>
<p>I'm J.R. Grimaldo. I live in Landrum, and I've been helping folks across the Upstate buy and sell homes since 2016. Here is how selling a house works, start to finish, in plain English.</p>
<p><a class="btn" href="home-value.html">Get my free valuation</a></p>
<p><a class="btn quiet" href="sellers-guide.html">Read my free seller guide. No email needed.</a></p></div></section>
<section class="alt"><div class="wrap"><h2>The six steps</h2><ol class="steps">{steps}</ol></div></section>
<section><div class="wrap"><h2>What will I pay at closing?</h2><ul class="plain">
<li>Your loan payoff.</li>
<li>The state deed recording fee, $3.70 for each $1,000 of the price.</li>
<li>Preparing the deed, and the attorney's fee for your side.</li>
<li>Your share of this year's property taxes.</li>
<li>Any neighborhood association dues you owe.</li>
<li>My fee, as our listing agreement says.</li></ul></div></section>
<section class="alt"><div class="wrap"><h2>What are homes selling for in Landrum?</h2>
<p>In Landrum and Campobello together, 63 homes sold from September 1 to November 29, 2026. The typical price was $367,500, up about 4% from a year ago.</p>
<p class="fine"><a href="{TOWN_ISSUE[0]}">{esc(TOWN_ISSUE[1])}</a>. {esc(TOWN_SOURCE)}</p>
<p><a href="landrum.html">More about selling in Landrum, and my sales here</a></p></div></section>
<section><div class="wrap"><h2>What if I want to sell it on my own?</h2>
<p>That's fine. I wrote a free guide for that too.</p>
<p><a class="btn quiet" href="fsbo-guide-info.html">Open the free for-sale-by-owner guide</a></p></div></section>
<section class="alt"><div class="wrap"><h2>Ready to talk?</h2>
<p>Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.</p>
<p><a class="btn" href="home-value.html">Get my free valuation</a></p>
<p class="fine">This page explains the process in plain words. It isn't legal advice. Rules can change; check with a Real Estate attorney.</p></div></section>"""

# "How do I sell my house in [town], SC?" Inman and Campobello approved by J.R. 12/22/2026 4:30 PM (project doc claude_Sell_My_House_Inman_Campobello_DRAFT_2026-12-22.md).
# Each page is written for its own town, not copied.
# Only the towns named here are built. Add a town only after J.R. approves its wording.
SELL_TOWNS_LIVE = ("campobello", "inman", "boiling-springs", "greer", "lyman", "duncan", "wellford", "travelers-rest", "taylors")
SELL_TOWNS = {
    "inman": {
        "title": "How Do I Sell My House in Inman, SC? – J.R. Grimaldo",
        "desc": "How to sell a house in Inman, SC, in six plain steps, with recent Inman home prices and what to know about sewer, septic and USDA loans. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live in nearby Landrum, and Inman is one of the towns where I've helped the most folks buy and sell homes. Here is how selling a house in Inman works, start to finish, in plain English.",
        "steps": [
            ("Find out what your home is worth.", "Send me the address. A house in town and a house out by Lake Bowen can both say \"Inman,\" but they don't sell for the same reasons. I compare yours with homes like it that sold nearby, and I send you a written value within one business day. It's free. It's my opinion of value as a Real Estate agent, not an appraisal."),
            ("Fix the things buyers worry about.", "Start with leaks, plumbing and anything that's broken. Then clean from top to bottom. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Pull your papers together.", "You'll need your loan information, the state disclosure form, and the age of your roof, heating and cooling, and water heater. Find out if you're on the city sewer or a septic tank. If it's septic, look for those records."),
            ("Put it on the market.", "I take the photos, including drone photos. I put your home in the MLS (the listing system agents search), and on my website and Facebook. I also mail your neighbors and put up a yard sign."),
            ("Choose an offer.", "I send you each offer with a plain summary, and we go over them together. You can say yes, say no, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close and get paid.", "Most closings take 4 to 6 weeks from the day we agree on an offer. In South Carolina, an attorney handles the closing. The attorney pays off your loan, and you get the rest of your money."),
        ],
        "know": [
            "The City of Inman runs the sewer in town. The Inman-Campobello Water District supplies the water. Outside the city's sewer area, some homes use a septic tank.",
            "Some buyers use a USDA loan, a home loan backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Inman showed as eligible. Each address is checked on its own, and buyers confirm with their lender.",
            "Almost half the homes inside the town limits were built before 1980. If yours was built before 1978, federal law says you must give buyers a lead-based paint disclosure.",
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "prices": "In Inman, 162 homes sold from September 1 to November 29, 2026. The typical price was $299,500, down about 5% from a year ago. When prices ease a little, starting at the right price matters even more.",
        "extra": "",
    },
    "campobello": {
        "title": "How Do I Sell My House in Campobello, SC? – J.R. Grimaldo",
        "desc": "How to sell a house in Campobello, SC, in six plain steps, with recent home prices and what to know about town limits, septic tanks and land. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live just down the road in Landrum, and Campobello is part of the area I focus on. I've helped folks buy homes here, and I'd be glad to help you sell. Here is how it works, start to finish, in plain English.",
        "steps": [
            ("Find out what your place is worth.", "Send me the address and about how much land you have. In Campobello, the land can matter as much as the house. I look at both, along with recent sales nearby, and I send you a written value within one business day. It's free. It's my opinion of value as a Real Estate agent, not an appraisal."),
            ("Get the house and the land ready.", "Fix leaks, plumbing and anything that's broken, and clean the house well. Outside, mow, clear the driveway, and pick up around any sheds or barns. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Find your papers.", "You'll need your loan information, the state disclosure form, and the age of your roof, heating and cooling, and water heater. If you have a survey, a map showing your property lines, bring that too. Do the same with any septic tank or well records."),
            ("Put it on the market.", "I take the photos. Drone photos show buyers the land as well as the house. I put your home in the MLS (the listing system agents search), and on my website and Facebook. I also mail your neighbors and put up a yard sign."),
            ("Look at the offers with me.", "I send you each one, along with a plain summary. You can accept it, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to check the house, and the septic tank or well if there is one."),
            ("Close.", "Most closings take 4 to 6 weeks from the day we agree on an offer. In South Carolina, an attorney handles the closing. You sign, the attorney pays off your loan, and you get the rest of your money."),
        ],
        "know": [
            "A Campobello mailing address doesn't always mean the home is inside the town limits. The Spartanburg County Assessor's website shows which it is.",
            "Water here comes from the Inman-Campobello Water District. Some homes use a septic tank. Check your property records.",
            "Some buyers use a USDA loan, a home loan backed by the U.S. Department of Agriculture for rural areas. On 12/18/2026, every spot checked around Campobello showed as eligible. Each address is checked on its own, and buyers confirm with their lender.",
            "Most homes inside the town limits were built before 1980. If yours was built before 1978, federal law says you must give buyers a lead-based paint disclosure.",
            "If there's a mobile home on the land, have its title and tax papers ready. Buyers and lenders will ask.",
        ],
        "prices": "In Campobello and Landrum together, 63 homes sold from September 1 to November 29, 2026. The same time last year, 53 sold. The typical price was $367,500, up about 4% from a year ago.",
        "extra": """<section><div class="wrap"><h2>What if I'm only selling land?</h2>
<p>Land sells differently from a house. I wrote a free guide just for that. No email needed.</p>
<p><a class="btn quiet" href="land-guide.html">Open the free land guide</a></p></div></section>""",
    },
}

# The other seven towns: approved by J.R. 12/22/2026 4:36 PM. "know" and the sales numbers come straight from
# TOWN_MORE (approved 12/18/2026), so the monthly number update reaches these pages by itself.
_VALUE = "I send you a written value within one business day. It's free. It's my opinion of value as a Real Estate agent, not an appraisal."
_PAPERS = "You'll need your loan information, the state disclosure form, and the age of your roof, heating and cooling, and water heater."
_MLS = "I put your home in the MLS (the listing system agents search), and on my website and Facebook. I also mail your neighbors and put up a yard sign."
_CLOSE = "Most closings take 4 to 6 weeks from the day we agree on an offer. In South Carolina, an attorney handles the closing."
SELL_TOWNS.update({
    "boiling-springs": {
        "desc": "How to sell a house in Boiling Springs, SC, in six plain steps, with recent home prices and what to know about newer homes and HOAs. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live close by in Landrum, and Boiling Springs is part of the area I focus on. I've helped folks buy homes here, and I'd be glad to help you sell. Here is how it works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Most homes in Boiling Springs were built in 2000 or later, so buyers can easily compare yours with others like it. I do the same comparison before they do. " + _VALUE),
            ("Make it feel cared for.", "A newer home still needs a once-over. Fix leaks and anything that's broken, change the filters, and clean everything. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " If your neighborhood has an HOA (a homeowners association), get its contact, rules and dues too. Buyers ask for those early."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS + " If a builder is selling new homes close by, we'll talk about what yours has that a new one doesn't."),
            ("Go over the offers.", "I send you each one with a plain summary, and we look at them together. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close.", _CLOSE + " You sign, the attorney pays off your loan, and you get the rest of your money."),
        ]},
    "greer": {
        "desc": "How to sell a house in Greer, SC, in six plain steps, with recent Greer home prices and what to know about its two counties. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. Greer is where I've helped the most folks buy and sell. I live in Landrum, and I've been selling homes across the Upstate since 2016. Here is how selling a house in Greer works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Greer is a big area with older homes near downtown and newer neighborhoods all around, so one average price won't tell you much. I compare yours with homes like it close by. " + _VALUE),
            ("Get it ready to show.", "Fix leaks, plumbing and anything that's broken. Clean every room. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " Look at your tax bill to see which county you're in, Greenville or Spartanburg. If your home was built before 1978, federal law says you must also give buyers a lead-based paint disclosure."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS),
            ("Compare the offers.", "The highest price isn't always the best offer. I send you each offer, along with a plain summary, and we go over them together. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close and get paid.", _CLOSE + " The attorney pays off your loan, and you get the rest of your money."),
        ]},
    "lyman": {
        "desc": "How to sell a house in Lyman, SC, in six plain steps, with recent Lyman home prices and what to know about sewer, septic and HOAs. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live close by in Landrum, and Lyman is part of the area I focus on. I've helped folks buy and sell homes here, and I'd be glad to help you sell. Here is how it works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Lyman is a small town, and a few sales can swing the typical price a lot. So I don't go by the average. I look at your home and the sales closest to it. " + _VALUE),
            ("Take care of repairs first.", "Fix leaks, plumbing and anything that's broken, then clean the whole house. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " Find out if you're on the town sewer or a septic tank. If there's an HOA (a homeowners association), get its contact and rules."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS),
            ("Go over the offers.", "You'll get every offer from me, along with a plain summary, and we'll talk each one through. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close.", _CLOSE + " You sign, your loan gets paid off, and the rest of the money is yours."),
        ]},
    "duncan": {
        "desc": "How to sell a house in Duncan, SC, in six plain steps, with recent Duncan home prices and what to know about septic, HOAs and mobile homes. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live a short drive away in Landrum. I've helped a buyer find a home in Duncan, and I'd be glad to help you sell yours. Here is how it works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Duncan has newer neighborhoods, older houses and mobile homes on their own land. Each kind sells differently, so I compare yours with the same kind of home. " + _VALUE),
            ("Fix and clean.", "Take care of leaks, plumbing and anything that's broken, and clean inside and out. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " If you're selling a mobile home with land, find the title to the home. If you're in a neighborhood with an HOA (a homeowners association), get its rules and contact."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS),
            ("Pick the offer that fits you.", "I send you each offer, along with a plain summary. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close.", _CLOSE + " You sign, the attorney pays off your loan, and you get the rest of your money."),
        ]},
    "wellford": {
        "desc": "How to sell a house in Wellford, SC, in six plain steps, with recent Wellford home prices and what to know about water, septic and paperwork. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live a short drive away in Landrum, and I track every Wellford sale for my newsletter. I'd be glad to help you sell your home here. Here is how it works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Wellford has a real mix of older and newer homes, so age and condition matter. I compare yours with homes like it that sold nearby. " + _VALUE),
            ("Get the house ready.", "Start with what a buyer's inspector would find: leaks, plumbing, and anything that doesn't work. Then clean everything. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " If you have a septic tank, look for its records. If your home was built before 1978, federal law says you must also give buyers a lead-based paint disclosure."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS),
            ("Go over the offers together.", "I send you every offer, along with a plain summary. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close and get paid.", _CLOSE + " The attorney pays off your loan, and you get the rest of your money."),
        ]},
    "travelers-rest": {
        "desc": "How to sell a house in Travelers Rest, SC, in six plain steps, with recent home prices and what to know about septic, wells and land. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. I live in Landrum, I've been selling homes across the Upstate since 2016, and I've helped folks buy and sell homes in Travelers Rest. Here is how selling a house here works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address and about how much land you have. A house in town and a place out toward the mountains can both say \"Travelers Rest,\" and they shouldn't be priced the same way. I look at the house, the land and the sales around it. " + _VALUE),
            ("Get the house and yard ready.", "Fix leaks, plumbing and anything that's broken. Clean the house, mow, and clear the driveway. If you have a view, trim what's blocking it. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " If you have a well or a septic tank, find those records. If you have a survey, a map showing your property lines, bring that too."),
            ("Put it on the market.", "I take the photos. Drone photos show off the land and the setting. " + _MLS),
            ("Go over the offers.", "I send you each one with a plain summary, and we talk it through. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to check the house, and the well or septic tank if there is one."),
            ("Close.", _CLOSE + " You sign, the attorney pays off your loan, and you get the rest of your money."),
        ],
        "extra": SELL_TOWNS["campobello"]["extra"]},
    "taylors": {
        "desc": "How to sell a house in Taylors, SC, in six plain steps, with recent Taylors home prices and what to know about older homes, sewer and septic. From J.R. Grimaldo.",
        "intro": "I'm J.R. Grimaldo. After Greer, Taylors is where I've helped the most folks buy and sell. I live in Landrum, and I've been selling homes across the Upstate since 2016. Here is how selling a house in Taylors works, start to finish, in plain English.",
        "steps": [
            ("Find out what it's worth.", "Send me the address. Almost half the homes in Taylors were built before 1980, and what's been updated makes a big difference. Tell me what you've replaced, like the roof, windows or kitchen. I compare yours with homes in similar shape nearby. " + _VALUE),
            ("Fix the basics.", "In an older home, buyers look hard at the roof, the plumbing and the heating and cooling. Fix what's broken there first, then clean everything. Hold off on new paint and carpet until a buyer asks, unless something really stands out."),
            ("Gather your papers.", _PAPERS + " Receipts for past work help too. Find out if you have public sewer or a septic tank."),
            ("Put it on the market.", "I take the photos, including drone photos. " + _MLS),
            ("Go over the offers.", "I send you every offer with a plain summary, then we go over them together. You can accept, turn it down, or make a counteroffer. After you agree, the buyer usually gets about two weeks to look the home over."),
            ("Close.", _CLOSE + " You sign, the attorney pays off your loan, and you get the rest of your money."),
        ]},
})
for _k, _t in SELL_TOWNS.items():
    _t.setdefault("title", f"How Do I Sell My House in {TOWNS[_k]['name']}, SC? – J.R. Grimaldo")
    _t.setdefault("know", TOWN_MORE[_k]["know"]); _t.setdefault("prices", TOWN_MORE[_k]["sold"]); _t.setdefault("extra", "")

def page_sell_town(key):
    t = SELL_TOWNS[key]; name = TOWNS[key]["name"]
    steps = "".join(f"<li><b>{esc(h)}</b> {esc(x)}</li>" for h, x in t["steps"])
    def item(x):
        h = esc(x)
        if "USDA loan" in x: h += f' <a href="{USDA_MAP}" rel="noopener">USDA map</a>'
        if "lead-based paint" in x: h += f' <a href="{EPA_LEAD}" rel="noopener">EPA page on lead paint</a>'
        return f"<li>{h}</li>"
    return f"""
<section><div class="wrap"><div class="me-head"><img src="assets/jr-headshot-400.jpg" alt="" width="72" height="72"><div><h1>How do I sell my house in {esc(name)}, SC?</h1><p class="me-by">J.R. Grimaldo, Landrum, SC</p></div></div>
<p>{esc(t["intro"])}</p>
<p><a class="btn" href="home-value.html">Get my free valuation</a></p>
<p><a class="btn quiet" href="sellers-guide.html">Read my free seller guide. No email needed.</a></p></div></section>
<section class="alt"><div class="wrap"><h2>The six steps</h2><ol class="steps">{steps}</ol></div></section>
<section><div class="wrap"><h2>What should I know about selling in {esc(name)}?</h2><ul class="plain">{"".join(item(x) for x in t["know"])}</ul></div></section>
<section class="alt"><div class="wrap"><h2>What are homes selling for in {esc(name)}?</h2>
<p>{esc(t["prices"])}</p>
<p class="fine"><a href="{TOWN_ISSUE[0]}">{esc(TOWN_ISSUE[1])}</a>. {esc(TOWN_SOURCE)}</p>
<p><a href="{key}.html">More about selling in {esc(name)}{", and my sales here" if town_sales(name) else ""}</a></p></div></section>
<section><div class="wrap"><h2>What will I pay at closing?</h2><ul class="plain">
<li>Your loan payoff.</li>
<li>The state deed recording fee, $3.70 for each $1,000 of the price.</li>
<li>Preparing the deed, and the attorney's fee for your side.</li>
<li>Your share of this year's property taxes.</li>
<li>Any neighborhood association dues you owe.</li>
<li>My fee, as our listing agreement says.</li></ul></div></section>
{t["extra"]}
<section class="alt"><div class="wrap"><h2>What if I want to sell it on my own?</h2>
<p>That's fine. I wrote a free guide for that too.</p>
<p><a class="btn quiet" href="fsbo-guide-info.html">Open the free for-sale-by-owner guide</a></p></div></section>
<section><div class="wrap"><h2>Ready to talk?</h2>
<p>Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.</p>
<p><a class="btn" href="home-value.html">Get my free valuation</a></p>
<p class="fine">This page explains the process in plain words. It isn't legal advice. Rules can change; check with a Real Estate attorney.</p></div></section>"""

def town_meta(key):
    t = TOWNS[key]; n = len(town_sales(t["name"]))
    did = "buy and sell homes" if sold_for_a_seller(t["name"]) else "buy homes"
    if key in TOWN_ORDER:
        # J.R. OK'd these 12/18/2026 (project doc claude_Keyword_Search_Check_2026-12-18.md): people search "[town] SC real estate".
        title = f"{t['name']}, SC Real Estate: Sell Your Home"
        if len(title) < 46: title += " – J.R. Grimaldo"
        where = "who lives here in Landrum" if key == "landrum" else "in nearby Landrum"
        desc = (f"Selling a house in {t['name']}, SC? See recent home sales and prices, then get a free written home value "
                f"from J.R. Grimaldo{',' if key == 'landrum' else ''} {where}.")
    else:
        title = f"Sell Your Home in {t['name']}, SC – J.R. Grimaldo"
        desc = (f"J.R. Grimaldo has helped folks {did} in {t['name']}, SC. "
                "Get a free written home valuation, prepared by J.R. himself, within one business day.")
    return title, desc

def page_town(key):
    t = TOWNS[key]; name = t["name"]; sales = town_sales(name)
    if "intro" in t:
        intro_l = t["intro"]
    else:
        # No numbers (J.R., 10/27/2026): counts change all the time. "Folks" (J.R.'s word, for a small-town feel), not
        # "clients," so it is true where J.R. represented only the buyer.
        n = len(sales)
        if n >= 5:
            first = f"I've been selling homes across the Upstate since 2016, and {name} is one of the places I've worked the most, helping folks buy and sell homes."
        elif n >= 3:
            first = f"I've been selling homes across the Upstate since 2016, and I've helped folks buy and sell homes in {name}."
        elif n >= 1:
            first = f"I live close by in Landrum, and {name} is part of the area I focus on. I've helped folks {'buy and sell homes' if sold_for_a_seller(name) else 'buy homes'} here, and I'd be glad to help you sell."
        else:
            first = f"I live close by in Landrum, and {name} is part of the area I focus on. I'd be glad to help you sell your home here."
        intro_l = [first,
                   "I believe in quality over quantity. Every client gets my full attention."]
    intro = "".join(f"<p>{esc(x)}</p>" for x in intro_l)
    def row(r):
        a, side, pr, tag = r
        tg = f' <span class="rep">{esc(tag)}</span>' if tag else ""
        return (f'<li><span class="a">{esc(a)}, <span class="c">{esc(name)}</span></span>'
                f'<span class="sd">{esc(side)}{tg}</span><span class="pr">{esc(pr)}</span></li>')
    rows = "".join(row(r) for r in sales)
    note = f'<p class="fine" style="margin-top:12px">{esc(t["note"])}</p>' if t.get("note") else ""
    lst = town_listings(name)
    lst_html = (f'<section><div class="wrap"><h2>For sale now in {esc(name)}</h2><div class="cards">'
                + "".join(card(x, EN) for x in lst) + '</div></div></section>') if lst else ""
    sales_html = (f'''<section class="alt"><div class="wrap"><h2>My {esc(name)} sales</h2>
<ul class="sold-list">{rows}</ul>{note}
<p><a class="btn quiet" href="sold.html">See all my sales</a></p></div></section>''') if sales else ""
    sold_html, more_html = town_more(key)
    how = "".join(f"<li>{esc(x)}</li>" for x in TOWN_HOW)
    others = " · ".join(f'<a href="{k}.html">{esc(TOWNS[k]["name"])}</a>' for k in TOWN_PAGES if k != key)
    return f"""
<section><div class="wrap"><div class="me-head"><img src="assets/jr-headshot-400.jpg" alt="" width="72" height="72"><div><h1>Selling your home in {esc(name)}</h1><p class="me-by">J.R. Grimaldo, Landrum, SC</p></div></div>{intro}
<p><a class="btn" href="home-value.html">Get my free valuation</a></p></div></section>
{lst_html}
{sold_html}
{sales_html}
{more_html}
<section><div class="wrap"><h2>What you get when you sell with me</h2><ul class="plain">{how}</ul></div></section>
<section class="alt"><div class="wrap"><h2>What's your {esc(name)} home worth?</h2>
<p>A free written valuation, within one business day.</p>
<a class="btn" href="home-value.html">Get my free valuation</a>
<p class="fine" style="margin-top:22px">Other towns I work in: {others}</p></div></section>"""

def page_contact(T):
    F = T["ct_fields"]
    fields = ('<div class="two">' + field("name", F["name"], req=True) + field("email", F["email"], "email", req=True) + '</div>'
              + field("phone", F["phone"], "tel") + field("message", F["message"], textarea=True, req=True)
              + (f'<p class="fine">{esc(T["ct_fine"])}</p>' if T.get("ct_fine") else ""))
    subj = "Message from " + SITE["domain"] if T["lang"] == "en" else "Mensaje desde " + SITE["domain"]
    form = mail_form(T, T["lang"], subj, fields, F["submit"], "ct-form")
    return f"""
<section><div class="wrap ct-wrap"><div>
<h1>{esc(T['ct_h1'])}</h1><p>{esc(T['ct_p'])}</p>
<div class="ct-btns">
  <a class="btn btn-big" href="sms:{SITE['phone_tel']}">{esc(T['text_btn'])}</a>
  <div class="ct-small"><a class="btn quiet" href="tel:{SITE['phone_tel']}">{'Llamar' if T['lang'] == 'es' else 'Call'}</a><a class="btn quiet" href="mailto:{SITE['email']}">{'Correo' if T['lang'] == 'es' else 'Email'}</a></div>
  <p class="fine">{esc(SITE['email'])}<br>{esc(T['ct_office'])}: {esc(BRAND['office'])}</p>
</div></div>
<div class="ct-form"><h2>{esc(T['ct_form_h2'])}</h2>{form}</div></div></section>"""


# ------------------------------------------------------------- SELLER'S GUIDE
# J.R., 11/29/2026: the Seller's Guide (English and Spanish) and the FSBO guide open right away.
# No form, no email address. "I want my name out there in people's hands and my advice in their
# hands a lot more than I want email addresses." (claude/Guides_No_Email_Decision_2026-11-29.md)
# The Buyer's Guide opens right away too (J.R., 12/20/2026). The tax-sale guide and the books keep their forms.
# A "More free help, if you want it" box goes BELOW the open button, never above it.
# Each tap on an open button is counted as a Meta Pixel event named GuideOpen, with the guide
# and the source tag (?src=...). J.R. sees the count in Meta Events Manager.
GUIDE = {
    "title": "Selling Your Home, Step by Step",
    "pdf": "assets/sellers-guide.pdf",
    "cover": "assets/sellers-guide-cover.jpg",
}

GUIDE_LINE_EN = "Free, 8 pages. Tap the button and it opens right away. No email needed."
GUIDE_LINE_ES = "Gratis, 8 páginas. Toque el botón y se abre enseguida. No hace falta dar su correo."
GUIDE_ES = {
    "title": "Cómo vender su casa, paso a paso",
    "pdf": "assets/guia-vendedores.pdf",
    "cover": "assets/guia-vendedores-cover.jpg",
}


def guide_top(cover, kicker, h1, line, form, bullets=None, bullets_label=""):
    """Phone-first top of a guide page: small cover beside the title, one short line,
    then the form or the open button, all on the first phone screen (J.R., 11/5/2026)."""
    short = ""
    if bullets:
        short = (f'<p class="gshort-h">{esc(bullets_label)}</p><ul class="gshort">'
                 + "".join(f'<li>{esc(b)}</li>' for b in bullets) + '</ul>')
    return (f'<section class="gtop{" has-short" if bullets else ""}" id="request"><div class="wrap"><div class="ghead">{cover}'
            f'<div><p class="kick">{esc(kicker)}</p><h1>{esc(h1)}</h1></div></div>'
            f'{short}<p class="gline">{esc(line)}</p>{form}</div></section>')

def again_btn(label):
    """Second button at the end of a request page; jumps back up to the form (J.R., 11/6/2026)."""
    return f'<p class="gagain"><a class="btn" href="#request">{esc(label)}</a></p>'

def open_btn(href, label, guide, big=True):
    """Button that opens a guide PDF in a new tab. data-guide names it for the GuideOpen count."""
    return (f'<a class="btn{" btn-big" if big else ""} gopen" href="{href}" target="_blank" rel="noopener" '
            f'data-guide="{esc(guide)}">{esc(label)}</a>')

def more_help(es, up):
    """The 'More free help, if you want it' box. Goes below the open button (J.R., 11/29/2026)."""
    if es:
        items = [("sales-list.html", "Una lista de ventas recientes cerca de usted", "Casas parecidas a la suya que se vendieron cerca, con los precios reales. La lista está en inglés."),
                 ("home-value.html", "Cuánto vale su casa", "Una valoración gratis por escrito, preparada por mí."),
                 ("free-books.html", "Libros gratis sobre vender su casa", "Dos libros cortos impresos, en inglés, que le envío por correo."),
                 ("newsletter.html", "Mi boletín mensual, " + NL3.NAME_ES + " con José", "Noticias de las casas de la zona, una vez al mes. En español.")]
        h = "Más ayuda gratis, si la quiere"
        p = "Nada de esto hace falta para abrir la guía. Es solo por si le sirve."
    else:
        items = [("sales-list.html", "A list of recent sales near you", "Similar homes that sold near you, with the real sold prices."),
                 ("home-value.html", "What your home is worth", "A free written home value, prepared by me."),
                 ("free-books.html", "Free books on selling your home", "Two short printed books, mailed to you."),
                 ("newsletter.html", "My monthly newsletter, Front Porch Notes", "Local home news, once a month.")]
        h = "More free help, if you want it"
        p = "None of this is needed to open the guide. It's here in case it helps."
    li = "".join(f'<li><a href="{a}">{esc(b)}</a><br><span>{esc(c)}</span></li>' for a, b, c in items)
    return f'<div class="morehelp"><h2>{esc(h)}</h2><p>{esc(p)}</p><ul>{li}</ul></div>'

def share_line(es, short_url, what):
    """Share-with-a-friend line. No word "sell": J.R. wants it to feel like help, not a sales pitch (11/29/2026). The Share button uses the phone's own share menu; otherwise it copies the address."""
    if es:
        t = f"¿Conoce a alguien a quien le podría servir esta guía? Pásesela: {short_url}"
        b, ok = "Compartir esta guía", "Dirección copiada"
    else:
        t = f"Know someone who could use this guide? Pass it along: {short_url}"
        b, ok = "Share this guide", "Address copied"
    return (f'<div class="gshare"><p>{esc(t)}</p><button type="button" class="btn quiet js-share" '
            f'data-url="https://{short_url}" data-ok="{esc(ok)}">{esc(b)}</button></div>')

def page_guide(T=None):
    es = bool(T) and T["lang"] == "es"
    up = "../" if es else ""
    cov = GUIDE_ES["cover"] if es else GUIDE["cover"]
    pdf = up + (GUIDE_ES["pdf"] if es else GUIDE["pdf"])
    cover = ""
    if (SRC / cov).exists():
        alt = ("Portada de la guía para vendedores, Cómo vender su casa, paso a paso" if es
               else "Cover of the Seller's Guide, Selling Your Home, Step by Step")
        cover = f'<a href="{pdf}" target="_blank" rel="noopener" class="gopen" data-guide="{"sellers-guide-es" if es else "sellers-guide"}"><img src="{up}{cov}" alt="{esc(alt)}" width="400" height="518"></a>'
    if es:
        parts = [
            ("Parte 1: Antes de poner su casa a la venta", "Qué arreglar, qué limpiar y qué puede esperar. Los papeles que conviene reunir. Cómo prepararse para el día de las fotos. Cómo fijamos el precio. Y cómo comprar su próxima casa al mismo tiempo."),
            ("Parte 2: Mientras su casa está a la venta", "Cómo los compradores encuentran su casa. Cómo se programan las visitas, cómo funciona la caja para la llave y qué hacer antes de que lleguen los compradores. Y qué pensar de los comentarios de los compradores."),
            ("Parte 3: De la oferta al cierre", "Qué pasa cuando llega una oferta. El período de revisión, las reparaciones, la inspección de termitas y el appraisal (el informe de valor que pide el banco). Las semanas hasta el cierre, una por una, y qué esperar el día del cierre."),
        ]
        kicker, h1 = "Guía gratis para vendedores", GUIDE_ES["title"]
        p1 = ("¿Está pensando en vender? Esta guía corta le explica toda la venta, desde que prepara su casa para ponerla a la venta "
              "hasta el día en que entrega las llaves. Son 8 páginas, en palabras sencillas, y la escribí yo a partir de mis propias ventas aquí en el Upstate.")
        btn, inside = "Abrir la guía ahora", "Qué contiene"
        guide_id, short_url, what = "sellers-guide-es", "jrREsales.com/guia", "vender su casa"
    else:
        parts = [
            ("Part 1: Getting ready to list", "What to fix, what to clean, and what can wait. The papers to gather. How to get ready for photo day. How we set your price. And how to buy your next home at the same time."),
            ("Part 2: While your home is for sale", "How buyers find your home. How showings get booked, how the lockbox works, and what to do before buyers arrive. And what to make of buyer feedback."),
            ("Part 3: From offer to closing", "What happens when an offer comes in. The due diligence period, repair requests, the termite inspection, and the appraisal. A week-by-week look at the road to closing, and what to expect on closing day."),
        ]
        kicker, h1 = "Free Seller's Guide", "Selling Your Home, Step by Step"
        p1 = ("Thinking about selling? This short guide walks you through the whole sale, from getting ready to list to the day you hand over the keys. "
              "It's 8 pages, in plain English, and written by me from my own sales here in the Upstate.")
        btn, inside = "Open the guide now", "What's inside"
        guide_id, short_url, what = "sellers-guide", "jrREsales.com/guide", "selling their home"
    p_html = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in parts)
    line = (GUIDE_LINE_ES if es else GUIDE_LINE_EN)
    short = ([ "Antes de vender: arreglos, papeles, fotos, precio",
               "A la venta: visitas, caja para la llave, comentarios",
               "Oferta y cierre: inspecciones, appraisal (el informe de valor que pide el banco), cierre"] if es else
             [ "Getting ready to list: repairs, papers, photos, and price",
               "While it's for sale: showings, the lockbox, and feedback",
               "Offer to closing: inspections, the appraisal, and closing day"])
    top_btn = f'<p class="gopenp">{open_btn(pdf, btn, guide_id)}</p>' + share_line(es, short_url, what) + more_help(es, up)
    return guide_top(cover, kicker, h1, line, top_btn, short, inside) + seller_video(es) + f"""
<section class="alt"><div class="wrap"><h2>{esc(inside)}</h2><p class="glong">{esc(p1)}</p><div class="truths">{p_html}</div><p class="gagain">{open_btn(pdf, btn, guide_id, big=False)}</p></div></section>"""


# ------------------------------------------------------------- LAND GUIDE
# J.R.'s Selling Land guide, English and Spanish (text approved 12/21/2026 12:18 and 12:19 PM; look approved 12:42 PM).
# Opens right away, no email, like the Seller's Guide. Short addresses jrREsales.com/land and /terreno.
# The help box is land-only: no home value or home books (they don't fit land owners).
LAND_GUIDE = {"title": "Selling Land in the Upstate", "pdf": "assets/land-guide.pdf", "cover": "assets/land-guide-cover.jpg"}
LAND_GUIDE_ES = {"title": "Cómo vender su terreno en el Upstate", "pdf": "assets/guia-terrenos.pdf", "cover": "assets/guia-terrenos-cover.jpg"}

def land_help(es, up):
    if es:
        h, p = "Más ayuda gratis, si la quiere", "Nada de esto hace falta para abrir la guía. Es solo por si le sirve."
        items = [("sms:+18643812326", "Las ventas de terrenos cerca de usted", "Mándeme un texto al 864-381-2326 con la dirección o el número de parcela. Le busco gratis las ventas de terrenos parecidos cerca."),
                 ("newsletter.html", "Mi boletín mensual, " + NL3.NAME_ES + " con José", "Noticias de las casas y terrenos de la zona, una vez al mes. En español.")]
    else:
        h, p = "More free help, if you want it", "None of this is needed to open the guide. It's here in case it helps."
        items = [("sms:+18643812326", "Land sales near you", "Text me at 864-381-2326 with the address or parcel number. I'll pull the land sales near you for free."),
                 ("newsletter.html", "My monthly newsletter, Front Porch Notes", "Local home and land news, once a month.")]
    li = "".join(f'<li><a href="{a}">{esc(b)}</a><br><span>{esc(c)}</span></li>' for a, b, c in items)
    return f'<div class="morehelp"><h2>{esc(h)}</h2><p>{esc(p)}</p><ul>{li}</ul></div>'

# Land guide video on YouTube (J.R., 12/22/2026). The player loads only when someone taps the picture, so the page stays fast.
LAND_VIDEO = "EZsq_O9WSQk"

# Guide videos on YouTube (J.R. approved each one 12/22/2026). No AI line on the website (J.R. 12/22 12:34 PM).
SELLER_VIDEO = "lXNGjIOq4RQ"
FSBO_VIDEO = "w2uNeJzfgmA"
# Spanish versions (J.R. OK 12/22/2026 7:42 PM)
LAND_VIDEO_ES = "fSiSN5Si5mA"
SELLER_VIDEO_ES = "mKXdz9uIwrc"
FSBO_VIDEO_ES = "KAlQnnyLEoY"

# ============================================================================================
# THE VIDEO ON jrREsales.com/tour (J.R., 12/24/2026). TO SWAP IT, CHANGE ONLY THE CODE BELOW.
# It is the last part of the YouTube link: https://youtu.be/j5q7MUMYuaE  ->  j5q7MUMYuaE
# The address /tour is PRINTED on page 4 of "Selling Your Home the Second Time Around". Never change or remove it.
# Use the copy with NO name on it (J.R., 12/24/2026, 12:58 PM), because TOUR_COPIES below says "This is that one."
# If the new video has no virtually staged photos, set TOUR_STAGED = False and the staging line comes off the page.
TOUR_VIDEO = "j5q7MUMYuaE"   # 300 Colony Rd, Travelers Rest, no name on it (the copy with his name is FHupS4fN2ik)
TOUR_STAGED = True
TOUR_COPIES = "Every home I list gets two copies of its video. One has my name on it, for my website and social media. The other doesn't, so any agent can share it with their buyers. This is that one."
# ============================================================================================

def guide_video(vid, h2, poster, alt, secs, title, event, es=False):
    """A still picture first; YouTube's player loads only when tapped."""
    url = f"https://www.youtube.com/watch?v={vid}"
    up = "../" if es else ""
    play = f"Ver el video, {secs} segundos" if es else f"Play the video, {secs} seconds"
    note = f"{secs} segundos, con subtítulos." if es else f"{secs} seconds, with captions."
    return f"""
<section><div class="wrap"><h2>{h2}</h2>
<div class="lvid"><a href="{url}" target="_blank" rel="noopener" id="lvid" aria-label="{play}"><img src="{up}assets/{poster}" alt="{alt}" width="960" height="540" loading="lazy"><span class="lplay" aria-hidden="true"></span></a></div>
<p class="lnote">{note}</p></div></section>
<style>.lvid{{max-width:760px;aspect-ratio:16/9;position:relative;border-radius:10px;overflow:hidden;background:#000}}.lvid a{{display:block;height:100%}}.lvid img,.lvid iframe{{width:100%;height:100%;object-fit:cover;display:block;border:0}}.lplay{{position:absolute;left:50%;top:68%;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%;background:rgba(0,0,0,.68)}}.lplay::after{{content:"";position:absolute;left:33px;top:24px;border-style:solid;border-width:18px 0 18px 28px;border-color:transparent transparent transparent #fff}}.lvid a:focus-visible{{outline:4px solid #c9a24b;outline-offset:-4px}}.lnote{{font-size:.95rem;margin-top:.6rem}}</style>
<script>(function(){{var a=document.getElementById("lvid");if(!a)return;a.addEventListener("click",function(e){{e.preventDefault();var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&rel=0&playsinline=1";f.title="{title}";f.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";f.allowFullscreen=true;f.referrerPolicy="strict-origin-when-cross-origin";var s="";try{{s=sessionStorage.getItem("jr_src")||"";}}catch(x){{}}if(!s)s=location.pathname==="/fsbo-guide.html"?"letter":"website";if(window.gtag)gtag("event","{event}",{{source:s}});a.replaceWith(f);f.focus();}});}})();</script>"""

def land_video(es):
    if es:
        return guide_video(LAND_VIDEO_ES, "Vea: 3 preguntas de los compradores de terrenos", "land-video-poster-es.jpg",
                           "José Grimaldo en un camino de grava junto a un potrero", 68,
                           "Cómo Vender un Terreno en Carolina del Sur: 3 Preguntas de los Compradores", "video_land_guide_es", es=True)
    return guide_video(LAND_VIDEO, "Watch: 3 things land buyers will ask", "land-video-poster.jpg",
                       "J.R. Grimaldo walking up a gravel road beside a pasture gate", 52,
                       "Selling Land in Landrum SC and the Upstate: 3 Things Buyers Ask", "video_land_guide")

def seller_video(es):
    if es:
        return guide_video(SELLER_VIDEO_ES, "Vea: 3 cosas que debe saber antes de vender", "seller-video-poster-es.jpg",
                           "José Grimaldo en el porche de una casa blanca", 57,
                           "Cómo Vender su Casa en Landrum SC: 3 Cosas que Debe Saber Antes", "video_sellers_guide_es", es=True)
    return guide_video(SELLER_VIDEO, "Watch: 3 things to know before you list", "seller-video-poster-2.jpg",
                       "J.R. Grimaldo on the front porch of a white house", 45,
                       "Selling Your Home in Landrum SC and the Upstate: 3 Things to Know Before You List", "video_sellers_guide")

def fsbo_video(es=False):
    if es:
        return guide_video(FSBO_VIDEO_ES, "Vea: 3 cosas que le pueden ayudar", "fsbo-video-poster-es.jpg",
                           "José Grimaldo frente a una casa de ladrillo", 63,
                           "Cómo Vender su Casa por su Cuenta en Carolina del Sur: 3 Cosas que Ayudan", "video_fsbo_guide_es", es=True)
    return guide_video(FSBO_VIDEO, "Watch: 3 things that can help", "fsbo-video-poster.jpg",
                       "J.R. Grimaldo in the front yard of a brick home", 51,
                       "Selling Your Home On Your Own in Upstate SC: 3 Things That Can Help", "video_fsbo_guide")

def page_land_guide(T=None):
    es = bool(T) and T["lang"] == "es"
    up = "../" if es else ""
    G = LAND_GUIDE_ES if es else LAND_GUIDE
    pdf = up + G["pdf"]
    gid = "land-guide-es" if es else "land-guide"
    cover = ""
    if (SRC / G["cover"]).exists():
        alt = ("Portada de la guía " if es else "Cover of the guide ") + G["title"]
        cover = f'<a href="{pdf}" target="_blank" rel="noopener" class="gopen" data-guide="{gid}"><img src="{up}{G["cover"]}" alt="{esc(alt)}" width="400" height="518"></a>'
    if es:
        parts = [("Parte 1: Lo primero que revisan los compradores", "Zonificación, sistema séptico, agua, luz, acceso, inundaciones y linderos, y dónde averiguar cada cosa."),
                 ("Parte 2: Papeles y datos que debe juntar", "La escritura, el survey o plat, servidumbres, el estado del séptico, impuestos y el uso agrícola."),
                 ("Parte 3: Impuestos, precio y fotos", "Quién paga los rollback taxes, cómo se pone precio a un terreno y por qué importan las fotos aéreas."),
                 ("Parte 4: Problemas, cierre y costos", "Los problemas que atrasan una venta y cómo arreglarlos a tiempo, el cierre en Carolina del Sur y lo que paga el vendedor."),
                 ("Parte 5: A quién llamar", "Todos los teléfonos y páginas en un solo lugar: pueblos, condados, sépticos, agua, mapas y más.")]
        kicker, btn, inside = "Guía gratis para vender terrenos", "Abrir la guía ahora", "Qué contiene"
        line = "Gratis, 7 páginas. Toque el botón y se abre enseguida. No hace falta dar su correo."
        p1 = ("¿Está pensando en vender su terreno? Esta guía le explica, en palabras sencillas, lo que revisan los compradores, qué papeles juntar, "
              "cómo se pone el precio y a quién llamar. Cada cosa que le pido averiguar viene con el teléfono o la página donde averiguarla.")
        short = ["Lo que revisan los compradores, y dónde averiguarlo", "Los papeles que debe juntar", "Rollback taxes, precio y cierre", "A quién llamar: todos los teléfonos"]
        short_url = "jrREsales.com/terreno"
    else:
        parts = [("Part 1: What land buyers check first", "Zoning, septic, water, power, access, flooding and boundary lines, and where to find out about each one."),
                 ("Part 2: Papers and facts to gather", "Your deed, a survey or plat, easements, septic status, taxes and ag use."),
                 ("Part 3: Taxes, price and photos", "Who pays rollback taxes, how land is priced, and why aerial photos matter."),
                 ("Part 4: Problems, closing and costs", "What slows land sales and how to fix it early, closing in South Carolina, and what the seller pays."),
                 ("Part 5: Who to call", "Every phone number and website in one place: towns, counties, septic, water, maps and more.")]
        kicker, btn, inside = "Free Land Seller's Guide", "Open the guide now", "What's inside"
        line = "Free, 7 pages. Tap the button and it opens right away. No email needed."
        p1 = ("Thinking about selling land? This guide explains, in plain words, what buyers check, what papers to gather, how land is priced, "
              "and who to call. Everything it asks you to find out comes with the phone number or website where you can find it.")
        short = ["What buyers check, and where to find out", "The papers to gather", "Rollback taxes, price and closing", "Who to call: every phone number"]
        short_url = "jrREsales.com/land"
    p_html = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in parts)
    top_btn = f'<p class="gopenp">{open_btn(pdf, btn, gid)}</p>' + share_line(es, short_url, "") + land_help(es, up)
    return guide_top(cover, kicker, G["title"], line, top_btn, short, inside) + land_video(es) + f"""
<section class="alt"><div class="wrap"><h2>{esc(inside)}</h2><p class="glong">{esc(p1)}</p><div class="truths">{p_html}</div><p class="gagain">{open_btn(pdf, btn, gid, big=False)}</p></div></section>"""


# ------------------------------------------------------------- FSBO GUIDE
# Page for J.R.'s 8-page guide for owners selling on their own (J.R., 11/5/2026).
# Opens right away, with the SC disclosure form and the showing checklist (J.R., 11/29/2026).
# The QR code on the FSBO letter points to fsbo-guide.html, so keep that address.
POST_HOME_BOX = """
<section><div class="wrap"><h2>Post your home on my website, free</h2>
<p class="glong">I'll post your home on jrREsales.com for free, with your photos and your phone number, so buyers contact you directly.</p>
<p><a class="btn quiet" href="post-your-home.html">Ask for your free page</a></p></div></section>"""
FSBO_GUIDE = {"title": "Selling Your Home on Your Own, Step by Step", "cover": "assets/fsbo-guide-cover.jpg", "pdf": "assets/fsbo-guide.pdf"}

def page_fsbo_guide(info=False):
    """info=False: fsbo-guide.html (QR code on letters; source 'letter' when no ?src= tag).
    info=True: fsbo-guide-info.html for website visitors (source 'website'), short bullets first (J.R., 11/6/2026)."""
    gid = "fsbo-guide" if info else "fsbo-guide-letter"
    cover = ""
    if (SRC / FSBO_GUIDE["cover"]).exists():
        cover = (f'<a href="{FSBO_GUIDE["pdf"]}" target="_blank" rel="noopener" class="gopen" data-guide="{gid}">'
                 f'<img src="{FSBO_GUIDE["cover"]}" alt="Cover of the guide Selling Your Home on Your Own, Step by Step" width="400" height="518"></a>')
    extras = ('<ul class="gextra">'
              f'<li><a class="gopen" href="assets/sc-disclosure-form.pdf" target="_blank" rel="noopener" data-guide="sc-disclosure-form">The South Carolina disclosure form</a><br>'
              '<span>Most owners must give this to the buyer before you both sign a contract.</span></li>'
              f'<li><a class="gopen" href="assets/fsbo-showing-checklist.pdf" target="_blank" rel="noopener" data-guide="fsbo-showing-checklist">A one-page showing checklist</a><br>'
              '<span>Print it and keep it on your fridge.</span></li></ul>')
    top_btn = (f'<p class="gopenp">{open_btn(FSBO_GUIDE["pdf"], "Open the guide now", gid)}</p>'
               '<p class="gextra-h">Two free extras that go with it:</p>' + extras
               + share_line(False, "jrREsales.com/byowner", "selling their home on their own") + more_help(False, ""))
    parts = [
        ("Part 1: Pricing It Right on Your Own", "Where to find real sold prices, why online estimates miss, why starting high costs you, and what selling on your own still costs."),
        ("Part 2: Getting Buyers in the Door", "Where buyers actually look, tips for better photos, showings and safety, the yard sign, and what to do when agents call."),
        ("Part 3: Offers, Paperwork, and Closing in South Carolina", "What you must tell buyers by law, the contract, the due diligence period, repair requests, the appraisal, the closing attorney, and a checklist from offer to closing."),
    ]
    p_html = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in parts)
    short = ["Pricing it right, and what it still costs",
             "Where buyers look, photos, safe showings",
             "The disclosure form most owners must give buyers",
             "Offers, inspections, and closing day"] if info else None
    top = guide_top(cover, "Free guide for owners selling on their own", FSBO_GUIDE["title"],
                    "Free, 8 pages, plus the South Carolina disclosure form. Tap the button and it opens right away. No email needed.", top_btn,
                    short, "What's inside")
    return top + fsbo_video() + f"""
<section class="alt"><div class="wrap"><h2>What's inside</h2>
<p class="glong">Selling your home yourself? That's your call, and I respect it. This 8-page guide walks you through it in order: pricing, showings, and closing in South Carolina. It's honest about the parts that usually trip owners up.</p>
<p class="glong">It comes with the South Carolina disclosure form and a one-page showing checklist.</p>
<div class="truths">{p_html}</div><p class="gagain">{open_btn(FSBO_GUIDE["pdf"], "Open the guide now", gid, big=False)}</p></div></section>""" + (POST_HOME_BOX if info else "")


FSBO_GUIDE_ES = {"title": "Cómo vender su casa por su cuenta, paso a paso", "cover": "assets/guia-fsbo-cover.jpg", "pdf": "assets/guia-fsbo.pdf"}
SC_DISCLOSURE_ES_INFO = "https://llr.sc.gov/re/recpdf/Property-Condition-Disclosure-Informational_es.pdf"

def page_fsbo_guide_es():
    """es/fsbo-guide.html: the Spanish FSBO guide (J.R. approved the text 11/30/2026). Opens right away, no email.
    Short address jrREsales.com/guia-fsbo. The official SC disclosure form exists in English only; the Commission's
    Spanish copy is for information only, so both are linked and labeled."""
    gid = "fsbo-guide-es"
    pdf = "../" + FSBO_GUIDE_ES["pdf"]
    cover = ""
    if (SRC / FSBO_GUIDE_ES["cover"]).exists():
        cover = (f'<a href="{pdf}" target="_blank" rel="noopener" class="gopen" data-guide="{gid}">'
                 f'<img src="../{FSBO_GUIDE_ES["cover"]}" alt="Portada de la guía Cómo vender su casa por su cuenta, paso a paso" width="400" height="518"></a>')
    extras = ('<ul class="gextra">'
              '<li><a class="gopen" href="../assets/sc-disclosure-form.pdf" target="_blank" rel="noopener" data-guide="sc-disclosure-form-es-page">El formulario de divulgación de Carolina del Sur (en inglés)</a><br>'
              '<span>El formulario oficial solo existe en inglés. Es el que usted llena y le entrega al comprador antes de que los dos firmen un contrato.</span></li>'
              f'<li><a href="{SC_DISCLOSURE_ES_INFO}" target="_blank" rel="noopener">La copia en español del estado, solo para información</a><br>'
              '<span>Úsela para entender las preguntas del formulario.</span></li>'
              '<li><a class="gopen" href="../assets/lista-visitas-fsbo.pdf" target="_blank" rel="noopener" data-guide="fsbo-showing-checklist-es">Una lista de una página para las visitas</a><br>'
              '<span>Imprímala y téngala en su refrigerador.</span></li></ul>')
    top_btn = (f'<p class="gopenp">{open_btn(pdf, "Abrir la guía ahora", gid)}</p>'
               '<p class="gextra-h">Extras gratis que van con ella:</p>' + extras
               + share_line(True, "jrREsales.com/guia-fsbo", "vender su casa por su cuenta") + more_help(True, "../"))
    parts = [
        ("Parte 1: El precio correcto, por su cuenta", "Dónde encontrar precios de venta reales, por qué fallan los cálculos de internet, por qué empezar alto le cuesta, y lo que todavía cuesta vender por su cuenta."),
        ("Parte 2: Cómo atraer compradores", "Dónde buscan de verdad los compradores, consejos para mejores fotos, las visitas y su seguridad, el letrero, y qué hacer cuando llaman los agentes."),
        ("Parte 3: Ofertas, papeles y cierre en Carolina del Sur", "Lo que la ley le obliga a decirles a los compradores, el contrato, el período de revisión, las reparaciones, la tasación, el abogado de cierre, y una lista desde la oferta hasta el cierre."),
    ]
    p_html = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in parts)
    short = ["El precio correcto, y lo que todavía cuesta",
             "Dónde buscan los compradores, fotos, visitas seguras",
             "El formulario que la mayoría de los dueños deben entregar",
             "Ofertas, inspecciones y el día del cierre"]
    top = guide_top(cover, "Guía gratis para dueños que venden por su cuenta", FSBO_GUIDE_ES["title"],
                    "Gratis, 8 páginas, en español. Toque el botón y se abre enseguida. No hace falta dar su correo.", top_btn,
                    short, "Qué contiene")
    return top + fsbo_video(True) + f"""
<section class="alt"><div class="wrap"><h2>Qué contiene</h2>
<p class="glong">¿Va a vender su casa por su cuenta? Es su decisión, y la respeto. Esta guía de 8 páginas le explica los pasos en orden: el precio, las visitas y el cierre en Carolina del Sur. Le dice con honestidad dónde la gente suele tropezar.</p>
<div class="truths">{p_html}</div><p class="gagain">{open_btn(pdf, "Abrir la guía ahora", gid, big=False)}</p></div></section>
<section><div class="wrap"><h2>Publique su casa en mi página web, gratis</h2>
<p class="glong">Publico su casa gratis en jrREsales.com, con sus fotos y su número de teléfono, para que los compradores le llamen directamente a usted.</p>
<p><a class="btn quiet" href="post-your-home.html">Pida su página gratis</a></p></div></section>"""


# ------------------------------------------------------------- SALES LIST
# Request page for a one-page list of recent sales near the visitor (J.R., 11/5/2026).
# Reached only by a QR code in J.R.'s guides; not in the menu. J.R. emails the list himself.
def page_sales_list(T=None):
    """English and (since 11/30/2026, J.R. approved 11/29) Spanish. The list itself is in English."""
    if T and T["lang"] == "es":
        fields = ('<input type="hidden" name="request" value="saleslist"><input type="hidden" name="idioma" value="es">'
                  + '<div class="two">' + field("name", "Su nombre", req=True) + field("email", "Correo electrónico", "email", req=True) + '</div>'
                  + '<div class="pair">' + field("street", "Dirección de su casa (calle)", req=True) + field("city", "Pueblo", req=True) + '</div>'
                  + '<p class="fine">También recibirá mi boletín mensual, Entre Vecinos, en español. Puede cancelarlo cuando quiera. '
                    'Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.</p>')
        form = mail_form(T, "es", "Solicitud: Lista de ventas (español)", fields, "Envíeme la lista", "sl-form",
                         ok="Gracias. Recibí su solicitud. Se la envío yo mismo por correo electrónico, por lo general en un día.")
        return guide_top("", "Gratis, de J.R. Grimaldo", "Una lista de ventas recientes cerca de usted",
                         "Casas parecidas a la suya que se vendieron cerca de usted, con los precios reales. Se la envío yo mismo por correo electrónico, por lo general en un día. La lista está en inglés.", form) + """
<section class="alt"><div class="wrap"><p class="glong">Le envío una lista de una página con casas parecidas a la suya que se vendieron cerca de usted, con los precios reales de venta. No es un cálculo, sin presión y sin costo.</p>""" + again_btn("Envíeme la lista") + """</div></section>"""
    fields = ('<input type="hidden" name="request" value="saleslist">'
              + '<div class="two">' + field("name", "Your name", req=True) + field("email", "Email", "email", req=True) + '</div>'
              + '<div class="pair">' + field("street", "Home address (street)", req=True) + field("city", "Town", req=True) + '</div>'
              + '<p class="fine">You\'ll also get my monthly newsletter, Front Porch Notes. You can stop it any time. I never sell your information. I use it only to answer you and to send what you asked for.</p>')
    form = mail_form(EN, "en", "Sales list request from jrREsales.com", fields, "Send me the list", "sl-form",
                     ok="Thank you. I got your request. I'll email it to you myself, usually within a day.")
    return guide_top("", "Free, from J.R. Grimaldo", "A list of recent sales near you",
                     "Similar homes that sold near you, with the real sold prices. I'll email it to you myself, usually within a day.", form) + """
<section class="alt"><div class="wrap"><p class="glong">I'll send you a one-page list of similar homes that sold near you, with the real sold prices. No estimate, no pressure, no cost.</p>""" + again_btn("Send me the list") + """</div></section>"""


# ------------------------------------------------------------- POST YOUR HOME (FSBO PAGE REQUEST)
# J.R., 11/14/2026: the FSBO Guide offers owners selling on their own a free page for their home on
# jrREsales.com, with THEIR photos, price and phone number. This is the request form. English only.
# Linked from fsbo-guide-info.html; not in the menu. File name is fixed: post-your-home.html.
# The weekly sign-up check expects the subject "FSBO page request from jrREsales.com".
# Required checkbox on the request form. The Formspree email (permission = yes) is the owner's
# written permission; J.R. keeps it. Brokerage name comes from BRAND, so it changes on 1/1/2027.
POST_HOME_PERMISSION = ("I give J.R. Grimaldo and " + BRAND["brokerage"] + " permission to post my home on jrREsales.com "
                        "as a courtesy. I understand he does not represent me.")

POST_HOME_PERMISSION_ES = ("Le doy permiso a J.R. Grimaldo y a " + BRAND["brokerage"] + " para publicar mi casa en jrREsales.com "
                           "como cortesía. Entiendo que él no me representa.")

def page_post_home(T=None):
    """English and (since 11/30/2026, J.R. asked for it) Spanish. Same Formspree form; Spanish adds idioma=es."""
    if T and T["lang"] == "es":
        fields = ('<input type="hidden" name="request" value="fsbopage"><input type="hidden" name="idioma" value="es">'
                  + '<div class="two">' + field("name", "Su nombre", req=True) + field("phone", "Celular (para textos)", "tel", req=True) + '</div>'
                  + field("email", "Correo electrónico", "email", req=True)
                  + '<div class="pair">' + field("street", "Dirección de su casa (calle)", req=True) + field("city", "Pueblo", req=True) + '</div>'
                  + field("price", "Precio que pide", req=True)
                  + '<div class="three nums">' + field("beds", "Recámaras") + field("baths", "Baños") + field("sqft", "Pies cuadrados") + '</div>'
                  + field("description", "Una descripción corta de su casa", textarea=True)
                  + '<p class="fine">Fotos: después de enviar esto, le mando un texto para recibir sus fotos.</p>'
                  + '<label class="consent"><input type="checkbox" name="permission" value="yes" required>'
                  + '<span>' + esc(POST_HOME_PERMISSION_ES) + '</span></label>'
                  + '<p class="fine">También recibirá mi boletín mensual, Entre Vecinos, en español. Puede cancelarlo cuando quiera. '
                    'Nunca vendo su información. La uso solo para contestarle y enviarle lo que pidió.</p>')
        form = mail_form(T, "es", "FSBO page request from jrREsales.com (español)", fields, "Publique mi casa", "fp-form",
                         ok="Gracias. Recibí su solicitud. Le mando un texto yo mismo, por lo general en un día, para recibir sus fotos.")
        gets = ["Una página para su casa en jrREsales.com, con sus fotos y su precio.",
                "Su número de teléfono en la página, no el mío. Los compradores le llaman directamente a usted.",
                "Es gratis. Sin compromiso.",
                "¿Quiere que la quite? Envíeme un texto, y la quito."]
        return guide_top("", "Gratis, para dueños que venden por su cuenta", "Publique su casa en mi página web",
                         "Llene esto. Le mando un texto para recibir sus fotos.", form,
                         gets, "Lo que recibe") + f"""
<section class="alt"><div class="wrap"><h2>Cómo funciona</h2>
<p class="glong">Envíe el formulario. Le mando un texto para recibir sus fotos. Le muestro la página antes de publicarla.</p>
<p class="glong">¿Preguntas? Envíeme un texto al {SITE["phone"]}. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje. Hablo español.</p>
<p class="glong">J.R. Grimaldo, Profesional de Bienes Raíces, {esc(BRAND["brokerage"])}.</p>{again_btn("Publique mi casa")}</div></section>"""
    fields = ('<input type="hidden" name="request" value="fsbopage">'
              + '<div class="two">' + field("name", "Your name", req=True) + field("phone", "Cell phone (for texts)", "tel", req=True) + '</div>'
              + field("email", "Email", "email", req=True)
              + '<div class="pair">' + field("street", "Home address (street)", req=True) + field("city", "Town", req=True) + '</div>'
              + field("price", "Asking price", req=True)
              + '<div class="three nums">' + field("beds", "Beds") + field("baths", "Baths") + field("sqft", "Square feet") + '</div>'
              + field("description", "A short description of your home", textarea=True)
              + '<p class="fine">Photos: after you send this, I\'ll text you to collect them.</p>'
              + '<label class="consent"><input type="checkbox" name="permission" value="yes" required>'
              + '<span>' + esc(POST_HOME_PERMISSION) + '</span></label>'
              + '<p class="fine">You\'ll also get my monthly newsletter, Front Porch Notes. You can stop it any time. I never sell your information. I use it only to answer you and to send what you asked for.</p>')
    form = mail_form(EN, "en", "FSBO page request from jrREsales.com", fields, "Post my home", "fp-form",
                     ok="Thank you. I got your request. I'll text you myself, usually within a day, to collect your photos.")
    gets = ["A page for your home on jrREsales.com, with your photos and your price.",
            "Your phone number on the page, not mine. Buyers contact you directly.",
            "It's free. No strings.",
            "Want it taken down? Text me, and I'll take it down."]
    return guide_top("", "Free, for owners selling on their own", "Post your home on my website",
                     "Fill this in. I'll text you to collect your photos.", form,
                     gets, "What you get") + f"""
<section class="alt"><div class="wrap"><h2>How it works</h2>
<p class="glong">Send the form. I'll text you to collect your photos. I'll show you the page before it goes up.</p>
<p class="glong">Questions? Text me at {SITE["phone"]}. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.</p>
<p class="glong">J.R. Grimaldo, Real Estate Professional, {esc(BRAND["brokerage"])}.</p>{again_btn("Post my home")}</div></section>"""


# ------------------------------------------------------------- OWNER HOME PAGES (fsbo/<slug>.html)
# Courtesy pages for owners selling on their own (J.R., 11/16/2026; Rick Markowski OK'd as a courtesy
# advertisement). Rules: the OWNER's phone (Text and Call), never J.R.'s phone; no forms; no valuation link;
# describe the house, never the buyer or neighbors (fair housing). Live only after the owner approves the
# preview; remove the entry when the home sells, lists with an agent, or the owner asks.
# Each entry: slug, street, town, price, beds, baths, sqft, desc, desc_es (optional Spanish description), owner_name, owner_phone (10 digits),
# photos (file names in src/assets/fsbo/<slug>/), permission_on (date of the Formspree email with permission = yes).
OWNER_HOMES = []

OWNER_DISCLAIMER = ("Posted as a courtesy. This home is for sale by its owner. I don't represent the seller, I'm not the "
                    "listing agent, and I'm not paid for this page. Please contact the owner directly with any questions "
                    "or offers. The owner provided the details and photos, and I haven't verified them. Posted with the "
                    "owner's written permission.")

OWNER_DISCLAIMER_ES = ("Publicada como cortesía. El dueño vende esta casa por su cuenta. Yo no represento al vendedor, no soy el "
                       "agente de la propiedad, y no me pagan por esta página. Comuníquese directamente con el dueño para cualquier "
                       "pregunta u oferta. El dueño dio los datos y las fotos, y yo no los he verificado. Publicada con el permiso "
                       "por escrito del dueño.")

def page_owner_home(h, photo_prefix="../assets/fsbo/", es=False):
    """es=True: Spanish labels (J.R., 11/30/2026). The description uses desc_es if given, else the owner's own words."""
    ph = h["owner_phone"]
    pretty = f"{ph[0:3]}-{ph[3:6]}-{ph[6:10]}"
    if es:
        L = dict(beds="recámaras", baths="baños", sqft="pies cuadrados", kick="Se vende por el dueño",
                 contact="Comuníquese con el dueño", text="Enviar texto a", call="Llamar a", photo="Foto {n} de {s}",
                 disc=OWNER_DISCLAIMER_ES, role="Profesional de Bienes Raíces")
        desc_txt = h.get("desc_es") or h.get("desc", "")
    else:
        L = dict(beds="beds", baths="baths", sqft="square feet", kick="For sale by owner",
                 contact="Contact the owner", text="Text", call="Call", photo="Photo {n} of {s}",
                 disc=OWNER_DISCLAIMER, role="Real Estate Professional")
        desc_txt = h.get("desc", "")
    facts = " · ".join(x for x in [
        f'{h["beds"]} {L["beds"]}' if h.get("beds") else "", f'{h["baths"]} {L["baths"]}' if h.get("baths") else "",
        f'{h["sqft"]} {L["sqft"]}' if h.get("sqft") else ""] if x)
    photos = "".join(f'<img src="{photo_prefix}{h["slug"]}/{esc(f)}" alt="{esc(L["photo"].format(n=i + 1, s=h["street"]))}" width="1200" height="800">'
                     for i, f in enumerate(h.get("photos", [])))
    desc = "".join(f"<p>{esc(x)}</p>" for x in desc_txt.split("\n") if x.strip())
    first = h["owner_name"].split()[0]
    return f"""
<section><div class="wrap">
<p class="kick">{L["kick"]}</p>
<h1>{esc(h["street"])}, {esc(h["town"])}, SC</h1>
<p class="oh-price">{esc(h["price"])}</p>
<p class="oh-facts">{esc(facts)}</p>
<div class="oh-photos">{photos}</div>
{desc}
<div class="oh-owner"><p class="kick">{L["contact"]}</p>
<p><b>{esc(h["owner_name"])}</b></p>
<p class="oh-phone">{pretty}</p>
<a class="btn" href="sms:+1{ph}">{L["text"]} {esc(first)}</a><a class="btn quiet" href="tel:+1{ph}">{L["call"]} {esc(first)}</a></div>
<div class="oh-disc"><p>{esc(L["disc"])}</p><p>J.R. Grimaldo, {L["role"]} · {esc(BRAND["brokerage"])}</p></div>
</div></section>"""

def owner_layout(h, photo_prefix="../assets/fsbo/", es=False):
    """Full owner page: the usual layout, minus J.R.'s phone/email links and the footer sign-up form.
    Each home gets two pages in the same folder: fsbo/<slug>.html (English) and fsbo/<slug>-es.html (Spanish),
    linked by the English/Español button like the rest of the site (J.R., 11/30/2026)."""
    import re as _re
    if es:
        OT = dict(ES, dir_prefix="fsbo/", nav=[("../es/" + x, l) for x, l in ES["nav"]],
                  foot_links=[("es/" + x, l) for x, l in ES["foot_links"]])
        name, other = h["slug"] + "-es.html", h["slug"] + ".html"
        title = f'{h["street"]}, {h["town"]}, SC – Se vende por el dueño'
        desc = f'Se vende por el dueño: {h["street"]}, {h["town"]}, SC. {h["price"]}. Comuníquese directamente con el dueño.'
    else:
        OT = dict(EN, dir_prefix="fsbo/", nav=[("../" + x, l) for x, l in EN["nav"]])
        name, other = h["slug"] + ".html", h["slug"] + "-es.html"
        title = f'{h["street"]}, {h["town"]}, SC – For Sale by Owner'
        desc = f'For sale by owner: {h["street"]}, {h["town"]}, SC. {h["price"]}. Contact the owner directly.'
    html = layout(OT, name, title, page_owner_home(h, photo_prefix, es), other, desc)
    if es:
        html = html.replace('<a class="brand" href="../index.html">', '<a class="brand" href="../es/index.html">')
        html = html.replace('<a href="../privacy.html">Privacidad</a>', '<a href="../es/privacy.html">Privacidad</a>')
    html = _re.sub(r'<ul class="f-contact">.*?</ul>', "", html, flags=_re.S)
    # No hidden business card for Google either: it carries J.R.'s phone.
    html = _re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", html, flags=_re.S)
    fs = footer_signup(OT)
    if fs:
        html = html.replace(fs, "")
    return html


# ------------------------------------------------------------- BUYER'S GUIDE (UNLISTED)
# J.R. sends this link himself to friends, family, past clients and their referrals (11/6/2026).
# Not in the menu, home page, Free Guides & Books, or sitemap; noindex. PDF: /assets/buyers-guide.pdf
# (fixed name; later versions replace the file).
BUYERS_GUIDE_INTRO = "Thinking about buying a home? This short guide walks you through every step, from the first showing to the day you get the keys."
BUYERS_GUIDE_PARTS = [
    ("Part 1: Getting Ready to Buy", "How you'll pay: a loan or cash. Talking to a lender. The costs to plan for besides the down payment. The buyer agreement, how I'm compensated, and your wish list."),
    ("Part 2: Finding Your Home", "Getting new listings by email, sending me the homes you like, keeping notes as we tour, and what to look at on a showing."),
    ("Part 3: From Offer to Closing", "Deciding what to offer, the seller's disclosure form, earnest money, due diligence, inspections and repairs, the appraisal, why to hold off on new credit, and closing day."),
]
BUYERS_GUIDE = {"title": "Buying Your Home, Step by Step", "cover": "assets/buyers-guide-cover.jpg", "pdf": "assets/buyers-guide.pdf"}

def page_buyers_guide():
    """Opens right away, no form, no email (J.R., 12/20/2026). Still unlisted: J.R. shares the link himself."""
    gid, pdf = "buyers-guide", BUYERS_GUIDE["pdf"]
    cover = ""
    if (SRC / BUYERS_GUIDE["cover"]).exists():
        cover = (f'<a href="{pdf}" target="_blank" rel="noopener" class="gopen" data-guide="{gid}">'
                 f'<img src="{BUYERS_GUIDE["cover"]}" alt="Cover of the guide Buying Your Home, Step by Step" width="400" height="518"></a>')
    p_html = "".join(f'<div><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in BUYERS_GUIDE_PARTS)
    top_btn = f'<p class="gopenp">{open_btn(pdf, "Open the guide now", gid)}</p>'
    return guide_top(cover, "Free Buyer's Guide", BUYERS_GUIDE["title"], GUIDE_LINE_EN, top_btn) + f"""
<section class="alt"><div class="wrap"><h2>What's inside</h2>
<p class="glong">{esc(BUYERS_GUIDE_INTRO)}</p>
<div class="truths">{p_html}</div><p class="gagain">{open_btn(pdf, "Open the guide now", gid, big=False)}</p></div></section>"""

# ------------------------------------------------------------- REPLY PAGE
# Opened from the "tap_to_reply" link in each Formspree email. Everything
# about the visitor rides after the # in the link, so it never reaches a
# server. Not linked from the site and hidden from search engines.
# Edit the notes in NOTES below.
REPLY_HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Reply – J.R. Grimaldo</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap">
<link rel="stylesheet" href="assets/site.css">
<style>
.rp{padding-block:28px 48px}
.rp h1{font-size:1.6rem;margin-bottom:.2em}
.rp .who{color:var(--ink-2);margin-bottom:22px}
.rp .acts{display:grid;gap:12px;max-width:520px;margin-bottom:26px}
.rp .acts .btn{text-align:center;font-size:1.15rem;padding:18px 20px}
.rp .acts .btn[aria-disabled=true]{opacity:.45;pointer-events:none}
.rp h2{font-size:1.05rem;margin:22px 0 8px}
.rp pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:1rem;background:var(--stone);border-radius:10px;padding:14px 16px;max-width:620px;margin:0}
.rp .tog{display:flex;gap:8px;margin-bottom:18px}
.rp .tog button{font:inherit;padding:8px 14px;border-radius:999px;border:1.5px solid var(--ridge);background:#fff;color:var(--ridge);cursor:pointer}
.rp .tog button[aria-pressed=true]{background:var(--ridge);color:#fff}
</style></head>
<body>
<main class="wrap rp">
  <h1 id="h">Reply</h1>
  <p class="who" id="who"></p>
  <div class="tog" role="group" aria-label="Language">
    <button type="button" data-l="en">English</button>
    <button type="button" data-l="es">Español</button>
  </div>
  <div class="acts">
    <a class="btn" id="sms" href="#">Text</a>
    <a class="btn quiet" id="mail" href="#">Email</a>
  </div>
  <p id="tip" style="font-weight:600;color:#8a5a00;white-space:pre-line" hidden></p>
  <h2>Text message</h2><pre id="tx"></pre>
  <h2>Email</h2><pre id="em"></pre>
</main>
<script>
var NOTES={
 en:{
  v:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I got your home value request for {addr}. I'm pulling the recent sales near you now, and you'll have your valuation by email within one business day. Any questions in the meantime, just text me here. - J.R.",
     subj:"Your home value request for {addr}",
     mail:"Hi {first},\n\nThank you for asking me to value your home at {addr}. I got your request, and I'm on it.\n\nI'm a licensed South Carolina Real Estate Professional, and I prepare every valuation myself. I'll look at the recent sales near you and at your home's details, then send you a written valuation within one business day, with the sales I used so you can see the reasoning. It's my opinion of value as a Real Estate agent, not an appraisal.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you'd like to talk sooner, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  n:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. Thanks for signing up for my newsletter. It comes once a month. If you ever have a question about your home, just text me here. - J.R.",
     subj:"Thanks for signing up for my newsletter",
     mail:"Hi {first},\n\nThank you for signing up for my monthly newsletter. You're on the list, and the next issue will come to this email address.\n\nIf you ever have a question about your home or the market, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  b:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I got your book request from my website. It goes in the mail in the next few days. If you ever want to talk about your home, just text me here. - J.R.",
     subj:"Your free book request",
     mail:"Hi {first},\n\nThank you for asking. I got your request, and it will go in the mail to {addr} in the next few days.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nNo strings attached. If you ever want to talk about selling or buying a home, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  g:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. Thanks for asking for my Seller's Guide. Here it is: https://jrREsales.com/assets/sellers-guide.pdf - J.R.",
     subj:"Your Seller's Guide: Selling Your Home, Step by Step",
     mail:"Hi {first},\n\nThank you for asking for my Seller's Guide, \"Selling Your Home, Step by Step.\" You can open or save it here:\n\nhttps://jrREsales.com/assets/sellers-guide.pdf\n\nIt walks through a home sale from getting ready to list all the way to closing day.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you have a question about your own home, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  f:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I just emailed you the guide you asked for. - J.R.",
     subj:"The guide you asked for",
     mail:"Hi {first},\n\nHere's the guide you asked for, plus two things that go with it:\n\n1. Selling Your Home on Your Own, Step by Step.\nhttps://jrREsales.com/assets/fsbo-guide.pdf\n\n2. The South Carolina disclosure form. You must give this to the buyer before you both sign a contract.\nhttps://jrREsales.com/assets/sc-disclosure-form.pdf\n\n3. A one-page showing checklist for your fridge.\nhttps://jrREsales.com/assets/fsbo-showing-checklist.pdf\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you have a question, or you'd like a list of recent sales near you, just ask. No cost, no strings. Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.\n\nBest of luck with your sale."},
  y:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I just emailed you the guide you asked for. - J.R.",
     subj:"The guide you asked for",
     mail:"Hi {first},\n\nHere's the guide you asked for: Buying Your Home, Step by Step.\nhttps://jrREsales.com/assets/buyers-guide.pdf\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you have a question, or you're ready to start looking, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  p:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I got your request to post your home on my website. Please text me your photos here, as many as you like. - J.R.",
     subj:"Your free page on jrREsales.com",
     tip:"Before you send: open the Formspree email. Check the price, beds, baths, square feet and description.",
     mail:"Hi {first},\n\nThank you for asking me to post your home at {addr} on my website. I got your request.\n\nNext step: text me your photos at 864-381-2326, as many as you like. I'll make the page with your photos, your price and your phone number, so buyers contact you directly. I'll show it to you before it goes up.\n\nIt's free, with no strings. If you ever want it taken down, just text me.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you have a question, text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  s:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I just emailed you the list of recent sales near {addr}. - J.R.",
     subj:"Recent sales near {addr}",
     tip:"Before you send: attach the one-page sales list for this address.",
     mail:"Hi {first},\n\nHere's the list of recent sales near {addr} that you asked for. It's attached. These are similar homes that sold nearby, with the real sold prices.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nIf you have a question about any of them, just ask. Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message."},
  c:{text:"Hi {first}, this is J.R. Grimaldo with NorthGroup Real Estate. I got your message from my website. What's a good time to talk? You can also reach me right here by text. - J.R.",
     subj:"Thanks for reaching out",
     mail:"Hi {first},\n\nThank you for your message. I got it and wanted you to know right away.\n\nYou'll also get my monthly newsletter, Front Porch Notes. If you'd rather not, just reply and let me know.\n\nWhat's a good time to talk? Text me at 864-381-2326. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message. You can also simply reply to this email."}},
 es:{
  v:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Recibí su solicitud de valuación para {addr}. Ya estoy revisando las ventas recientes cerca de usted, y tendrá su valuación por correo en un día hábil. Si tiene alguna pregunta, escríbame aquí. - J.R.",
     subj:"Su solicitud de valuación para {addr}",
     mail:"Hola {first}:\n\nGracias por pedirme la valuación de su casa en {addr}. Recibí su solicitud y ya estoy trabajando en ella.\n\nSoy Profesional de Bienes Raíces con licencia en Carolina del Sur y preparo cada valuación personalmente. Voy a revisar las ventas recientes cerca de usted y los detalles de su casa, y le enviaré una valuación por escrito en un día hábil, con las ventas que usé para que vea el razonamiento. Es mi opinión de valor como agente de bienes raíces, no un appraisal (el informe de valor que pide el banco).\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSi prefiere hablar antes, envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  n:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Gracias por inscribirse a mi boletín. Sale una vez al mes. Si algún día tiene una pregunta sobre su casa, escríbame aquí. - J.R.",
     subj:"Gracias por inscribirse a mi boletín",
     mail:"Hola {first}:\n\nGracias por inscribirse a mi boletín mensual. Ya está en la lista, y el próximo boletín le llegará a este correo.\n\nSi algún día tiene una pregunta sobre su casa o el mercado, envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  b:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Recibí su solicitud de libro desde mi página web. Sale por correo en los próximos días. Si algún día quiere hablar de su casa, escríbame aquí. - J.R.",
     subj:"Su solicitud de libro gratis",
     mail:"Hola {first}:\n\nGracias por pedirlo. Recibí su solicitud, y saldrá por correo a {addr} en los próximos días.\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSin compromiso. Si algún día quiere hablar de vender o comprar una casa, envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  g:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Gracias por pedir mi guía para vendedores. Aquí la tiene: https://jrREsales.com/assets/guia-vendedores.pdf - J.R.",
     subj:"Su guía para vendedores: Cómo vender su casa, paso a paso",
     mail:"Hola {first}:\n\nGracias por pedir mi guía para vendedores, \"Cómo vender su casa, paso a paso\". Puede abrirla o guardarla aquí:\n\nhttps://jrREsales.com/assets/guia-vendedores.pdf\n\nLe explica toda la venta, desde que prepara su casa hasta el día del cierre.\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSi tiene alguna pregunta sobre su casa, envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  y:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Le acabo de enviar por correo la guía que me pidió. - J.R.",
     subj:"La guía que me pidió",
     mail:"Hola {first}:\n\nAquí está la guía que me pidió: Buying Your Home, Step by Step (Cómo comprar su casa, paso a paso). La guía está en inglés.\nhttps://jrREsales.com/assets/buyers-guide.pdf\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSi tiene alguna pregunta, o ya está listo para empezar a buscar, envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  f:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Le acabo de enviar por correo la guía que me pidió. - J.R.",
     subj:"La guía que me pidió",
     mail:"Hola {first}:\n\nAquí está la guía que me pidió, y dos cosas que van con ella. Los tres documentos están en inglés.\n\n1. Selling Your Home on Your Own, Step by Step (Cómo vender su casa por su cuenta, paso a paso).\nhttps://jrREsales.com/assets/fsbo-guide.pdf\n\n2. El formulario de divulgación de Carolina del Sur. Debe entregárselo al comprador antes de que los dos firmen un contrato.\nhttps://jrREsales.com/assets/sc-disclosure-form.pdf\n\n3. Una lista de una página para las visitas, para su refrigerador.\nhttps://jrREsales.com/assets/fsbo-showing-checklist.pdf\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSi tiene alguna pregunta, o quiere una lista de ventas recientes cerca de usted, solo pregúnteme. Sin costo y sin compromiso. Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje.\n\nLe deseo mucha suerte con su venta."},
  s:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Le acabo de enviar por correo la lista de ventas recientes cerca de {addr}. - J.R.",
     subj:"Ventas recientes cerca de {addr}",
     tip:"Before you send: attach the one-page sales list for this address.",
     mail:"Hola {first}:\n\nAquí está la lista de ventas recientes cerca de {addr} que me pidió. Va adjunta. Son casas parecidas que se vendieron cerca, con los precios reales de venta. La lista está en inglés.\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\nSi tiene alguna pregunta, solo pregúnteme. Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje."},
  c:{text:"Hola {first}, le saluda J.R. Grimaldo de NorthGroup Real Estate. Recibí su mensaje desde mi página web. ¿A qué hora le queda bien que hablemos? También puede escribirme aquí. - J.R.",
     subj:"Gracias por comunicarse",
     mail:"Hola {first}:\n\nGracias por su mensaje. Lo recibí y quería avisarle de inmediato.\n\nTambién recibirá mi boletín mensual, Entre Vecinos, en español. Si prefiere no recibirlo, solo responda a este correo y dígamelo.\n\n¿A qué hora le queda bien que hablemos? Envíeme un texto al 864-381-2326. Es la forma más rápida de comunicarse conmigo. Si prefiere llamar y no contesto, por favor deje un mensaje. También puede simplemente responder a este correo."}}
};
var q=new URLSearchParams(location.hash.slice(1));
var d={t:['c','b','n','g','f','s','y','p'].indexOf(q.get('t'))>=0?q.get('t'):'v',l:q.get('l')==='es'?'es':'en',n:q.get('n')||'',p:(q.get('p')||'').replace(/[^0-9+]/g,''),e:q.get('e')||'',a:q.get('a')||''};
var first=(d.n.split(/\s+/)[0]||'').replace(/^./,function(c){return c.toUpperCase();});
function fill(s){return s.replace(/\{first\}/g,first||(d.l==='es'?'':'there')).replace(/\{addr\}/g,d.a||(d.l==='es'?'su casa':'your home')).replace(/^Hola :/,'Hola:').replace(/^Hola ,/,'Hola,');}
function show(){
  var N=NOTES[d.l][d.t]||NOTES.en[d.t],tx=fill(N.text),sj=fill(N.subj),bd=fill(N.mail);
  document.documentElement.lang=d.l;
  document.getElementById('h').textContent=(d.l==='es'?'Responder a ':'Reply to ')+(d.n||'?');
  document.getElementById('who').textContent=[d.t==='v'?(d.l==='es'?'Solicitud de valuación':'Home value request'):d.t==='b'?(d.l==='es'?'Solicitud de libros':'Book request'):d.t==='n'?(d.l==='es'?'Inscripción al boletín':'Newsletter sign-up'):d.t==='g'?(d.l==='es'?'Guía del vendedor':"Seller's Guide request"):d.t==='f'?'FSBO Guide request':d.t==='s'?'Sales list request':d.t==='y'?"Buyer's Guide request":d.t==='p'?'FSBO page request':(d.l==='es'?'Mensaje':'Message'),d.a,d.p,d.e].filter(Boolean).join(' · ');
  var tp=document.getElementById('tip');if(N.tip){tp.textContent=N.tip;tp.hidden=false;}else{tp.hidden=true;}
  document.getElementById('tx').textContent=tx;
  document.getElementById('em').textContent='Subject: '+sj+'\n\n'+bd;
  var s=document.getElementById('sms'),m=document.getElementById('mail');
  s.textContent=(d.l==='es'?'Enviar texto a ':'Text ')+(first||'');
  m.textContent=(d.l==='es'?'Enviar correo a ':'Email ')+(first||'');
  if(d.p){var num=d.p.length===10?'+1'+d.p:d.p;s.href='sms:'+num+'?&body='+encodeURIComponent(tx);s.removeAttribute('aria-disabled');}
  else{s.href='#';s.setAttribute('aria-disabled','true');s.textContent=d.l==='es'?'Sin teléfono':'No phone number given';}
  if(d.e){m.href='mailto:'+d.e.replace(/[^A-Za-z0-9@._+-]/g,'')+'?subject='+encodeURIComponent(sj)+'&body='+encodeURIComponent(bd);m.removeAttribute('aria-disabled');}
  else{m.href='#';m.setAttribute('aria-disabled','true');}
  document.querySelectorAll('.tog button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===d.l?'true':'false');});
}
document.querySelectorAll('.tog button').forEach(function(b){b.addEventListener('click',function(){d.l=b.dataset.l;show();});});
show();
</script>
</body></html>"""

FAVICON ='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#213746"/><path d="M12 40 L24 24 L32 32 L42 18 L52 40 Z" fill="#b98a2c"/><rect x="12" y="42" width="40" height="6" fill="#e9eef1"/></svg>'

# W7 (J.R. 11/13/2026): titles about 60 characters, descriptions about 160, important words first. No REALTOR® (W4).
META_EN = {
 "land-guide.html": ("Free Guide: Selling Land in the Upstate SC – J.R. Grimaldo",
   "Free 7-page guide to selling land in Landrum, Campobello, Inman and the Upstate SC, from J.R. Grimaldo: what buyers check, papers to gather, pricing, and who to call. No email needed."),
 "index.html": ("Sell Your Home in Landrum & the Upstate SC – J.R. Grimaldo",
   "Selling in Landrum or the Upstate SC? J.R. Grimaldo, Real Estate Professional since 2016, prepares a free written home valuation himself within one business day."),
 "home-value.html": ("What's My Home Worth? Free Home Valuation – J.R. Grimaldo",
   "Find out what your Upstate SC home is worth. J.R. Grimaldo prepares a free written valuation himself, from recent sales near you, within one business day."),
 "listings.html": ("My Listings – J.R. Grimaldo, Real Estate Professional",
   "Homes for sale now with J.R. Grimaldo, Real Estate Professional, in Landrum and the Upstate SC."),
 "sold.html": ("Sold Homes – J.R. Grimaldo, Real Estate Professional",
   "{n} homes sold and bought since 2016 in Greer, Taylors, Inman, Landrum, and across the Upstate SC. {r} families came back to work with J.R. again."),
 "about.html": ("About J.R. Grimaldo – Real Estate Professional, Landrum SC",
   "Meet J.R. Grimaldo, a licensed South Carolina Real Estate Professional in Landrum since 2016. Quality over quantity and quick replies. Hablo español."),
 "reviews.html": ("Client Reviews – J.R. Grimaldo, Real Estate Professional",
   "What clients say about selling and buying homes with J.R. Grimaldo, Real Estate Professional, in Landrum and the Upstate SC."),
 "free-books.html": ("Free Guides & Books on Selling Your Home – J.R. Grimaldo",
   "Free guides and books on selling your home from J.R. Grimaldo in Landrum, SC: an 8-page Seller's Guide that opens right away and two printed books by mail. No cost."),
 "newsletter.html": ("Monthly Newsletter, Front Porch Notes – J.R. Grimaldo",
   "Free monthly email: what homes sold for in Landrum and nearby Upstate SC towns, whether sales are up or down, and where mortgage rates stand."),
 "contact.html": ("Contact J.R. Grimaldo, Real Estate Professional",
   "Text J.R. Grimaldo at 864-381-2326. It's the fastest way to reach him. If you call and he doesn't pick up, leave a message. Landrum and Upstate SC Real Estate."),
 "sellers-guide.html": ("Free Seller's Guide: Sell Your Home Step by Step",
   "Free 8-page Seller's Guide from J.R. Grimaldo in Landrum, SC: getting ready to list, showings, and the road from offer to closing. Free, no email needed."),
 "fsbo-guide.html": ("Free FSBO Guide: Sell Your Home on Your Own – J.R. Grimaldo",
   "Selling your home yourself in South Carolina? A free 8-page guide from J.R. Grimaldo: pricing, showings, the disclosure form, and closing. Free, no email needed."),
 "fsbo-guide-info.html": ("Free FSBO Guide: Sell Your Home on Your Own – J.R. Grimaldo",
   "Selling your home yourself in SC? A free 8-page guide: pricing, showings, the disclosure form, and closing. Opens right away, with the state disclosure form."),
 "sales-list.html": ("Recent Sales Near You, Free List – J.R. Grimaldo",
   "Get a free one-page list of similar homes that sold near you, with the real sold prices, from J.R. Grimaldo. No estimate, no pressure, no cost."),
 "post-your-home.html": ("Selling on Your Own? Post Your Home Free – J.R. Grimaldo",
   "Selling your home yourself in the Upstate SC? J.R. Grimaldo will post it free on jrREsales.com, with your photos, price and phone number. Buyers contact you."),
 "buyers-guide.html": ("Free Buyer's Guide: Buy Your Home Step by Step",
   "A free 8-page guide to buying a home in the Upstate SC, from J.R. Grimaldo, Real Estate Professional. Opens right away."),
 "privacy.html": ("Privacy – J.R. Grimaldo, Real Estate Professional",
   "What jrREsales.com collects, why, and how to unsubscribe. J.R. Grimaldo, Real Estate Professional, NorthGroup Real Estate, Landrum, SC."),
 "free-book-expired.html": ("Free Book for Owners Whose Home Didn't Sell – J.R. Grimaldo",
   "Free book \"Expired!?\" for owners whose home was listed and didn't sell: why it happens and what to change. Mailed to you by J.R. Grimaldo, Landrum, SC."),
 "free-book-sell-fast.html": ("Free Book: How to Sell Homes Fast for Top Dollar",
   "For homeowners thinking about selling: how to get your home ready, find buyers, and negotiate the best price. Free, mailed to you by J.R. Grimaldo."),
}
META_ES = {
 "land-guide.html": ("Guía gratis: Cómo vender su terreno en el Upstate – J.R. Grimaldo",
   "Guía gratis de 7 páginas para vender su terreno en Landrum, Campobello, Inman y el Upstate, de J.R. Grimaldo: lo que revisan los compradores, papeles, precio y a quién llamar. Sin dar su correo."),
 "index.html": ("Venda su casa en Landrum y el Upstate – J.R. Grimaldo",
   "¿Piensa vender en el Upstate? J.R. Grimaldo, Profesional de Bienes Raíces desde 2016, le prepara una valuación gratis por escrito en un día hábil. Hablo español."),
 "home-value.html": ("¿Cuánto vale mi casa? Valuación gratis – J.R. Grimaldo",
   "¿Cuánto vale su casa en el Upstate? J.R. Grimaldo le prepara una valuación gratis por escrito, con las ventas recientes cerca de usted, en un día hábil."),
 "listings.html": ("Mis propiedades – J.R. Grimaldo",
   "Casas en venta ahora con J.R. Grimaldo, Profesional de Bienes Raíces, en Landrum y el Upstate de Carolina del Sur. Hablo español."),
 "sold.html": ("Casas vendidas – J.R. Grimaldo",
   "{n} casas vendidas y compradas desde 2016 en Greer, Taylors, Inman, Landrum y todo el Upstate, con los precios reales. {r} familias volvieron a trabajar con J.R."),
 "about.html": ("Sobre J.R. Grimaldo – Bienes raíces en Landrum, SC",
   "Conozca a J.R. Grimaldo, Profesional de Bienes Raíces con licencia en Carolina del Sur desde 2016, en Landrum. Respuestas rápidas. Hablo español."),
 "reviews.html": ("Reseñas de clientes – J.R. Grimaldo",
   "Lo que dicen los clientes de vender y comprar casas con J.R. Grimaldo, Profesional de Bienes Raíces, en el Upstate de Carolina del Sur."),
 "free-books.html": ("Guías y libros gratis para vender su casa – J.R. Grimaldo",
   "Guías y libros gratis para vender su casa, de J.R. Grimaldo en Landrum, SC: una guía de 8 páginas en español por correo electrónico y dos libros impresos."),
 "newsletter.html": ("Boletín mensual, " + NL3.NAME_ES + " con José – J.R. Grimaldo",
   "El boletín mensual gratis de J.R. Grimaldo sobre las casas en Landrum y el Upstate de Carolina del Sur. Inscríbase por correo."),
 "contact.html": ("Contácteme – J.R. Grimaldo",
   "Envíe un texto a J.R. Grimaldo al 864-381-2326. Es la forma más rápida de comunicarse con él. Bienes raíces en Landrum y el Upstate."),
 "sellers-guide.html": ("Guía gratis para vendedores, paso a paso – J.R. Grimaldo",
   "Guía gratis de 8 páginas de J.R. Grimaldo en Landrum, SC: cómo preparar su casa, las visitas y el camino de la oferta al cierre. Gratis, sin dar su correo."),
 "sales-list.html": ("Lista gratis de ventas recientes cerca de usted – J.R. Grimaldo",
   "Una lista gratis de una página con casas parecidas a la suya que se vendieron cerca de usted, con los precios reales. De J.R. Grimaldo, Profesional de Bienes Raíces en Landrum, SC. La lista está en inglés."),
 "fsbo-guide.html": ("Guía gratis para vender su casa por su cuenta – J.R. Grimaldo",
   "¿Vende su casa por su cuenta en Carolina del Sur? Guía gratis de 8 páginas en español: el precio, las visitas, el formulario de divulgación y el cierre. Se abre enseguida, sin dar su correo."),
 "post-your-home.html": ("¿Vende por su cuenta? Publique su casa gratis – J.R. Grimaldo",
   "¿Vende su casa por su cuenta en el Upstate? J.R. Grimaldo la publica gratis en jrREsales.com, con sus fotos, su precio y su teléfono. Los compradores le llaman a usted."),
 "privacy.html": ("Privacidad – J.R. Grimaldo",
   "Qué recoge jrREsales.com, para qué y cómo cancelar la suscripción. J.R. Grimaldo, Profesional de Bienes Raíces, NorthGroup Real Estate, Landrum, SC."),
 "free-book-expired.html": ("Libro gratis si su casa no se vendió – J.R. Grimaldo",
   "Libro gratis \"Expired!?\" (en inglés) para dueños cuya casa no se vendió: por qué pasa y qué cambiar. Se lo envía por correo J.R. Grimaldo, Landrum, SC."),
 "free-book-sell-fast.html": ("Libro gratis: How to Sell Homes Fast for Top Dollar",
   "Libro gratis (en inglés) para dueños que piensan vender: cómo preparar su casa, encontrar compradores y negociar. Se lo envía por correo J.R. Grimaldo."),
}

def _meta(M, name, title, desc, n, r):
    if name in M:
        t, d = M[name]
        return t, d.replace('{n}', str(n)).replace('{r}', str(r))
    return title, desc

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    (OUT / "es").mkdir()
    for f in (SRC / "assets").iterdir():
        # Folders (owner photos in assets/fsbo/<slug>/) are copied whole.
        if f.is_dir(): shutil.copytree(f, OUT / "assets" / f.name, dirs_exist_ok=True)
        else: shutil.copy(f, OUT / "assets" / f.name)
    (OUT / "assets" / "site.css").write_text(CSS)
    (OUT / "assets" / "site.js").write_text(JS)
    (OUT / "assets" / "favicon.svg").write_text(FAVICON)
    (OUT / "reply.html").write_text(REPLY_HTML.replace('assets/site.css"', 'assets/site.css?v=' + ASSET_V + '"'))
    # IONOS used to forward jrresales.com to /defaultsite. Browsers that saved
    # that forwarding land here; send them to /index.html (not /, which those
    # browsers would bounce back here).
    # Short address for Nextdoor posts (J.R., 11/25/2026): jrREsales.com/nextdoor and /nextdoor/ go straight to the
    # Seller's Guide request page with source = nextdoor. Nextdoor strips "?src=..." from links, so posts use this.
    # The share tags copy the Seller's Guide page, so a link preview looks the same. Not in the sitemap; noindex.
    (OUT / "nextdoor").mkdir(exist_ok=True)
    _sg_t, _sg_d = META_EN["sellers-guide.html"]
    _sg_img = "https://jrREsales.com/assets/share-sellers-guide.jpg?v=" + _hl.sha1((SRC / "assets" / "share-sellers-guide.jpg").read_bytes()).hexdigest()[:8]
    (OUT / "nextdoor" / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex">'
        f'<title>{esc(_sg_t)}</title><meta name="description" content="{esc(_sg_d)}">'
        f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(_sg_t)}">'
        f'<meta property="og:description" content="{esc(_sg_d)}"><meta property="og:image" content="{_sg_img}">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta property="og:url" content="https://jrresales.com/sellers-guide.html"><link rel="canonical" href="https://jrresales.com/sellers-guide.html">'
        '<meta http-equiv="refresh" content="0; url=/sellers-guide.html?src=nextdoor">'
        '<script>location.replace("/sellers-guide.html?src=nextdoor")</script></head>'
        '<body><a href="/sellers-guide.html?src=nextdoor">Get the free Seller\'s Guide</a></body></html>')
    # Short addresses for the open-right-away guides (J.R., 11/29/2026). Not in the sitemap; noindex.
    # jrREsales.com/byowner goes to the website FSBO guide page (fsbo-guide-info.html), not the letter page.
    def _short(folder, to, lang, title, desc, img):
        (OUT / folder).mkdir(exist_ok=True)
        _img = "https://jrREsales.com/assets/" + img + "?v=" + _hl.sha1((SRC / "assets" / img).read_bytes()).hexdigest()[:8]
        (OUT / folder / "index.html").write_text(
            f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="robots" content="noindex">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}">'
            f'<meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{_img}">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:url" content="https://jrresales.com{to}"><link rel="canonical" href="https://jrresales.com{to}">'
            f'<script>location.replace("{to}"+location.search)</script>'
            f'<meta http-equiv="refresh" content="0; url={to}"></head>'
            f'<body><a href="{to}">{esc(title)}</a></body></html>')
    _short("guide", "/sellers-guide.html", "en", _sg_t, _sg_d, "share-sellers-guide.jpg")
    _short("byowner", "/fsbo-guide-info.html", "en", *META_EN["fsbo-guide-info.html"], "share-fsbo-guide.jpg")
    _short("guia", "/es/sellers-guide.html", "es", *META_ES["sellers-guide.html"], "share-guia-vendedores.jpg")
    _short("guia-fsbo", "/es/fsbo-guide.html", "es", *META_ES["fsbo-guide.html"], "share-fsbo-guide.jpg")
    _short("land", "/land-guide.html", "en", *META_EN["land-guide.html"], "share-land-guide.jpg")
    _short("terreno", "/es/land-guide.html", "es", *META_ES["land-guide.html"], "share-guia-terrenos.jpg")
    # jrREsales.com/disclosure (J.R., 12/24/2026): opens the state's seller's disclosure form right away, for the scan
    # code in the by-owner first letter (?src=letter). Counts the open in Google Analytics as open_disclosure_form with
    # the source tag, then goes to the PDF. Waits at most 2.5 seconds for Google; the form opens either way. Noindex, not in the sitemap.
    (OUT / "disclosure").mkdir(exist_ok=True)
    (OUT / "disclosure" / "index.html").write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>South Carolina seller's disclosure form</title><meta name="description" content="The South Carolina seller's disclosure form. Free, no email needed.">
<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());
(function(){
  var gone=false,s='';
  function go(){if(gone)return;gone=true;location.replace('/assets/sc-disclosure-form.pdf');}
  try{s=(new URLSearchParams(location.search).get('src')||'').trim().slice(0,60);}catch(e){}
  try{if(s)sessionStorage.setItem('jr_src',s);else s=sessionStorage.getItem('jr_src')||'';}catch(e){}
  gtag('event','open_disclosure_form',{source:s||'website',guide:'disclosure-form',event_callback:function(){setTimeout(go,150);}});
  setTimeout(go,2500);
  var g=document.createElement('script');g.async=true;g.onerror=go;g.src='https://www.googletagmanager.com/gtm.js?id=GTM-PZDSR9CG';document.head.appendChild(g);
})();
</script>
<noscript><meta http-equiv="refresh" content="0; url=/assets/sc-disclosure-form.pdf"></noscript></head>
<body style="font:18px/1.5 Georgia,serif;margin:0;padding:32px 20px;color:#1f2d36"><p>Opening the South Carolina seller's disclosure form.</p><p><a href="/assets/sc-disclosure-form.pdf" style="color:#1f4e79">If it doesn't open, tap here.</a></p></body></html>""")
    # jrREsales.com/tour (J.R., 12/24/2026): a sample video tour, for the scan code in the printed guide (?src=second-guide).
    # The video is set by TOUR_VIDEO above. Counts each visit in Google Analytics as open_tour_page with the source tag.
    # A sample of his work: no price, no for-sale wording. Noindex, not in the menu or the sitemap.
    (OUT / "tour").mkdir(exist_ok=True)
    _staged = "<p>Some photos are virtually staged and labeled that way. The furniture in those photos is digital.</p>" if TOUR_STAGED else ""
    (OUT / "tour" / "index.html").write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>See one of my video tours \u2013 J.R. Grimaldo</title><meta name="description" content="A sample video home tour by J.R. Grimaldo, Real Estate Professional.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap">
<link rel="stylesheet" href="/assets/site.css?v=@V@"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
""" .replace("@V@", ASSET_V) + GOOGLE_TAG + """
<script>(function(){var s='';try{s=(new URLSearchParams(location.search).get('src')||'').trim().slice(0,60);}catch(e){}
try{if(s)sessionStorage.setItem('jr_src',s);else s=sessionStorage.getItem('jr_src')||'';}catch(e){}
gtag('event','open_tour_page',{source:s||'website',guide:'tour-page'});})();</script>
<style>.tour{max-width:960px;margin:0 auto;padding:22px 16px 40px}.tour h1{margin:0 0 14px}.tourvid{position:relative;aspect-ratio:16/9;background:#000;margin:0 -16px 18px}.tourvid iframe{position:absolute;inset:0;width:100%;height:100%;border:0}@media(min-width:992px){.tourvid{margin:0 0 20px;border-radius:10px;overflow:hidden}}.tour .motto{font-weight:600;margin-top:1.4em}</style></head>
<body><header class="top"><div class="wrap"><a class="brand" href="/index.html">J.R. Grimaldo<small>""" + esc(BRAND["brokerage"]) + """</small></a></div></header>
<main class="tour"><h1>See one of my video tours</h1>
<div class="tourvid"><iframe src="https://www.youtube-nocookie.com/embed/""" + TOUR_VIDEO + """?rel=0&amp;playsinline=1" title="Video home tour by J.R. Grimaldo" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
<p>""" + TOUR_COPIES + "</p>\n" + _staged + f"""
<p>Text me at <a href="sms:{SITE['phone_tel']}">{SITE['phone']}</a>. It's the fastest way to reach me. If you'd rather call and I don't pick up, please leave a message.</p>
<p class="motto">\u201cPrinciples Before Profits\u201d</p></main>
<footer class="site"><div class="wrap"><div><p>{esc(SITE['agent'])}, Real Estate Professional \u00b7 {esc(SITE['license'])}</p><p>{esc(BRAND['brokerage'])} \u00b7 {esc(BRAND['broker_in_charge'])}</p><p>{esc(BRAND['office'])}</p></div></div></footer></body></html>""")
    (OUT / "defaultsite").mkdir(exist_ok=True)
    (OUT / "defaultsite" / "index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/index.html"><link rel="canonical" href="https://jrresales.com/"><title>J.R. Grimaldo</title><a href="/index.html">Go to jrREsales.com</a><script>location.replace("/index.html")</script>')
    (OUT / "CNAME").write_text(SITE["domain"] + "\n")
    # Search engines: list of public pages, and where to find it.
    base = "https://" + SITE["domain"] + "/"
    urls = ["", "home-value.html", "listings.html", "sold.html", "about.html", "reviews.html", "free-books.html", "newsletter.html", "contact.html", "sellers-guide.html", "fsbo-guide-info.html", "sales-list.html", "post-your-home.html", "sell-my-house-landrum.html", *[f"sell-my-house-{k}.html" for k in SELL_TOWNS_LIVE], "land-guide.html", "es/land-guide.html",
            "es/", "es/home-value.html", "es/listings.html", "es/sold.html", "es/about.html", "es/reviews.html", "es/free-books.html", "es/newsletter.html", "es/contact.html", "es/sellers-guide.html", "privacy.html", "es/privacy.html", "es/sales-list.html", "es/post-your-home.html"]
    urls += [n["path"] for n in NEWSLETTERS] + [n["es"] for n in NEWSLETTERS if n.get("es")]
    urls += ["fsbo/" + h["slug"] + ".html" for h in OWNER_HOMES]
    urls += [b["slug"] + ".html" for b in BOOKS] + ["es/" + b["slug"] + ".html" for b in BOOKS] + [k + ".html" for k in TOWN_PAGES]
    import datetime as _dt
    today = _dt.date.today().isoformat()
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /reply.html\nDisallow: /defaultsite/\nDisallow: /assets/*.pdf\nSitemap: " + base + "sitemap.xml\n")
    (OUT / ".nojekyll").write_text("")

    t = "J.R. Grimaldo, Real Estate Professional – Sell Your Home in Landrum & the Upstate SC"
    n_sales = len(SOLD) + len(SOLD_MORE)
    D = {
        "index.html": "Thinking of selling in the Upstate? J.R. Grimaldo, a Landrum Real Estate Professional since 2016, prepares a free written home valuation himself within one business day.",
        "home-value.html": "Find out what your Upstate SC home is worth. J.R. Grimaldo prepares a free written valuation himself, from the recent sales near you, within one business day.",
        "listings.html": "Homes for sale now with J.R. Grimaldo, Real Estate Professional, in the Upstate SC.",
        "sold.html": f"{n_sales} homes sold and bought since 2016 in Greer, Taylors, Greenville, Simpsonville, Inman, Landrum, and across the Upstate SC. {REPEAT_FAMILIES} families have come back to work with J.R. again.",
        "about.html": "Meet J.R. Grimaldo, a Landrum-based South Carolina Real Estate Professional since 2016. Quality over quantity, quick replies, and clients who come back. Hablo español.",
        "reviews.html": "What clients say about buying and selling with J.R. Grimaldo, Real Estate Professional, in the Upstate SC.",
        "newsletter.html": "J.R. Grimaldo's free monthly newsletter: what homes are selling for in Landrum and nearby Upstate SC towns, whether sales are up or down, and where mortgage rates stand. Sign up by email.",
        "free-books.html": "Free guides and books on selling your home from J.R. Grimaldo, Real Estate Professional in Landrum, SC: an 8-page Seller's Guide that opens right away, and two printed books by mail. No cost, no obligation.",
        "contact.html": "Text J.R. Grimaldo at 864-381-2326. It's the fastest way to reach him. If you call and he doesn't pick up, leave a message. Landrum and Upstate SC Real Estate.",
        "guides.html": "J.R. Grimaldo's free guides on selling a home or land, in English and Spanish. They open right away, with no email needed.",
        "buyers-guide.html": "A free 8-page guide to buying a home in the Upstate SC, from J.R. Grimaldo, Real Estate Professional. Opens right away.",
        "post-your-home.html": "Selling your home yourself in the Upstate SC? J.R. Grimaldo will post it free on jrREsales.com, with your photos, price and phone number.",
        "sales-list.html": "Get a free one-page list of similar homes that sold near you, with the real sold prices, from J.R. Grimaldo, Real Estate Professional. No estimate, no pressure, no cost.",
        "fsbo-guide-info.html": "Selling your home yourself in South Carolina? A free 8-page guide from J.R. Grimaldo, Real Estate Professional: pricing, showings, the disclosure form, and closing. Opens right away, with the state disclosure form.",
        "fsbo-guide.html": "Selling your home yourself in South Carolina? A free 8-page guide from J.R. Grimaldo, Real Estate Professional: pricing, showings, the disclosure form, and closing. Free, no email needed.",
        "sellers-guide.html": "Free 8-page Seller's Guide from J.R. Grimaldo, Real Estate Professional in Landrum, SC: getting ready to list, showings, and the road from offer to closing. Free, no email needed.",
        "land-guide.html": "Free 7-page guide to selling land in Landrum, Campobello, Inman and the Upstate SC, from J.R. Grimaldo: what buyers check, papers to gather, pricing, and who to call. No email needed.",
        "privacy.html": "What jrREsales.com collects, why, and how to unsubscribe. J.R. Grimaldo, Real Estate Professional, NorthGroup Real Estate, Landrum, SC.",
    }
    DE = {
        "index.html": "¿Piensa vender en el Upstate? J.R. Grimaldo, Profesional de Bienes Raíces desde 2016, le prepara una valuación gratis por escrito en un día hábil. Hablo español.",
        "home-value.html": "¿Cuánto vale su casa en el Upstate de Carolina del Sur? J.R. Grimaldo le prepara una valuación gratis por escrito, con las ventas recientes cerca de usted, en un día hábil.",
        "listings.html": "Casas en venta ahora con J.R. Grimaldo, Profesional de Bienes Raíces, en el Upstate de Carolina del Sur. Hablo español.",
        "sold.html": f"{n_sales} casas vendidas y compradas desde 2016 en Greer, Taylors, Greenville, Simpsonville, Inman, Landrum y todo el Upstate de Carolina del Sur. {REPEAT_FAMILIES} familias han vuelto a trabajar con J.R.",
        "about.html": "Conozca a J.R. Grimaldo, Profesional de Bienes Raíces de Carolina del Sur desde 2016, con base en Landrum. Calidad antes que cantidad y respuestas rápidas. Hablo español.",
        "reviews.html": "Lo que dicen los clientes de comprar y vender con J.R. Grimaldo, Profesional de Bienes Raíces, en el Upstate de Carolina del Sur.",
        "newsletter.html": "El boletín mensual gratis de J.R. Grimaldo sobre las casas en Landrum y el Upstate de Carolina del Sur. Inscríbase por correo.",
        "free-books.html": "Guías y libros gratis sobre vender su casa de J.R. Grimaldo, Profesional de Bienes Raíces en Landrum, SC: una guía de 8 páginas en español que se abre enseguida, y dos libros impresos por correo. Sin costo ni compromiso.",
        "contact.html": "Envíe un texto a J.R. Grimaldo al 864-381-2326. Es la forma más rápida de comunicarse con él. Bienes raíces en Landrum y el Upstate.",
        "sellers-guide.html": "Guía gratis de 8 páginas de J.R. Grimaldo, Profesional de Bienes Raíces en Landrum, SC: cómo preparar su casa, las visitas y el camino de la oferta al cierre. Gratis, sin dar su correo.",
        "sales-list.html": "Una lista gratis de una página con casas parecidas a la suya que se vendieron cerca de usted, con los precios reales. De J.R. Grimaldo, Profesional de Bienes Raíces en Landrum, SC. La lista está en inglés.",
        "fsbo-guide.html": "Guía gratis de 8 páginas en español para dueños que venden por su cuenta en Carolina del Sur, de J.R. Grimaldo, Profesional de Bienes Raíces.",
        "post-your-home.html": "¿Vende su casa por su cuenta en el Upstate? J.R. Grimaldo la publica gratis en jrREsales.com, con sus fotos, su precio y su teléfono.",
        "land-guide.html": "Guía gratis de 7 páginas para vender su terreno en Landrum, Campobello, Inman y el Upstate, de J.R. Grimaldo: lo que revisan los compradores, papeles, precio y a quién llamar. Sin dar su correo.",
        "privacy.html": "Qué recoge jrREsales.com, para qué y cómo cancelar la suscripción. J.R. Grimaldo, Profesional de Bienes Raíces, NorthGroup Real Estate, Landrum, SC.",
    }
    # English: (title, body, language switch, Spanish twin or None)
    pages = {
        "index.html": (t, page_home(EN), "es/index.html", "index.html"),
        "home-value.html": ("What's My Home Worth? Free Home Valuation – " + SITE["agent"], page_home_value(EN), "es/home-value.html", "home-value.html"),
        "listings.html": ("My Listings – " + SITE["agent"] + ", Real Estate Professional", page_list(EN, EN["li_h1"], LISTINGS, EN["li_empty"]), "es/listings.html", "listings.html"),
        "sold.html": ("Sold Homes – " + SITE["agent"] + ", Real Estate Professional", page_sold(EN), "es/sold.html", "sold.html"),
        "about.html": ("About J.R. Grimaldo, Real Estate Professional – Landrum, SC", page_about(EN), "es/about.html", "about.html"),
        "reviews.html": ("Client Reviews – " + SITE["agent"] + ", Real Estate Professional", page_reviews(EN), "es/reviews.html", "reviews.html"),
        "free-books.html": ("Free Guides & Books on Selling Your Home – " + SITE["agent"], page_books(EN), "es/free-books.html", "free-books.html"),
        "newsletter.html": ("Monthly Newsletter – " + SITE["agent"] + ", Real Estate Professional", page_newsletter(EN), "es/newsletter.html", "newsletter.html"),
        "contact.html": ("Contact J.R. Grimaldo, Real Estate Professional", page_contact(EN), "es/contact.html", "contact.html"),
        "sellers-guide.html": ("Free Seller's Guide: Selling Your Home, Step by Step – " + SITE["agent"], page_guide(EN), "es/sellers-guide.html", "sellers-guide.html"),
        "fsbo-guide.html": ("Free Guide: Selling Your Home on Your Own, Step by Step – " + SITE["agent"], page_fsbo_guide(), "es/index.html", None),
        "fsbo-guide-info.html": ("Free Guide: Selling Your Home on Your Own, Step by Step – " + SITE["agent"], page_fsbo_guide(info=True), "es/fsbo-guide.html", None),
        "sales-list.html": ("A List of Recent Sales Near You – " + SITE["agent"] + ", Real Estate Professional", page_sales_list(), "es/sales-list.html", "sales-list.html"),
        "post-your-home.html": ("Post Your Home Free – " + SITE["agent"], page_post_home(), "es/post-your-home.html", "post-your-home.html"),
        "guides.html": ("Free Guides for Home and Land Sellers – " + SITE["agent"], page_all_guides(), "es/free-books.html", None),
        "buyers-guide.html": ("Free Buyer's Guide: Buying Your Home, Step by Step – " + SITE["agent"], page_buyers_guide(), "es/index.html", None),
        "land-guide.html": ("Free Guide: Selling Land in the Upstate – " + SITE["agent"], page_land_guide(EN), "es/land-guide.html", "land-guide.html"),
        "privacy.html": ("Privacy – " + SITE["agent"] + ", Real Estate Professional", page_privacy(EN), "es/privacy.html", "privacy.html"),
    }
    for b in BOOKS:
        n = b["slug"] + ".html"
        pages[n] = ("Free Book: " + b["title"] + " – " + SITE["agent"], page_book(EN, b), "es/" + n, n)
        D[n] = b["line"] + " Free, mailed to you by J.R. Grimaldo, Real Estate Professional in Landrum, SC."
    if NEWSLETTERS:
        (OUT / "newsletter").mkdir(exist_ok=True)
        NLT = dict(EN, dir_prefix="newsletter/", nav=[("../" + h, l) for h, l in EN["nav"]])
        for n in NEWSLETTERS:
            fname = n["path"].split("/", 1)[1]
            (OUT / n["path"]).write_text(layout(NLT, fname, n["title"] + " – Front Porch Notes with J.R.",
                                                n["builder"](), "../" + n.get("es", "es/newsletter.html"), n["summary"]))
            if n.get("es"):   # Spanish issue page: laid out as if in es/, then every relative link goes one folder up
                (OUT / "es" / "newsletter").mkdir(exist_ok=True)
                h = layout(ES, "newsletter/" + fname, n["title_es"] + " – " + n["date_es"], n["builder"](True), "../" + n["path"], n["summary_es"])
                h = _re.sub(r'((?:href|src)=")(?!https?:|#|mailto:|tel:|sms:|/|data:)', r"\1../", h)
                (OUT / n["es"]).write_text(h)
    for name, (title, body, sw, alt) in pages.items():
        title, desc = _meta(META_EN, name, title, D[name], n_sales, REPEAT_FAMILIES)
        (OUT / name).write_text(layout(EN, name, title, body, sw, desc, alt))
    if OWNER_HOMES:
        (OUT / "fsbo").mkdir(exist_ok=True)
        for h in OWNER_HOMES:
            (OUT / "fsbo" / (h["slug"] + ".html")).write_text(owner_layout(h))
            (OUT / "fsbo" / (h["slug"] + "-es.html")).write_text(owner_layout(h, es=True))
    for k in TOWN_PAGES:
        title, desc = town_meta(k)
        (OUT / (k + ".html")).write_text(layout(EN, k + ".html", title, page_town(k), "es/index.html", desc))
    (OUT / "sell-my-house-landrum.html").write_text(layout(EN, "sell-my-house-landrum.html", SELL_LANDRUM_META[0], page_sell_landrum(), "es/index.html", SELL_LANDRUM_META[1]))
    if SELL_TOWNS_LIVE:
        for k in SELL_TOWNS_LIVE:
            t = SELL_TOWNS[k]
            f = f"sell-my-house-{k}.html"
            (OUT / f).write_text(layout(EN, f, t["title"], page_sell_town(k), "es/index.html", t["desc"]))
    # Spanish
    es_pages = {
        "index.html": ("J.R. Grimaldo, Profesional de Bienes Raíces – Venda su casa en el Upstate de Carolina del Sur", page_home(ES), "../index.html"),
        "home-value.html": ("¿Cuánto vale mi casa? Valuación gratis – " + SITE["agent"], page_home_value(ES), "../home-value.html"),
        "listings.html": ("Mis propiedades – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_list(ES, ES["li_h1"], LISTINGS, ES["li_empty"]), "../listings.html"),
        "sold.html": ("Casas vendidas – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_sold(ES), "../sold.html"),
        "about.html": ("Sobre J.R. Grimaldo, Profesional de Bienes Raíces – Landrum, SC", page_about(ES), "../about.html"),
        "reviews.html": ("Reseñas de clientes – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_reviews(ES), "../reviews.html"),
        "free-books.html": ("Guías y libros gratis sobre vender su casa – " + SITE["agent"], page_books(ES), "../free-books.html"),
        "newsletter.html": ("Boletín mensual – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_newsletter(ES), "../newsletter.html"),
        "contact.html": ("Contácteme – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_contact(ES), "../contact.html"),
        "sellers-guide.html": ("Guía gratis para vendedores: Cómo vender su casa, paso a paso – " + SITE["agent"], page_guide(ES), "../sellers-guide.html"),
        "privacy.html": ("Privacidad – " + SITE["agent"] + ", Profesional de Bienes Raíces", page_privacy(ES), "../privacy.html"),
        "sales-list.html": ("Lista gratis de ventas recientes cerca de usted – " + SITE["agent"], page_sales_list(ES), "../sales-list.html"),
        "post-your-home.html": ("Publique su casa gratis – " + SITE["agent"], page_post_home(ES), "../post-your-home.html"),
        "fsbo-guide.html": ("Guía gratis: Cómo vender su casa por su cuenta, paso a paso – " + SITE["agent"], page_fsbo_guide_es(), "../fsbo-guide-info.html"),
        "land-guide.html": ("Guía gratis: Cómo vender su terreno en el Upstate – " + SITE["agent"], page_land_guide(ES), "../land-guide.html"),
    }
    for b in BOOKS:
        n = b["slug"] + ".html"
        es_pages[n] = ("Libro gratis: " + b["title"] + " – " + SITE["agent"], page_book(ES, b), "../" + n)
        DE[n] = b["line_es"] + " Gratis, enviado por correo por J.R. Grimaldo, Profesional de Bienes Raíces en Landrum, SC."
    for name, (title, body, sw) in es_pages.items():
        title, desc = _meta(META_ES, name, title, DE[name], n_sales, REPEAT_FAMILIES)
        (OUT / "es" / name).write_text(layout(ES, name, title, body, sw, desc, name))
    print("built", len(pages) + len(es_pages) + len(TOWN_PAGES), "pages into", OUT)

if __name__ == "__main__":
    build()
