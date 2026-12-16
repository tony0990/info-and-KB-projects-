// Presentation part 3 (about 1.5 minutes). Run from member2/: node tools/build_slides.js
const P = require("pptxgenjs");
const pres = new P(); pres.layout = "LAYOUT_16x9";
pres.defineSlideMaster({ title: "M", background: { color: "FFFFFF" }, objects: [
  { rect: { x: 0, y: 0, w: 10, h: 0.12, fill: { color: "22577A" } } },
  { placeholder: { options: { name: "title", type: "title", x: 0.4, y: 0.22, w: 9.2, h: 0.55, fontSize: 24, bold: true, color: "1F2A44", margin: 0 }, text: "" } } ] });
function slide(title, img, ratio, takeaway, notes) {
  const s = pres.addSlide({ masterName: "M" });
  s.addText(title, { placeholder: "title" });
  const h = 4.05, w = Math.min(9.2, h * ratio);
  s.addImage({ path: img, x: (10 - w) / 2, y: 0.85, w, h: w / ratio, altText: title });
  s.addText(takeaway, { x: 0.4, y: 5.0, w: 9.2, h: 0.45, fontSize: 15, color: "22577A", align: "center", isTextBox: true });
  s.addNotes(notes);
}
slide("Objects, locations, loans and exhibitions", "diagrams/er_crowsfoot.png", 1600/1000, "Holder is not owner. A loan never changes ownership.",
  "I cover objects, locations, loans and exhibitions. The holder keeps the object now; ownership is a separate part of the model. Locations form a hierarchy. A loan has a lender and a borrower.");
slide("A fragment is still an object", "diagrams/statue_parts_q2.png", 1200/610, "One recursive relationship handles parts of parts.",
  "The statue, its head and the eye that is part of the head are all objects. Each has its own holder. Q2 walks the tree and counts distinct known holders, so the statue shows three.");
slide("One touring loan, several exhibitions", "diagrams/mask_tour_q7.png", 1200/590, "LOAN to EXHIBITION is many-to-many.",
  "One loan can visit three venues, so loan and exhibition are many-to-many. Q7 counts distinct loans and exhibitions: the mask has two loans and three exhibitions. Objects never lent show zero.");
pres.writeFile({ fileName: "Member2_Slides.pptx" });
