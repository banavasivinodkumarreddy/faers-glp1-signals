# Part 1. The biology of GLP-1 drugs, in plain words

This page is the "why should anyone care" part. Read it first.

## 1.1 What GLP-1 is

GLP-1 (glucagon-like peptide-1) is a small hormone made by L-cells in the lining of the lower small intestine and colon. When you eat, these cells release GLP-1 into the blood. It belongs to a family called **incretins**: gut hormones that tell the pancreas "food is coming, get ready".

Natural GLP-1 does four main things:

| Where it acts | What happens | Why it matters for the drugs |
|---|---|---|
| Pancreas beta cells | More insulin is released, **but only when blood glucose is high** | Lowers blood sugar with little risk of hypoglycaemia on its own |
| Pancreas alpha cells | Less glucagon is released | The liver makes less new glucose |
| Stomach | Emptying slows down | You feel full longer. This is also the root of nausea, vomiting and the gut motility questions in this project |
| Brain (hypothalamus, hindbrain) | Appetite drops | Weight loss |

## 1.2 The receptor

GLP-1 works by binding the **GLP-1 receptor (GLP1R)**, a class B **G protein-coupled receptor (GPCR)**. When the hormone binds, the receptor switches on a Gs protein, which raises cAMP inside the cell. In beta cells, more cAMP means more insulin granules released when glucose is already present. That "only when glucose is high" feature is why these drugs alone rarely cause dangerously low sugar.

If you have done GPCR work (for example on receptor states), this is the same family. You can say in an interview that the drug is a receptor **agonist**: it turns the receptor on, like the natural hormone does.

## 1.3 Why we need drugs instead of the hormone

Natural GLP-1 is destroyed by the enzyme **DPP-4** within about two minutes. The drugs are engineered to last much longer:

| Drug | Brand names (examples) | Trick that makes it last | First US approval |
|---|---|---|---|
| Exenatide | Byetta, Bydureon | Copy of exendin-4, a peptide from Gila monster saliva that DPP-4 cannot cut well | 2005 |
| Liraglutide | Victoza, Saxenda | Fatty acid chain so it binds albumin in blood | 2010 |
| Dulaglutide | Trulicity | Fused to an antibody Fc fragment, once weekly | 2014 |
| Semaglutide | Ozempic, Wegovy, Rybelsus (oral) | Albumin binding plus a DPP-4 resistant change, once weekly | 2017 |
| Tirzepatide | Mounjaro, Zepbound | Activates **both** GIP and GLP-1 receptors ("twincretin") | 2022 |

Tirzepatide is not a pure GLP-1 drug. It is grouped here because it is used for the same conditions and shares the GLP-1 side of its effects. Keep that in mind when comparing it with the others.

## 1.4 What the labels already say

Before looking at FAERS, know what is already known. Signals that match the label are **expected** and act as a sanity check that the method works.

* **Gastrointestinal effects** (nausea, vomiting, diarrhoea, constipation) are the most common side effects in clinical trials. They follow directly from slowed gastric emptying and central effects.
* **Thyroid C-cell tumours**: the long-acting drugs carry a boxed warning because they caused these tumours in rodents. Whether this happens in humans is not established. People with a personal or family history of medullary thyroid cancer or MEN2 are told not to use them.
* **Pancreatitis** and **gallbladder problems** (gallstones, inflammation) appear in the warnings. Rapid weight loss itself raises gallstone risk, which makes this hard to untangle.
* **Hypoglycaemia** mainly when combined with insulin or sulfonylureas.
* **Ileus** (the gut stops moving) was added to post-marketing sections of several labels in 2023.

## 1.5 The debated events in this project

These have drawn public or regulatory attention in recent years. That attention matters, because it changes how often people report them (see Part 2).

* **Gastroparesis / impaired gastric emptying**: the drug slows the stomach by design; the question is whether some people end up with severe, lasting problems. This became the subject of lawsuits in the US from 2023.
* **NAION** (non-arteritic anterior ischaemic optic neuropathy, coded in MedDRA as "Optic ischaemic neuropathy"): a sudden, painless loss of vision from poor blood flow to the optic nerve. Observational studies published from 2024 raised the question for semaglutide, and European regulators later added it as a very rare side effect of semaglutide.
* **Suicidal ideation**: reports in 2023 led to reviews by the European Medicines Agency and FDA, which so far have not concluded there is a causal link.
* **Aspiration**: food left in a slowed stomach can be inhaled during anaesthesia. Anaesthesia societies issued guidance on pausing these drugs before procedures.
* **Alopecia** (hair loss): seen in weight-loss trials, and also known to follow fast weight loss from any cause.

> Always check the current label and regulator statements yourself before quoting any of these in an interview. This repo does not track label changes and is not medical advice.

Next: [Part 2. What FAERS is and why it is tricky](02_faers.md)
