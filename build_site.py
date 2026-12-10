"""Generate the Spanish and English portfolio from one evidence catalogue.
Run: python build_site.py [--check]. No external packages or network.
"""
from pathlib import Path
from html import escape
import argparse
from demos.ledger_lab import load, report

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/EzequielMagec/professional-portfolio"
SITE = "https://ezequielmagec.github.io/professional-portfolio/"
LINKEDIN = "https://www.linkedin.com/in/ezequielamisadai/"
CASES = (
 ("data", "work", "data-engineering.md", "demos/sql_pipeline.py",
  "Datos e ingeniería analítica", "Integración, catálogos maestros, ETL, calidad y reporting empresarial.",
  "Data engineering & business analytics", "Integration, master data, ETL, data quality and business reporting."),
 ("nlp", "work", "semantic-matching.md", "notebooks/semantic-matching-synthetic.ipynb",
  "NLP y matching semántico", "Datasets, experimentos BETO, embeddings, fine-tuning y evaluación de ranking.",
  "NLP & semantic matching", "Datasets, BETO experiments, embeddings, fine-tuning and ranking evaluation."),
 ("agents", "personal", "auto5.md", "demos/agent_gate.py",
  "AUTO-5", "Orquestación de agentes, presupuestos de ejecución, revisión y controles de calidad.",
  "AUTO-5", "Agent orchestration, execution budgets, review gates and quality controls."),
 ("saas", "personal", "magecqr.md", "",
  "MagecQR", "SaaS para hostelería con Django, PostgreSQL, Docker y validación técnica.",
  "MagecQR", "Hospitality SaaS with Django, PostgreSQL, Docker and technical validation."),
 ("query", "personal", "query-seas.md", "demos/ledger_lab.py",
  "Query Seas", "Aprendizaje interactivo de SQL con SQLite, casos declarativos y pruebas; en desarrollo.",
  "Query Seas", "Interactive SQL learning with SQLite, declarative cases and tests; in development."),
 ("quant", "research", "quantitative-research.md", "",
  "TRADONG / H40", "LightGBM, simulación y análisis de riesgo. Sin rentabilidades reales atribuidas.",
  "TRADONG / H40", "LightGBM, simulation and risk analysis. No live return claims."),
 ("psico", "prototype", "psicomagec.md", "",
  "PsicoMagec", "Prototipo de flujos documentales, trazabilidad y revisión humana.",
  "PsicoMagec", "Document workflow prototype, traceability and human review."),
)
LABS = (
 ("etl", "demos/etl.py", "tests/test_demos.py", "ETL y control de calidad", "Rechazos, duplicados y agregación decimal.", "ETL and data quality", "Rejections, duplicates and decimal aggregation."),
 ("sql", "demos/sql_pipeline.py", "tests/test_sql_pipeline.py", "Pipeline SQL", "CTE, ventanas y conciliación.", "SQL pipeline", "CTEs, window functions and reconciliation."),
 ("ledger", "demos/ledger_lab.py", "tests/test_ledger_lab.py", "Registro financiero", "Facturas, pagos parciales y corte temporal.", "Financial ledger", "Invoices, partial payments and as-of reporting."),
 ("retrieval", "demos/retrieval.py", "tests/test_demos.py", "Recuperación y ranking", "Baseline TF-IDF y métricas de evaluación.", "Retrieval and ranking", "TF-IDF baseline and evaluation metrics."),
 ("matching", "notebooks/semantic-matching-synthetic.ipynb", "tests/test_supervised_matching.py", "Experimento supervisado", "Holdout por familias, baselines y limitaciones.", "Supervised experiment", "Family-disjoint holdout, baselines and limitations."),
 ("gate", "demos/agent_gate.py", "tests/test_agent_gate.py", "Control de agentes", "Límites de intentos, validación y revisión.", "Agent review gate", "Attempt limits, validation and review."),
)
def a(href, label, cls=""):
    return '<a'+(' class="'+escape(cls)+'"' if cls else '')+' href="'+escape(href, quote=True)+'">'+escape(label)+'</a>'

def code_link(path, label):
    if not (ROOT/path).is_file():
        raise ValueError("Missing linked evidence: "+path)
    return a(REPO+"/blob/main/"+path,label+" ↗")

def ledger_rows(en):
    db=load()
    try:
        rows=report(db,"2026-01-15")
    finally:
        db.close()
    states={"open":("Pendiente","Open"),"paid":("Pagada","Paid"),"overdue":("Vencida","Overdue"),"overpaid":("Sobrepagada","Overpaid")}
    def fmt(cents):
        return f"{cents/100:.2f}"
    body="".join("<tr><th scope='row'>"+escape(r[0])+"</th><td>"+fmt(r[2])+"</td><td>"+fmt(r[3])+"</td><td>"+fmt(r[4])+"</td><td>"+states[r[5]][en]+"</td></tr>" for r in rows)
    return body, fmt(sum(r[4] for r in rows))

def page(en):
    lang="en" if en else "es"
    def t(es,english):
        return english if en else es
    title=t("Ezequiel García | Datos, IA aplicada y automatización","Ezequiel García | Data, Applied AI & Automation")
    desc=t("Analista de datos desde 2022. Python, SQL, ETL, BI, IA aplicada y economía. Evidencias técnicas reproducibles.","Data analyst since 2022. Python, SQL, ETL, BI, applied AI and economics. Reproducible technical evidence.")
    url=SITE+("en.html" if en else "")
    links=[("#experience",t("Experiencia","Experience")),("#projects",t("Proyectos","Projects")),("#lab",t("Laboratorio","Lab"))]
    nav="".join(a(h,l) for h,l in links)+a("./" if en else "en.html",t("English","Español"),"language")
    labels={"work":t("EXPERIENCIA PROFESIONAL","PROFESSIONAL EXPERIENCE"),"personal":t("PROYECTO PERSONAL","PERSONAL PROJECT"),"research":t("INVESTIGACIÓN","RESEARCH"),"prototype":t("PROTOTIPO PERSONAL","PERSONAL PROTOTYPE")}
    def card(c):
        id,category,case,demo,es,ds,eng,de=c
        actions=code_link("cases/"+case,t("Caso de estudio","Case study"))
        if demo: actions+=code_link(demo,t("Código de ejemplo","Example code"))
        return f'<article class="card" id="{id}"><span class="tag {category}">{labels[category]}</span><h3>{escape(t(es,eng))}</h3><p>{escape(t(ds,de))}</p><div class="actions">{actions}</div></article>'
    routes=(("Data Analyst / BI","#data","#sql"),("Data Engineering","#data","#ledger"),("Applied AI / NLP","#nlp","#matching"),(t("Economía / Finanzas","Economics / Finance"),"#academic","#ledger"))
    route_html="".join(f'<article class="route"><span class="index">0{i}</span><h3>{escape(name)}</h3><div class="actions">{a(c,t("Trayectoria","Background"))}{a(l,t("Ejemplo reproducible","Reproducible example"))}</div></article>' for i,(name,c,l) in enumerate(routes,1))
    labs="".join(f'<article class="card" id="{id}"><h3>{escape(t(es,eng))}</h3><p>{escape(t(ds,de))}</p><div class="actions">{code_link(src,t("Código","Code"))}{code_link(test,t("Pruebas","Tests"))}</div></article>' for id,src,test,es,ds,eng,de in LABS)
    rows,balance=ledger_rows(en)
    work="".join(card(c) for c in CASES if c[1]=="work")
    projects="".join(card(c) for c in CASES if c[1]!="work")
    heading=t("Datos fiables. Automatización útil. Decisiones con evidencia.","Reliable data. Useful automation. Evidence-led decisions.")
    bio=t("Analista de datos desde septiembre de 2022. Integración, calidad de datos, reporting y automatización empresarial con Economía, Finanzas e IA aplicada.","Data analyst since September 2022. Data integration, quality, reporting and business automation combined with economics, finance and applied AI.")
    mobility=t("Sevilla · Disponible para traslado dentro de España, trabajo presencial, híbrido o remoto.","Seville · Open to relocation within Spain, on-site, hybrid or remote roles.")
    cta=a("#roles",t("Explorar evidencias","Explore evidence"),"primary")+a(LINKEDIN,"LinkedIn","secondary")+a(REPO,"GitHub","secondary")
    stack="".join("<span>"+x+"</span>" for x in ("Python","SQL","pandas","Power BI","ETL","REST APIs","NLP"))
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc,quote=True)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{SITE}">
<link rel="alternate" hreflang="en" href="{SITE}en.html">
<meta property="og:title" content="{escape(title,quote=True)}">
<meta property="og:description" content="{escape(desc,quote=True)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#12283e">
<link rel="stylesheet" href="style.css">
</head>
<body id="top">
<a class="skip" href="#content">{t("Saltar al contenido","Skip to content")}</a>
<header class="site-header"><div class="wrap header-inner"><a href="#top" class="brand"><span aria-hidden="true">EG</span> Ezequiel García</a><nav aria-label="{t("Navegación principal","Main navigation")}">{nav}</nav></div></header>
<main id="content" class="wrap">
<section class="hero"><div><p class="eyebrow">{t("DATA · IA APLICADA · ECONOMÍA","DATA · APPLIED AI · ECONOMICS")}</p><h1>{heading}</h1><p class="intro">{bio}</p><p class="mobility">{mobility}</p><div class="cta">{cta}</div></div><aside class="snapshot"><p class="eyebrow">{t("PERFIL PROFESIONAL","PROFESSIONAL PROFILE")}</p><strong class="metric">4+</strong><p>{t("años de experiencia profesional en datos","years of professional experience in data")}</p><hr><strong>{t("Economista · Doctorando","Economist · Doctoral student")}</strong><p>{t("Dos másteres finalizados. Universidad de Sevilla: doctorado en curso.","Two completed master's degrees. Doctoral studies in progress at the University of Seville.")}</p><div class="stack">{stack}</div></aside></section>
<section class="section" id="roles"><p class="kicker">01 / {t("RECORRIDOS","PATHWAYS")}</p><h2>{t("La evidencia relevante para cada puesto","Evidence relevant to each role")}</h2><p class="muted">{t("Selecciona un perfil para acceder a su caso y ejemplo técnico.","Choose a role to access its case study and technical example.")}</p><div class="routes">{route_html}</div></section>
<section class="section" id="experience"><p class="kicker">02 / {t("TRAYECTORIA","BACKGROUND")}</p><h2>{t("Experiencia profesional","Professional experience")}</h2><p class="muted">{t("Casos metodológicos; el código y los datos empresariales no son públicos.","Methodological case studies; employer code and data remain private.")}</p><div class="grid work-grid">{work}</div></section>
<section class="section" id="projects"><p class="kicker">03 / {t("PROYECTOS","PROJECTS")}</p><h2>{t("Proyectos personales e investigación","Personal projects & research")}</h2><p class="muted">{t("Desarrollo asistido por IA, supervisión técnica y pruebas. No equivale a experiencia laboral adicional.","AI-assisted development, technical supervision and testing. Not additional professional employment.")}</p><div class="grid">{projects}</div></section>
<section class="section" id="lab"><p class="kicker">04 / {t("LABORATORIO","LABORATORY")}</p><h2>{t("Evidencias reproducibles","Reproducible evidence")}</h2><p class="muted">{t("Ejemplos independientes con datos sintéticos, sin credenciales ni datos de empleadores.","Independent examples with synthetic data, no credentials or employer data.")}</p><div class="grid">{labs}</div>
<div class="sample"><div><p class="kicker">{t("EJEMPLO SQL","SQL EXAMPLE")}</p><h3>{t("¿Qué saldo queda pendiente a una fecha de corte?","What is outstanding at a given reporting date?")}</h3><p>{t("El laboratorio usa registros ficticios y calcula facturas emitidas, pagos anteriores al corte y saldo neto, sin duplicar importes.","The lab uses fictional records, aggregating issued invoices and payments up to the cutoff date without duplicating invoice amounts.")}</p><strong class="balance">{balance}</strong><p>{t("Saldo neto simulado al 15/01/2026","Simulated net balance as of 2026-01-15")}</p>{code_link("demos/ledger_lab.py",t("Ver consulta SQL","Read SQL query"))}</div><div class="table-wrap" tabindex="0" role="region" aria-label="{t("Resultados ficticios del registro","Fictional ledger results")}"><table><caption>{t("Resultado calculado con SQLite · unidades monetarias ficticias","Result calculated using SQLite · fictional currency units")}</caption><thead><tr><th scope="col">ID</th><th scope="col">{t("Factura","Invoice")}</th><th scope="col">{t("Pagado","Paid")}</th><th scope="col">{t("Saldo","Balance")}</th><th scope="col">{t("Estado","Status")}</th></tr></thead><tbody>{rows}</tbody></table></div></div>
<div class="terminal"><p>{t("Ejecutar localmente · Python 3.11+","Run locally · Python 3.11+")}</p><code>python -m unittest discover -s tests -v</code><code>python -m demos.ledger_lab</code></div></section>
<section class="section academic" id="academic"><div><p class="kicker">05 / {t("INVESTIGACIÓN","RESEARCH")}</p><h2>{t("Economía, finanzas e investigación","Economics, finance and research")}</h2><p>{t("Grado en Economía, másteres en Economía y Desarrollo y Finanzas y Banca; doctorado en curso. Seguridad de suministro energético, decisión multicriterio y análisis financiero.","Economics degree, master's degrees in Economics and Development and Finance and Banking; doctoral studies in progress. Energy supply security, multi-criteria decision analysis and financial research.")}</p>{code_link("cases/academic-research.md",t("Trayectoria académica","Academic background"))}</div><aside class="award"><p class="kicker">{t("RECONOCIMIENTO ACADÉMICO","ACADEMIC AWARD")}</p><strong>{t("Premio al mejor TFM en economía energética","Best master's thesis award in energy economics")}</strong></aside></section>
<footer><p>{t("Los ejemplos no contienen código propietario, datos empresariales o registros sensibles; no acreditan por sí solos un nivel técnico individual ni rentabilidades reales.","Examples contain no proprietary code, employer data or sensitive records; they do not establish individual skill levels or actual investment returns.")}</p><div class="actions">{a(REPO,"GitHub")}{a(LINKEDIN,"LinkedIn")}{a("#top",t("Volver arriba","Back to top"))}</div></footer>
</main></body></html>
"""

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    pages={"index.html":page(False),"en.html":page(True)}
    for name,value in pages.items():
        p=ROOT/"docs"/name
        if args.check:
            if p.read_text(encoding="utf-8")!=value:
                raise SystemExit("Generated page out of sync: "+name)
        else:
            p.write_text(value,encoding="utf-8",newline="\n")
    print("Bilingual pages in sync.")

if __name__=="__main__":
    main()
