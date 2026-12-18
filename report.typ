#let data-file = sys.inputs.at("file", default: "data.json")
#let data = json(data-file)

#set page(paper: "a4", margin: 2cm)
#set text(font: "New Computer Modern", size: 11pt)

#rect(fill: rgb("#1b8a7d"), width: 100%, inset: 14pt, radius: 6pt)[
  #text(16pt, weight: "bold", fill: white)[Academic Performance & Analytics Report] \
  #text(10pt, fill: rgb("#e0f2f1"))[Automated Generation Pipeline • Faculty of Mechanics and Mathematics]
]

#v(1em)
#grid(
  columns: (1fr, 1fr),
  [*Student:* #data.student_name \ *Group:* #data.group],
  align(right)[*Assigned Equation:* \ #eval(data.formula, mode: "math")]
)

#v(1em)

#table(
  columns: (1fr, auto, 140pt),
  inset: 8pt,
  align: (left, center, left),
  fill: (col, row) => if row == 0 { luma(235) } else { none },
  [*Course*], [*Score*], [*Visual Progress*],
  ..data.grades.map(item => (
    item.subject,
    [*#item.score*],
    box(width: 100%, height: 8pt, fill: luma(230), radius: 2pt)[
      #box(width: item.score * 1%, height: 8pt, fill: rgb("#1b8a7d"), radius: 2pt)
    ]
  )).flatten()
)

#v(1em)

#let scores = data.grades.map(item => item.score)
#let avg = calc.round(scores.sum() / scores.len(), digits: 2)

#rect(fill: rgb("#f0f9f8"), stroke: 1pt + rgb("#1b8a7d"), width: 100%, inset: 10pt, radius: 4pt)[
  *Final Weighted Average:* #avg / 100
]
