#let letter = json("letter.json")
#set page(paper: "a4", margin: (x: 24mm, y: 22mm))
#set text(font: "Libertinus Serif", size: 11pt, lang: letter.language)
#set par(leading: 0.7em, spacing: 1.15em)
#text(size: 17pt, weight: "semibold", letter.sender)
#linebreak()
#text(size: 10pt, letter.contact)
#v(20pt)
#letter.company
#h(1fr)
#letter.date
#v(18pt)
#text(weight: "semibold", letter.subject)
#v(12pt)
#letter.salutation
#for paragraph in letter.paragraphs {
  par(text(paragraph))
}
#letter.closing
#linebreak()
#letter.sender
