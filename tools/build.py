"""Génère les visuels SVG et le README du profil GitHub (direction « carnet de laboratoire »).

Chaque visuel existe en quatre variantes : bureau ou mobile (-m), clair ou sombre (-dark).
Le README est écrit à partir des mêmes données, pour que textes alternatifs et visuels
restent synchronisés.

    python build.py            # écrit ../assets/*.svg et ../README.md
"""
import math
import os
import random
import sys
from svgkit import Svg, measure, wrap, icon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')

# ---------------------------------------------------------------------------
# Thèmes : les couleurs du portfolio, fonds calés sur ceux de GitHub
# ---------------------------------------------------------------------------
LIGHT = dict(name='light', bg='#ffffff', paper='#f4f4f1', ink='#0c0c0d', ink2='#55554f', ink3='#8a8a83',
             line='#e2e1db', line2='#cfcec7', band='#e8e8e3', accent='#ff5a1f', accent_ink='#c2410c',
             on_ink='#ffffff', inv='#0c0c0d', inv_ink='#ffffff', inv_ink2='#b4b4ad', inv_line='#2a2a2d')
DARK = dict(name='dark', bg='#0d1117', paper='#151b23', ink='#ececea', ink2='#a3a39d', ink3='#76766f',
            line='#262c36', line2='#3a414c', band='#1d242e', accent='#ff5a1f', accent_ink='#ff7a45',
            on_ink='#0d1117', inv='#151b23', inv_ink='#ececea', inv_ink2='#a3a39d', inv_line='#30363d')

ANIM = ('.blink{animation:blink 2.4s ease-in-out infinite}@keyframes blink{50%{opacity:.25}}'
        '.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}'
        '@keyframes pulse{0%{transform:scale(1);opacity:.7}100%{transform:scale(2.6);opacity:0}}'
        '.grow{transform-box:fill-box;transform-origin:left;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}'
        '.growl{transform-box:fill-box;transform-origin:right;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}'
        '@keyframes grow{from{transform:scaleX(0)}}')

NAME = 'Harouna MBAYE'
ROLE = ['AI Engineer', 'Data Analytics', 'Business Intelligence']
ROLE_TXT = ' | '.join(ROLE)
SITE = 'https://harouna-mbaye.netlify.app'
EMAIL = 'roonmbaye5@gmail.com'
LINKEDIN = 'https://www.linkedin.com/in/harouna-mbaye-088926239/'
WHATSAPP = 'https://wa.me/221774733990'
STATUS = 'Ouvert aux opportunités · Dakar et remote'
HEADLINE = ['Des IA', 'qui rendent', 'des comptes.']
LEDE = ("Agents IA supervisés, assistants vocaux, entrepôts de données sur Microsoft Fabric : "
        "je conçois des systèmes qui s'expliquent, se mesurent et laissent la décision finale à l'humain.")

# ---------------------------------------------------------------------------
# Contenus (repris du portfolio, eux-mêmes tirés des dépôts)
# ---------------------------------------------------------------------------
CASES = [
    dict(key='sama-ker', kicker='Agent IA · Lead tech · 2026', title='Sama Kër Immobilier',
         lede="Un agent IA pour les agences immobilières de Dakar. L'IA prépare, l'équipe décide.",
         desc=("Le bien qui correspond, trois créneaux libres, un e-mail soigné : rien ne part tant qu'un "
               "conseiller n'a pas validé. J'ai conçu le pipeline LangGraph, les garde-fous, l'observabilité "
               "de chaque étape et la plateforme web de l'agence."),
         kpis=[('93 %', 'de réussite sur le jeu de test'), ('237', 'tests automatisés')],
         visual=('steps', dict(kind='mail', label='E-mail du client',
                               quote='« Je cherche un F3 à Mermoz, disponible samedi matin. »',
                               steps=[('E-mail reçu', 'Gmail API'), ('Le modèle comprend et rédige', 'LLM · LangGraph'),
                                      ('Le code vérifie', 'Biens, créneaux, garde-fous'),
                                      ('L\'humain valide', 'Aucun envoi sans lui', True),
                                      ('Envoi et visite planifiée', 'Google Calendar')])),
         links=[('Voir la démo vidéo', SITE + '/#sama-ker')]),
    dict(key='jaay', kicker='Cloud et IA · Lead tech · Orange Digital Center · 2026', title='Jaay',
         lede=("« Vendre », en wolof. La vitrine en ligne d'une coopérative de vendeuses du marché Tilène : "
               "une photo, un vocal, et le produit est en ligne, seulement quand la vendeuse a dit oui."),
         desc=("Lead tech d'une équipe de trois : règles techniques communes, revue et fusion de chaque pull "
               "request, chaîne voix et IA avec son infrastructure CloudFormation et ses tests. "
               "Tout est serverless."),
         kpis=[('8 / 10', 'photos rangées dans le bon rayon'), ('66', 'tests automatisés'),
               ('2,41 $', 'dépense AWS réelle au 21 déc. 2026')],
         visual=('steps', dict(kind='voice', label='Vocal de la vendeuse',
                               quote='« Gombo frais, cinq cents francs le tas. »',
                               steps=[('Photo et vocal déposés', 'S3 · autorisations de 5 min'),
                                      ('La photo trouve son rayon', 'Rekognition'),
                                      ('Le vocal devient nom, prix, unité', 'Transcribe'),
                                      ('La description s\'écrit', 'Bedrock · Nova Lite'),
                                      ('La vendeuse valide', 'Seul chemin vers la vitrine', True),
                                      ('Les clients interrogent l\'assistante', 'Bedrock · garde-fou')])),
         links=[('Essayer Jaay', 'https://d2j5zenqf4gl3l.cloudfront.net/'),
                ('Code source', 'https://github.com/harounambaye/jaay'),
                ('Démo vidéo', SITE + '/#jaay')]),
    dict(key='voxia', kicker='IA vocale · Lead tech · 2026', title="VoxIA, l'assistant vocal Woyofal",
         lede=("Un client pose sa question à voix haute, en français mêlé de wolof. L'assistant retrouve la "
               "bonne réponse dans la FAQ officielle Woyofal et la lui lit."),
         desc=("Quand il n'est pas sûr, il le dit et donne le numéro du service client. J'ai pris en charge "
               "l'intégration du pipeline, l'application, la couche LLM et la revue des fusions."),
         kpis=[('30', 'questions officielles, sources Senelec et CRSE')],
         tags=['faster-whisper', 'Embeddings · BM25', 'Claude Haiku', 'Edge TTS', 'Python'],
         visual=('steps', dict(kind='voice', label='Question à voix haute',
                               quote='« Sama compteur dafa bip, qu\'est-ce que je fais ? »',
                               steps=[('Transcription', 'faster-whisper + VAD'), ('Garde-fous', 'silence, urgence'),
                                      ('Recherche', 'embeddings + BM25'),
                                      ('Seuil « je ne sais pas »', 'sinon, le service client', True),
                                      ('Reformulation', 'Claude Haiku, 2,5 s max, repli FAQ'),
                                      ('Réponse lue', 'Edge TTS, phrase par phrase')])),
         links=[('Code source', 'https://github.com/harounambaye/assistant-vocal-faq')]),
    dict(key='woolu', kicker="Hackathon NODE51 Dakar · IA pour l'Afrique · 2026", title='Woolu AI',
         lede=("Un assistant IA pour les victimes d'incidents de mobile money : comprendre ce qui s'est passé, "
               "agir tout de suite, puis réclamer."),
         desc=("Une analyse lisible, des actions concrètes et un dossier de réclamation avec une lettre "
               "exportable. Il ne demande jamais de code PIN ni d'OTP, et ne conclut jamais avec certitude "
               "à une fraude."),
         tags=['Flutter', 'OCR local', 'Node.js · Express', 'Groq', 'Règles déterministes', 'Validation de schéma'],
         visual=('incident', {}),
         links=[('Code source', 'https://github.com/harounambaye/Woolu-AI')]),
    dict(key='teranga', kicker='Data engineering · BI · Étude de cas', title='Teranga Shop',
         lede=("Un entrepôt de données pour une boutique en ligne fictive, modélisé en Data Vault 2.0 et "
               "déployé sur Microsoft Fabric."),
         desc=("Ingestion orchestrée par Data Factory, transformations dans le Lakehouse avec des notebooks "
               "Spark en insertion seule, puis restitution dans Power BI en Direct Lake."),
         tags=['Data Vault 2.0', 'Microsoft Fabric', 'Data Factory', 'Lakehouse', 'Spark', 'Power BI'],
         visual=('flow', {}),
         links=[('Code source', 'https://github.com/harounambaye/datavault2-ecommerce-fabric')]),
]

PILLARS = [
    ('Agents IA supervisés', "Orchestrer un LLM sans lui laisser le dernier mot : garde-fous, validation humaine, "
     "observabilité, tests automatisés.", 'LangGraph · LLM · Human-in-the-loop · Prompt engineering · Évaluation',
     'Sama Kër'),
    ('IA vocale et recherche', "Comprendre une question parlée, trouver la bonne réponse, et savoir dire quand on "
     "ne sait pas.", 'faster-whisper · Embeddings · BM25 · Edge TTS · Claude · Groq', 'VoxIA'),
    ('Data engineering et BI', "Préparer, modéliser et restituer la donnée, de la source jusqu'au tableau de bord.",
     'Microsoft Fabric · Power BI · Data Factory · SQL · Pandas · scikit-learn', 'Teranga Shop'),
    ('Cloud et intégration', "Faire sortir un modèle du notebook : fonctions serverless, API, application web, "
     "mobile ou de bureau, au moindre coût.",
     'AWS Lambda · S3 · CloudFormation · FastAPI · PostgreSQL · React · Flutter · Rust', 'Jaay'),
]

WORKS = [  # (titre, lien, libellé du lien, ce que c'est, stack)
    ('eSenGuide', 'https://esenguide.vercel.app', 'démo',
     "Assistant conversationnel qui guide les citoyens sénégalais dans leurs démarches administratives.",
     'React · FastAPI · Llama 3.3 70B · Groq'),
    ('BatteryCheck', 'https://harounambaye.github.io/BatteryCheck/', 'télécharger',
     "L'état de santé de la batterie d'un portable, en un clic. Natif, local, sans droits administrateur.",
     'Rust · Windows · macOS · Linux'),
    ('Atelier de couture', 'https://github.com/harounambaye/atelier-couture-api', 'code',
     "Back-end d'un atelier à Dakar : clients, mesures, commandes, paiements, livraisons, rôles.",
     'FastAPI · PostgreSQL · JWT · Docker · pytest'),
    ('CEEDRT', 'https://www.ceedrt.com', 'site',
     "Plateforme du Collectif des élèves et étudiants pour le développement de la région de Tambacounda.",
     'Client réel'),
    ('Prestige Lavage Automobile', 'https://prestigelavage.com', 'site',
     "Site vitrine responsive et bilingue, français et anglais.", 'Client réel · Saly'),
    ('Flux temps réel avec Apache Storm', 'https://github.com/harounambaye/ApacheStorm', 'code',
     "Topologie de traitement de flux continus : un spout, des bolts, en Python.", 'Big Data · Temps réel'),
    ('ArchiveDocPro', None, None,
     "GED avec armoire virtuelle, hiérarchie documentaire et stockage sécurisé sur NAS. Projet privé, démo sur demande.",
     'Gestion documentaire'),
    ('HM Education', 'https://hmeducation.lovestoblog.com/gestionCoursEtSalles/index.html', 'site',
     "Gestion des travaux pratiques, des emplois du temps et des ressources pédagogiques.", 'Éducation'),
]

LABO = [  # (titre, lien, ce qu'il montre, stack)
    ('SmartSensor ML', 'https://github.com/harounambaye/SmartSensor_SKL_ML',
     "Prédire l'état de capteurs IoT (OK, alerte, erreur) à partir de leurs mesures.", 'scikit-learn · KNN'),
    ('Prédiction énergétique', 'https://github.com/harounambaye/Tensorflow_Iot_Energy_Prediction',
     "Réseau de neurones qui prédit la consommation d'un bâtiment.", 'TensorFlow · Keras'),
    ('Avis clients', 'https://github.com/harounambaye/CustomerReviewPreprocessing',
     "Nettoyage et vectorisation de textes pour l'analyse de sentiments.", 'NLP · Python'),
    ('Images de déchets', 'https://github.com/harounambaye/WasteImagePreprocessing',
     "Audit et préparation d'un jeu d'images pour la classification.", 'Vision · Python'),
    ('AI Business Assistant', 'https://github.com/harounambaye/ai-business_assistant',
     "Conception progressive des prompts d'un assistant polyvalent.", 'Prompt engineering'),
    ('SmartClean Data', 'https://github.com/harounambaye/SmartCleanData',
     "Nettoyage de données de bâtiments intelligents, preprocessing sans fuite de données.", 'scikit-learn · Pandas'),
    ('Pipeline IoT', 'https://github.com/harounambaye/Iot_Data_Pipeline_Pandas',
     "Données de capteurs de bâtiments préparées pour la détection d'anomalies.", 'Pandas'),
    ('Analyse IoT', 'https://github.com/harounambaye/Seaborn_Iot_Analysis',
     "Analyse exploratoire de mesures de capteurs : température, humidité, pression, énergie.", 'Seaborn · Pandas'),
    ('Visualisation IoT', 'https://github.com/harounambaye/Iot_Sensor_Data_Visualization',
     "Tendances, comparaison des bâtiments et valeurs anormales, en graphiques.", 'Matplotlib · Pandas'),
    ('Capteurs et NumPy', 'https://github.com/harounambaye/Numpy_IoT_Sensor_Analysis',
     "Statistiques, normalisation et détection d'anomalies sur des températures.", 'NumPy'),
    ('Gestion commerciale', 'https://github.com/harounambaye/GestionCommercialeJEE',
     "Stocks, produits, employés et salaires, en architecture multicouche.", 'Java EE · EJB · PrimeFaces'),
    ('Commande et livraison', 'https://github.com/harounambaye/omg_food',
     "Commandes, préparation et suivi des livraisons d'un restaurant.", 'PHP'),
    ('Gestion des commandes', None,
     "Versions desktop et web, authentification par une API REST Java.", 'WPF · ASP.NET · PostgreSQL'),
    ('GestacheHM', 'https://github.com/harounambaye/GestacheHM',
     "Projet de développement mobile, Master 2024-2025.", 'Flutter · Dart'),
    ('AI Workspace', 'https://github.com/harounambaye/AI-Workspace',
     "Portail d'accès aux services d'IA d'une entreprise.", 'HTML · CSS · JS'),
    ('Atelier Linux', 'https://github.com/harounambaye/Atelier-Linux',
     "Environnement de développement IA sous Linux, automatisé par un script Bash.", 'Bash · Linux'),
    ('Sécurité réseau', 'https://github.com/harounambaye/Pfsense',
     "Pare-feu pfSense : configuration et règles de filtrage. Master 1.", 'pfSense'),
    ('Hamming et code cyclique', SITE + '/assets/docs/rapport-code-hamming-code-cyclique.pdf',
     "Détection et correction d'erreurs de transmission. Rapport, Licence 2.", 'PDF'),
]

EXPERIENCE = [
    ('2026', 'Développeur fullstack', 'SIAGE Conseils, Dakar'),
    ('2025', 'Chargé de formation, IA et programmation',
     "Centre d'Énergie Solaire, d'Hygiène et de la Formation Professionnelle"),
    ('2023 – 2025', 'Enseignant vacataire en informatique', 'IITEM, cycle BTS'),
    ('2023', 'Chargé de formation, bureautique et web', 'Business Academy Formation'),
]
FORMATION = [
    ('2026', 'Master 2 Business Intelligence', 'Université Cheikh Anta Diop, FST'),
    ('2026', 'Parcours Intelligence artificielle', 'Sonatel Academy, Orange Digital Center'),
    ('2025', "Master 1 Systèmes d'information répartis", 'Université Cheikh Anta Diop, FST'),
    ('2024', 'Licence en informatique', 'Université Cheikh Anta Diop, FST'),
    ('2020', 'Baccalauréat S2', 'Académia Limamoulaye, Dakar'),
]
TEACHING = "Autorisation officielle d'enseigner dans les établissements privés du Sénégal."

STACK = [
    ('Agents et LLM', 'LangGraph, human-in-the-loop, prompt engineering, évaluation, Claude, Groq, Amazon Bedrock'),
    ('IA et ML', 'Machine learning, deep learning, NLP, IA générative, scikit-learn, TensorFlow, Keras, Streamlit'),
    ('Voix', 'faster-whisper, embeddings, BM25, Edge TTS, Amazon Transcribe'),
    ('Data et BI', 'Microsoft Fabric, Power BI, Data Factory, Lakehouse, Data Warehouse, Pandas, '
                   'Excel avancé (Power Query, Power Pivot)'),
    ('Bases de données', 'SQL, PostgreSQL, MySQL, SQL Server, Oracle, MongoDB, DynamoDB, modélisation de données'),
    ('Cloud', 'AWS : Lambda, S3, CloudFront, Rekognition, Transcribe, Bedrock, CloudFormation'),
    ('Développement', 'Python, FastAPI, React, Flutter, Rust, JavaScript, PHP, Java EE, C et C++, Dart, HTML et CSS'),
    ('Collecte terrain', 'ODK, KoboToolbox, CSPro, Google Forms'),
    ('Réseau et sécurité', "pfSense, filtrage, codes correcteurs d'erreurs, maintenance"),
    ('Outils', 'Docker, Git, GitHub, GitLab, Linux, Bash, BPMN, UML, Figma, Trello'),
]
LANGUES = 'Français et pulaar courants · anglais intermédiaire (documentation technique)'

HEADERS = {
    'travaux': ('01', 'Travaux', 'Études de cas',
                "Cinq projets choisis pour ce qu'ils prouvent : des IA qui laissent la décision à l'humain, "
                "qui savent dire « je ne sais pas », qui résistent à la manipulation, et des données bien modélisées."),
    'expertise': ('02', 'Expertise', "Ce que j'apporte à une équipe",
                  'Quatre domaines, chacun relié à un projet qui le prouve.'),
    'autres': ('03', 'Labo', 'Autres réalisations',
               "Des produits d'IA, des outils publiés, et des sites livrés à de vrais clients."),
    'parcours': ('04', 'Parcours', 'Parcours',
                 "Trois ans d'enseignement de l'informatique, avant et pendant un master en Business Intelligence."),
    'outils': ('05', 'Outils', 'Boîte à outils', 'Les langages, plateformes et méthodes de ces projets.'),
}


# ---------------------------------------------------------------------------
# Outils de mise en page
# ---------------------------------------------------------------------------
def new(w, title):
    s = Svg(w, 10, title)
    s.css.append(ANIM)
    return s


def finish(s, t, h, rx=0):
    s.h = math.ceil(h)
    s.body.insert(0, f'<rect width="{s.w}" height="{s.h}" rx="{rx}" fill="{t["bg"]}"/>')
    return s


def rect(x, y, w, h, rx=0, fill='none', stroke=None, sw=1, extra=''):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{extra}/>'


def hline(x1, x2, y, color, sw=1):
    return f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="{sw}"/>'


def role_line(s, t, x, y, size, maxw, lh):
    """« AI Engineer | Data Analytics | Business Intelligence », replié sur les séparateurs."""
    cx, sep = x, ' | '
    for i, seg in enumerate(ROLE):
        if i:
            s.add(s.text(cx, y, sep, 'M', size, t['ink3'])); cx += measure(sep, 'M', size)
        w = measure(seg, 'M', size)
        if cx + w > x + maxw and cx > x:
            cx, y = x, y + lh
        s.add(s.text(cx, y, seg, 'M', size, t['ink'])); cx += w
    return y


def mark(s, t, x, y, size):
    """Le monogramme du portfolio : carré noir, « HM », point orange."""
    s.add(rect(x, y, size, size, rx=size * 0.22, fill=t['ink']),
          s.text(x + size / 2, y + size * 0.62, 'HM', 'B', size * 0.38, t['on_ink'], anchor='middle', ls=-0.3),
          f'<circle cx="{x + size - 1}" cy="{y + 1}" r="{size * 0.15:.1f}" fill="{t["accent"]}" '
          f'stroke="{t["bg"]}" stroke-width="{size * 0.07:.1f}"/>')


# ---------------------------------------------------------------------------
# Hero : titre, rôle, et la figure du portfolio (anomalie + attribution de Shapley)
# ---------------------------------------------------------------------------
def series(n=58):
    rnd = random.Random(11)
    vals = []
    for i in range(n):
        v = 0.56 + 0.10 * math.sin(i / 6.5) - 0.16 * math.exp(-((i - 33) / 6.5) ** 2) + rnd.uniform(-0.035, 0.035)
        vals.append(v)
    vals[45] = 0.04  # l'anomalie (0 = haut du graphique)
    return vals


def figure(s, t, x, y, w, f):
    """Carte « flux de capteurs » ; f = facteur de taille du texte. Renvoie la hauteur."""
    pad = 22 * f
    s.add(rect(x, y, w, 10, 0))  # placeholder remplacé plus bas
    idx = len(s.body) - 1
    # en-tête
    hy = y + 36 * f
    head = 'Flux de capteurs · fenêtre glissante'
    if measure(head, 'MO', 14 * f) + measure('données simulées', 'MO', 14 * f) + 2 * pad + 24 > w:
        head = 'Flux de capteurs'
    s.add(s.text(x + pad, hy, head, 'MO', 14 * f, t['ink2']))
    s.add(s.text(x + w - pad, hy, 'données simulées', 'MO', 14 * f, t['ink3'], anchor='end'))
    top = y + 56 * f
    s.add(hline(x, x + w, top, t['line']))
    # graphique
    ch = 190 * f
    c0, c1 = top + 26 * f, top + ch - 14 * f
    b0, b1 = c0 + (c1 - c0) * 0.30, c0 + (c1 - c0) * 0.86
    s.add(rect(x + 1, b0, w - 2, b1 - b0, fill=t['band']),
          f'<line x1="{x}" y1="{b0:.1f}" x2="{x + w}" y2="{b0:.1f}" stroke="{t["line2"]}" stroke-dasharray="3 4"/>',
          f'<line x1="{x}" y1="{b1:.1f}" x2="{x + w}" y2="{b1:.1f}" stroke="{t["line2"]}" stroke-dasharray="3 4"/>')
    vals = series()
    gx0, gx1 = x + pad * 0.6, x + w - pad * 0.6
    pts = [(gx0 + (gx1 - gx0) * i / (len(vals) - 1), c0 + (c1 - c0) * v) for i, v in enumerate(vals)]
    s.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" '
          f'stroke="{t["ink3"]}" stroke-width="{1.1 * f:.2f}" stroke-linejoin="round"/>')
    s.add(''.join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{2.6 * f:.1f}" fill="{t["ink"]}"/>'
                  for i, (a, b) in enumerate(pts) if i != 45))
    ax, ay = pts[45]
    s.add(f'<line x1="{ax:.1f}" y1="{top:.1f}" x2="{ax:.1f}" y2="{top + ch:.1f}" stroke="{t["accent"]}" '
          f'stroke-opacity=".45"/>',
          f'<circle class="pulse" cx="{ax:.1f}" cy="{ay:.1f}" r="{7 * f:.1f}" fill="{t["accent"]}"/>',
          f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{11 * f:.1f}" fill="none" stroke="{t["accent"]}" stroke-width="{2 * f:.1f}"/>',
          f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{5 * f:.1f}" fill="{t["accent"]}"/>')
    lx = ax - 18 * f
    s.add(s.text(lx, ay + 5 * f, 'anomalie', 'MO', 13 * f, t['accent_ink'], anchor='end'))
    # attribution
    y2 = top + ch
    s.add(hline(x, x + w, y2, t['line']))
    qy = y2 + 34 * f
    s.add(s.text(x + pad, qy, 'Pourquoi cette alerte ?', 'MO5', 14 * f, t['ink']))
    s.add(s.text(x + w - pad, qy, 'contribution au score', 'MO', 13 * f, t['ink3'], anchor='end'))
    rows = [('Température', 0.43), ('Vibration', -0.10), ('Pression', 0.08), ('Débit', 0.03)]
    zero = x + w * 0.52
    unit = (w - pad - measure('+0,43', 'MO5', 14 * f) - 14 * f - (zero - x)) / 0.43
    ry = qy + 38 * f
    for i, (lab, v) in enumerate(rows):
        main = i == 0
        s.add(s.text(x + pad, ry, lab, 'M' if main else 'R', 16 * f, t['ink'] if main else t['ink2']))
        bw = abs(v) * unit
        bx = zero if v >= 0 else zero - bw
        cls = 'grow' if v >= 0 else 'growl'
        s.add(f'<rect class="{cls}" style="animation-delay:{0.15 * i:.2f}s" x="{bx:.1f}" y="{ry - 11 * f:.1f}" '
              f'width="{bw:.1f}" height="{11 * f:.1f}" rx="{2 * f:.1f}" fill="{t["accent"] if main else t["ink3"]}"/>')
        val = ('+' if v >= 0 else '−') + f'{abs(v):.2f}'.replace('.', ',')
        s.add(s.text(x + w - pad, ry, val, 'MO5' if main else 'MO', 14 * f, t['ink'] if main else t['ink2'], anchor='end'))
        ry += 33 * f
    s.add(f'<line x1="{zero:.1f}" y1="{qy + 16 * f:.1f}" x2="{zero:.1f}" y2="{ry - 22 * f:.1f}" stroke="{t["line2"]}"/>')
    y3 = ry - 8 * f
    s.add(hline(x, x + w, y3, t['line']))
    s.add(s.text(x + pad, y3 + 32 * f, 'Score 0,86 · seuil 0,75', 'MO', 13 * f, t['ink2']))
    s.add(s.text(x + w - pad, y3 + 32 * f, 'attribution de Shapley', 'MO', 13 * f, t['ink3'], anchor='end'))
    h = y3 + 52 * f - y
    s.body[idx] = rect(x + 0.5, y + 0.5, w - 1, h - 1, rx=16, fill=t['paper'], stroke=t['line'])
    return h


def hero(t, m):
    title = f'{NAME}, {ROLE_TXT}. Des IA qui rendent des comptes.'
    if not m:
        s = new(1200, title)
        mark(s, t, 2, 8, 44)
        s.add(s.text(60, 39, NAME, 'B', 23, t['ink'], ls=-0.3))
        sw = measure(STATUS, 'R', 17)
        s.add(f'<circle class="blink" cx="{1198 - sw - 16:.1f}" cy="{33:.1f}" r="5" fill="{t["accent"]}"/>',
              s.text(1198, 39, STATUS, 'R', 17, t['ink2'], anchor='end'))
        y = 178
        for ln in HEADLINE:
            s.add(s.text(0, y, ln, 'B', 80, t['ink'], ls=-2.8)); y += 80
        y = role_line(s, t, 2, y + 26, 24, 600, 34)
        y = s.lines(2, y + 46, LEDE, 'R', 20, 560, 31, t['ink2'])
        fh = figure(s, t, 648, 92, 550, 1.0)
        return finish(s, t, max(y, 92 + fh) + 8)
    s = new(600, title)
    mark(s, t, 2, 6, 52)
    s.add(s.text(70, 42, NAME, 'B', 28, t['ink'], ls=-0.3))
    s.add(f'<circle class="blink" cx="8" cy="{110:.1f}" r="6" fill="{t["accent"]}"/>',
          s.text(24, 118, STATUS, 'R', 22, t['ink2']))
    y = 222
    for ln in HEADLINE:
        s.add(s.text(0, y, ln, 'B', 84, t['ink'], ls=-3)); y += 84
    y = role_line(s, t, 2, y + 22, 28, 596, 40)
    y = s.lines(2, y + 50, LEDE, 'R', 25, 596, 38, t['ink2'])
    fh = figure(s, t, 1, y + 14, 598, 1.32)
    return finish(s, t, y + 14 + fh + 4)


# ---------------------------------------------------------------------------
# Boutons
# ---------------------------------------------------------------------------
BUTTONS = [('portfolio', 'Voir mon portfolio', 'globe', True), ('email', 'Email', 'mail', False),
           ('linkedin', 'LinkedIn', 'linkedin', False), ('whatsapp', 'WhatsApp', 'phone', False)]


def button(t, label, ico, primary):
    h, size, pad, isz = 52, 17, 22, 18
    w = pad + isz + 10 + measure(label, 'M', size) + pad
    s = Svg(math.ceil(w) + 2, h + 2, label)
    fill, fg = (t['ink'], t['on_ink']) if primary else (t['bg'], t['ink'])
    s.add(rect(1, 1, w, h, rx=h / 2, fill=fill, stroke=None if primary else t['line2'], sw=1.2))
    s.add(icon(ico, 1 + pad, 1 + (h - isz) / 2, isz, fg, 1.8))
    s.add(s.text(1 + pad + isz + 10, 1 + h / 2 + size * 0.36, label, 'M', size, fg))
    return s


# ---------------------------------------------------------------------------
# En-têtes de section
# ---------------------------------------------------------------------------
def header(t, m, key):
    num, label, title, sub = HEADERS[key]
    W = 600 if m else 1200
    s = Svg(W, 10, f'{num}, {title}. {sub}')
    f = 1.3 if m else 1.0
    s.add(hline(0, W, 1, t['line']))
    s.add(s.text(0, 40 * f, num, 'MO5', 15 * f, t['accent_ink']))
    s.add(s.text(34 * f, 40 * f, label.upper(), 'MO', 15 * f, t['ink3'], ls=1.2))
    ts = 44 if not m else 46
    y = 40 * f + (58 if not m else 74)
    for ln in wrap(title, 'B', ts, W - 4, -1.2):
        s.add(s.text(0, y, ln, 'B', ts, t['ink'], ls=-1.2)); y += ts * 1.1
    y += (40 if not m else 50) - ts * 1.1
    y = s.lines(0, y, sub, 'R', 20 if not m else 24, W * (0.78 if not m else 1), 30 if not m else 36, t['ink2'])
    return finish(s, t, y + 4)


# ---------------------------------------------------------------------------
# Études de cas
# ---------------------------------------------------------------------------
def wave(s, t, x, y, w, h, n=46):
    rnd = random.Random(5)
    bw = w / n
    out = []
    for i in range(n):
        a = (0.25 + 0.75 * abs(math.sin(i / 3.1)) * (0.55 + 0.45 * rnd.random())) * h
        out.append(f'<rect x="{x + i * bw:.1f}" y="{y + (h - a) / 2:.1f}" width="{bw * 0.55:.1f}" height="{a:.1f}" '
                   f'rx="{bw * 0.27:.1f}" fill="{t["accent"] if i < n * 0.4 else t["ink3"]}"/>')
    s.add(''.join(out))


def bubble(s, t, x, y, w, f, label, quote, kind):
    """Message d'entrée (e-mail, vocal, SMS). Renvoie la hauteur."""
    pad = 18 * f
    lines = wrap(quote, 'M', 17 * f, w - 2 * pad)
    h = pad + 18 * f + 12 * f + len(lines) * 25 * f + (40 * f if kind == 'voice' else 0) + pad - 6 * f
    s.add(rect(x, y, w, h, rx=12 * f, fill=t['bg'], stroke=t['line']))
    ic = {'mail': 'mail', 'voice': 'phone', 'sms': 'phone'}[kind]
    s.add(icon(ic, x + pad, y + pad - 1 * f, 15 * f, t['ink3'], 1.8))
    s.add(s.text(x + pad + 22 * f, y + pad + 12 * f, label, 'MO', 13 * f, t['ink3']))
    ty = y + pad + 18 * f + 22 * f
    for ln in lines:
        s.add(s.text(x + pad, ty, ln, 'M', 17 * f, t['ink'])); ty += 25 * f
    if kind == 'voice':
        wave(s, t, x + pad, ty - 10 * f, w - 2 * pad, 30 * f)
    return h


def v_steps(s, t, x, y, w, f, kind, label, quote, steps):
    pad = 24 * f
    ix, iw = x + pad, w - 2 * pad
    cy = y + pad
    cy += bubble(s, t, ix, cy, iw, f, label, quote, kind) + 30 * f
    step = 54 * f
    nx = ix + 9 * f
    s.add(f'<line x1="{nx:.1f}" y1="{cy:.1f}" x2="{nx:.1f}" y2="{cy + step * (len(steps) - 1):.1f}" '
          f'stroke="{t["line2"]}" stroke-width="{1.5 * f:.1f}"/>')
    for st in steps:
        title, sub, hi = (st + (False,))[:3]
        if hi:
            s.add(f'<circle class="pulse" cx="{nx:.1f}" cy="{cy:.1f}" r="{6 * f:.1f}" fill="{t["accent"]}"/>',
                  f'<circle cx="{nx:.1f}" cy="{cy:.1f}" r="{7 * f:.1f}" fill="{t["accent"]}"/>')
        else:
            s.add(f'<circle cx="{nx:.1f}" cy="{cy:.1f}" r="{5 * f:.1f}" fill="{t["paper"]}" '
                  f'stroke="{t["ink2"]}" stroke-width="{1.5 * f:.1f}"/>')
        s.add(s.text(ix + 30 * f, cy + 5 * f, title, 'M', 17 * f, t['accent_ink'] if hi else t['ink']))
        s.add(s.text(ix + 30 * f, cy + 26 * f, sub, 'MO', 14 * f, t['ink3']))
        cy += step
    return cy - step + 28 * f + pad - y


def v_incident(s, t, x, y, w, f):
    pad = 24 * f
    ix, iw = x + pad, w - 2 * pad
    cy = y + pad
    cy += bubble(s, t, ix, cy, iw, f, 'SMS reçu',
                 '« Votre compte sera bloqué. Envoyez le code reçu par SMS pour le débloquer. »', 'sms') + 26 * f
    s.add(s.text(ix, cy, 'Analyse', 'MO', 13 * f, t['ink3'])); cy += 14 * f
    for lab, val, hi in [("Type d'incident", "Tentative d'hameçonnage", False), ('Risque estimé', 'Élevé', True)]:
        s.add(hline(ix, ix + iw, cy, t['line'])); cy += 32 * f
        s.add(s.text(ix, cy, lab, 'R', 15.5 * f, t['ink2']))
        if hi:
            pw = measure(val, 'M', 14 * f) + 24 * f
            s.add(rect(ix + iw - pw, cy - 19 * f, pw, 27 * f, rx=13.5 * f, fill=t['accent']),
                  s.text(ix + iw - pw / 2, cy - 1 * f, val, 'M', 14 * f, '#0c0c0d', anchor='middle'))
        else:
            s.add(s.text(ix + iw, cy, val, 'M', 15.5 * f, t['ink'], anchor='end'))
        cy += 14 * f
    s.add(hline(ix, ix + iw, cy, t['line'])); cy += 34 * f
    s.add(s.text(ix, cy, 'À faire maintenant', 'MO', 13 * f, t['ink3'])); cy += 30 * f
    for a in ['Ne communiquez aucun code', 'Contactez le service officiel de votre opérateur']:
        s.add(icon('check', ix, cy - 15 * f, 18 * f, t['accent_ink'], 2.2),
              s.text(ix + 28 * f, cy, a, 'R', 15.5 * f, t['ink'])); cy += 28 * f
    cy += 8 * f
    bh = 44 * f
    s.add(rect(ix, cy, iw, bh, rx=bh / 2, fill=t['ink']),
          s.text(ix + iw / 2, cy + bh / 2 + 5.5 * f, 'Préparer ma réclamation (PDF)', 'M', 15 * f, t['on_ink'], anchor='middle'))
    cy += bh + 26 * f
    s.add(s.text(ix, cy, "Écran d'illustration, non issu du produit.", 'MO', 12 * f, t['ink3']))
    return cy + pad - 6 * f - y


def v_flow(s, t, x, y, w, f):
    pad = 24 * f
    ix, iw = x + pad, w - 2 * pad
    cy = y + pad
    boxes = [('Sources', 'Données e-commerce'), ('Orchestration', 'Data Factory'), ('Stockage', 'OneLake · Lakehouse'),
             ('Modélisation · Data Vault 2.0', None), ('Restitution', 'Power BI · Direct Lake')]
    gap = 30 * f
    for i, (lab, val) in enumerate(boxes):
        if val is None:
            bh = 128 * f
            s.add(rect(ix, cy, iw, bh, rx=10 * f, fill=t['bg'], stroke=t['accent'], sw=1.6 * f))
            s.add(s.text(ix + 16 * f, cy + 26 * f, lab.upper(), 'MO', 11.5 * f, t['accent_ink'], ls=0.6 * f))
            sub = [('Hubs', 'clés métier'), ('Links', 'relations'), ('Satellites', 'historique')]
            sw = (iw - 32 * f - 2 * 10 * f) / 3
            for j, (a, b) in enumerate(sub):
                sx = ix + 16 * f + j * (sw + 10 * f)
                s.add(rect(sx, cy + 42 * f, sw, 68 * f, rx=8 * f, fill=t['paper'], stroke=t['line']),
                      s.text(sx + 12 * f, cy + 70 * f, a, 'M', 15.5 * f, t['ink']),
                      s.text(sx + 12 * f, cy + 94 * f, b, 'MO', 12 * f, t['ink3']))
        else:
            bh = 62 * f
            s.add(rect(ix, cy, iw, bh, rx=10 * f, fill=t['bg'], stroke=t['line']))
            s.add(s.text(ix + 16 * f, cy + 24 * f, lab.upper(), 'MO', 11.5 * f, t['ink3'], ls=0.6 * f))
            s.add(s.text(ix + 16 * f, cy + 47 * f, val, 'M', 16 * f, t['ink']))
        cy += bh
        if i < len(boxes) - 1:
            mx = ix + iw / 2
            s.add(f'<line x1="{mx:.1f}" y1="{cy + 4 * f:.1f}" x2="{mx:.1f}" y2="{cy + gap - 6 * f:.1f}" '
                  f'stroke="{t["ink3"]}" stroke-width="{1.5 * f:.1f}"/>',
                  f'<path d="M{mx - 5 * f:.1f} {cy + gap - 11 * f:.1f} L{mx:.1f} {cy + gap - 5 * f:.1f} '
                  f'L{mx + 5 * f:.1f} {cy + gap - 11 * f:.1f}" fill="none" stroke="{t["ink3"]}" '
                  f'stroke-width="{1.5 * f:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
            cy += gap
    return cy + pad - y


def draw_visual(s, t, c, x, y, w, f):
    kind, kw = c['visual']
    if kind == 'steps':
        return v_steps(s, t, x, y, w, f, **kw)
    return {'incident': v_incident, 'flow': v_flow}[kind](s, t, x, y, w, f)


def case_text(s, t, c, x, y, w, sz):
    """Colonne texte d'une étude de cas ; sz = tailles. Renvoie la position finale."""
    kick = ' '.join(seg.replace(' ', '\u00a0') + '\u00a0·' for seg in c['kicker'].split(' · '))[:-2]
    for ln in wrap(kick, 'MO', sz['k'], w):
        s.add(s.text(x, y, ln, 'MO', sz['k'], t['accent_ink'])); y += sz['k'] * 1.6
    y += sz['t'] * 0.95
    for ln in wrap(c['title'], 'B', sz['t'], w, -1):
        s.add(s.text(x, y, ln, 'B', sz['t'], t['ink'], ls=-1)); y += sz['t'] * 1.12
    y += sz['l'] * 0.6
    y = s.lines(x, y, c['lede'], 'M', sz['l'], w, sz['l'] * 1.45, t['ink'])
    y += sz['d'] * 0.5
    y = s.lines(x, y, c['desc'], 'R', sz['d'], w, sz['d'] * 1.5, t['ink2'])
    if c.get('kpis'):
        y += sz['d'] * 0.6
        s.add(hline(x, x + w, y, t['line']))
        n = len(c['kpis']) if len(c['kpis']) > 1 else 2
        cw = w / n
        top = y
        bottom = y
        for i, (v, lab) in enumerate(c['kpis']):
            kx = x + i * cw
            yy = top + sz['v'] * 1.45
            s.add(s.text(kx, yy, v, 'B', sz['v'], t['ink'], ls=-1))
            yy += sz['kl'] * 1.7
            yy = s.lines(kx, yy, lab, 'R', sz['kl'], cw - 18, sz['kl'] * 1.4, t['ink2'])
            bottom = max(bottom, yy)
        y = bottom - sz['kl'] * 1.4 + sz['kl'] * 0.6
    if c.get('tags'):
        y += sz['d'] * 1.2
        y += s.pills(x, y, c['tags'], w, font='MO', size=sz['tg'], pad=sz['tg'] * 0.85, h=sz['tg'] * 2.1,
                     stroke=t['line2'], color=t['ink2'], gap=8, row_gap=8)
    return y


def case(t, m, c):
    title = f"{c['title']}. {c['lede']} {c['desc']}"
    if c.get('kpis'):
        title += ' ' + ' ; '.join(f'{v} {lab}' for v, lab in c['kpis']) + '.'
    if not m:
        s = new(1200, title)
        sz = dict(k=15, t=40, l=21, d=19, v=36, kl=15.5, tg=14)
        ty = case_text(s, t, c, 40, 66, 540, sz)
        vx, vw = 630, 530
        s.add(rect(0, 0, 0, 0))
        idx = len(s.body) - 1
        vh = draw_visual(s, t, c, vx, 40, vw, 1.0)
        H = max(ty + 40, 40 + vh + 40)
        s.body[idx] = rect(vx, 40, vw, vh, rx=14, fill=t['paper'])
        s.body.insert(0, rect(0.5, 0.5, 1199, H - 1, rx=20, fill=t['bg'], stroke=t['line']))
        return finish(s, t, H)
    s = new(600, title)
    sz = dict(k=19, t=46, l=25, d=23, v=42, kl=19, tg=18)
    ty = case_text(s, t, c, 30, 70, 540, sz)
    s.add(rect(0, 0, 0, 0))
    idx = len(s.body) - 1
    vy = ty + 30
    vh = draw_visual(s, t, c, 16, vy, 568, 1.3)
    s.body[idx] = rect(16, vy, 568, vh, rx=16, fill=t['paper'])
    H = vy + vh + 16
    s.body.insert(0, rect(0.5, 0.5, 599, H - 1, rx=22, fill=t['bg'], stroke=t['line']))
    return finish(s, t, H)


# ---------------------------------------------------------------------------
# Expertise, parcours, boîte à outils, contact
# ---------------------------------------------------------------------------
def pillars(t, m):
    title = ' '.join(f'{a} : {b} Outils : {c}. Preuve : {d}.' for a, b, c, d in PILLARS)
    W = 600 if m else 1200
    s = new(W, title)
    cols = 1 if m else 2
    gap = 48
    cw = (W - gap * (cols - 1)) / cols
    f = 1.25 if m else 1.0
    y0, row_h, bottoms = 0, [], []
    y_row = 0
    for i, (name, text, tools, proof) in enumerate(PILLARS):
        col = i % cols
        if col == 0 and i:
            y_row = max(bottoms[-cols:]) + 40 * f
        x = col * (cw + gap)
        y = y_row
        s.add(hline(x, x + cw, y + 1, t['ink']))
        y += 42 * f
        s.add(s.text(x, y, f'0{i + 1}', 'MO5', 14 * f, t['accent_ink']))
        y += 44 * f
        s.add(s.text(x, y, name, 'B', 27 * f, t['ink'], ls=-0.6))
        y += 38 * f
        y = s.lines(x, y, text, 'R', 19 * f, cw - 10, 29 * f, t['ink2'])
        y += 8 * f
        y = s.lines(x, y, tools.replace(' · ', '\u00a0· '), 'MO', 14.5 * f, cw - 10, 23 * f, t['ink3'])
        y += 16 * f
        s.add(s.text(x, y, f'Preuve : {proof}', 'M', 15.5 * f, t['ink']))
        pw = measure(f'Preuve : {proof}', 'M', 15.5 * f)
        s.add(hline(x, x + pw, y + 6 * f, t['accent'], 1.6 * f))
        bottoms.append(y + 10 * f)
    return finish(s, t, max(bottoms) + 6)


def timeline(t, m):
    def col(s, x, y, w, title, rows, f, note=None):
        s.add(s.text(x, y, title, 'B', 24 * f, t['ink'], ls=-0.4)); y += 22 * f
        for yr, what, where in rows:
            s.add(hline(x, x + w, y, t['line'])); y += 34 * f
            s.add(s.text(x, y, yr, 'MO', 14 * f, t['accent_ink']))
            tx = x + 128 * f
            y = s.lines(tx, y, what, 'M', 17.5 * f, w - 128 * f - 8, 25 * f, t['ink'])
            y = s.lines(tx, y, where, 'R', 15.5 * f, w - 128 * f - 8, 23 * f, t['ink2']) + 2 * f
        s.add(hline(x, x + w, y, t['line']))
        if note:
            y += 32 * f
            y = s.lines(x, y, note, 'R', 15 * f, w, 22 * f, t['ink2'])
        return y
    title = ('Expérience. ' + ' ; '.join(f'{a} : {b}, {c}' for a, b, c in EXPERIENCE) + '. ' + TEACHING +
             ' Formation. ' + ' ; '.join(f'{a} : {b}, {c}' for a, b, c in FORMATION) + '.')
    if not m:
        s = new(1200, title)
        y1 = col(s, 0, 30, 570, 'Expérience', EXPERIENCE, 1.0, TEACHING)
        y2 = col(s, 630, 30, 570, 'Formation', FORMATION, 1.0)
        return finish(s, t, max(y1, y2) + 10)
    s = new(600, title)
    y = col(s, 0, 36, 600, 'Expérience', EXPERIENCE, 1.3, TEACHING)
    y = col(s, 0, y + 70, 600, 'Formation', FORMATION, 1.3)
    return finish(s, t, y + 10)


def stack(t, m):
    title = ' '.join(f'{a} : {b}.' for a, b in STACK) + f' Langues : {LANGUES}.'
    W = 600 if m else 1200
    s = new(W, title)
    f = 1.3 if m else 1.0
    y = 2
    for lab, val in STACK + [('Langues', LANGUES)]:
        s.add(hline(0, W, y, t['line']))
        if m:
            y += 36 * f
            s.add(s.text(0, y, lab.upper(), 'MO', 12.5 * f, t['ink3'], ls=0.8))
            y += 30 * f
            y = s.lines(0, y, val, 'R', 18 * f, W, 26 * f, t['ink']) - 26 * f + 22 * f
        else:
            y += 38
            s.add(s.text(0, y, lab.upper(), 'MO', 13, t['ink3'], ls=0.8))
            y = s.lines(250, y, val, 'R', 18.5, W - 250, 28, t['ink']) - 28 + 22
    s.add(hline(0, W, y, t['line']))
    return finish(s, t, y + 2)


def footer(t, m):
    title = f'Un projet data ou IA ? Parlons-en. Email : {EMAIL}. Basé à Dakar, originaire de Tambacounda.'
    W = 600 if m else 1200
    s = new(W, title)
    f = 1.3 if m else 1.0
    pad = 34 * f if m else 56
    y = pad + 10 * f
    s.add(s.text(pad, y, 'CONTACT', 'MO', 14 * f, t['inv_ink2'], ls=1.2))
    y += 76 * f if not m else 84
    big = 58 if not m else 52
    s.add(s.text(pad, y, 'Un projet data ou IA ?', 'B', big, t['inv_ink'], ls=-1.8))
    y += big * 1.05
    s.add(s.text(pad, y, 'Parlons-en', 'B', big, t['inv_ink'], ls=-1.8))
    dx = pad + measure('Parlons-en', 'B', big, -1.8) + big * 0.06
    s.add(f'<circle cx="{dx + big * 0.1:.1f}" cy="{y - big * 0.09:.1f}" r="{big * 0.1:.1f}" fill="{t["accent"]}"/>')
    y += 62 * f
    s.add(icon('mail', pad, y - 20 * f, 24 * f, t['accent'], 1.9),
          s.text(pad + 36 * f, y, EMAIL, 'M', 24 * f, t['inv_ink'], ls=-0.3))
    ew = measure(EMAIL, 'M', 24 * f, -0.3)
    s.add(hline(pad + 36 * f, pad + 36 * f + ew, y + 9 * f, t['accent'], 1.6 * f))
    y += 50 * f
    note = 'Basé à Dakar, originaire de Tambacounda. Ouvert aux postes et missions sur place ou à distance.'
    y = s.lines(pad, y, note, 'R', 17 * f, W - 2 * pad, 26 * f, t['inv_ink2'])
    y += 20 * f
    s.add(hline(pad, W - pad, y, t['inv_line']))
    y += 38 * f
    s.add(s.text(pad, y, f'© 2026 {NAME}', 'MO', 13 * f, t['inv_ink2']))
    s.add(s.text(W - pad, y, 'harouna-mbaye.netlify.app', 'MO', 13 * f, t['inv_ink'], anchor='end'))
    H = y + pad * 0.8
    s.body.insert(0, rect(0.5, 0.5, W - 1, H - 1, rx=22, fill=t['inv'],
                          stroke=t['inv_line'] if t['name'] == 'dark' else None))
    return finish(s, t, H)


# ---------------------------------------------------------------------------
# README
# ---------------------------------------------------------------------------
def pic(name, alt, width='100%', mobile=True, href=None):
    src = [f'    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/{name}-m-dark.svg" />',
           f'    <source media="(max-width: 600px)" srcset="assets/{name}-m.svg" />'] if mobile else []
    src.append(f'    <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg" />')
    out = '  <picture>\n' + '\n'.join(src) + f'\n    <img src="assets/{name}.svg" width="{width}" alt="{alt}" />\n  </picture>'
    if href:
        return f'<a href="{href}">\n{out}\n</a>'
    return out.replace('\n  ', '\n').lstrip()


def btn_html(key, label, href):
    return (f'<a href="{href}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-{key}-dark.svg" />'
            f'<img src="assets/btn-{key}.svg" height="52" alt="{label}" /></picture></a>')


def esc(s):
    return s.replace('"', '&quot;')


def readme(titles):
    b = []
    b.append(f'<!-- Profil GitHub de {NAME} · {ROLE_TXT}\n'
             '     Fichier généré par tools/build.py : modifier les contenus là-bas, puis relancer le script. -->\n')
    b.append(pic('hero', esc(titles['hero']), href=SITE) + '\n')
    buttons = [btn_html('portfolio', 'Voir mon portfolio', SITE),
               btn_html('email', f'Email : {EMAIL}', f'mailto:{EMAIL}'),
               btn_html('linkedin', 'LinkedIn', LINKEDIN),
               btn_html('whatsapp', 'WhatsApp : +221 77 473 39 90', WHATSAPP)]
    b.append('<p>\n  ' + '&nbsp;\n  '.join(buttons) + '\n</p>\n')
    b.append(f'Je suis **{NAME}**, AI engineer, avec une solide base en data analytics et en business intelligence. '
             "Je conçois des systèmes qui s'expliquent, se mesurent et laissent la décision finale à l'humain : "
             'agents IA supervisés, assistants vocaux, entrepôts de données sur Microsoft Fabric. '
             'Ancien développeur fullstack chez SIAGE Conseils, Master 2 Business Intelligence (UCAD) et parcours '
             'Intelligence artificielle à la Sonatel Academy.\n')
    b.append('<br/>\n')
    b.append(pic('h-travaux', esc(titles['h-travaux'])) + '\n')
    for c in CASES:
        b.append(pic(f"case-{c['key']}", esc(titles[f"case-{c['key']}"]), href=c['links'][0][1]))
        b.append('<p>' + ' &nbsp;·&nbsp; '.join(f'<a href="{u}"><b>{l}</b> ↗</a>' for l, u in c['links']) + '</p>\n')
    b.append('<br/>\n')
    b.append(pic('h-expertise', esc(titles['h-expertise'])) + '\n')
    b.append(pic('pillars', esc(titles['pillars'])) + '\n')
    b.append('<br/>\n')
    b.append(pic('h-autres', esc(titles['h-autres'])) + '\n')
    rows = ['| Projet | Ce que c\'est | Stack |', '|---|---|---|']
    for name, url, lab, what, st in WORKS:
        n = f'[**{name}**]({url})' if url else f'**{name}**'
        rows.append(f'| {n} | {what} | {st} |')
    b.append('\n'.join(rows) + '\n')
    b.append('<details>\n<summary><b>Labo, cours et archives</b> : expériences de machine learning, ateliers data '
             'de la Sonatel Academy, projets universitaires et premiers logiciels</summary>\n<br/>\n')
    rows = ['| Projet | Ce qu\'il montre | Stack |', '|---|---|---|']
    for name, url, what, st in LABO:
        n = f'[{name}]({url})' if url else name
        rows.append(f'| {n} | {what} | {st} |')
    b.append('\n'.join(rows) + '\n\n</details>\n')
    b.append('<br/>\n')
    b.append(pic('h-parcours', esc(titles['h-parcours'])) + '\n')
    b.append(pic('timeline', esc(titles['timeline'])) + '\n')
    b.append('<br/>\n')
    b.append(pic('h-outils', esc(titles['h-outils'])) + '\n')
    b.append(pic('stack', esc(titles['stack'])) + '\n')
    b.append('<br/>\n')
    b.append(pic('footer', esc(titles['footer']), href=f'mailto:{EMAIL}') + '\n')
    b.append('<p>\n  ' + '&nbsp;\n  '.join(buttons) + '\n</p>\n')
    return '\n'.join(b)


# ---------------------------------------------------------------------------
def main():
    os.makedirs(ASSETS, exist_ok=True)
    titles, total = {}, 0
    jobs = {'hero': hero, 'pillars': pillars, 'timeline': timeline, 'stack': stack, 'footer': footer}
    for key in HEADERS:
        jobs[f'h-{key}'] = (lambda k: (lambda t, m: header(t, m, k)))(key)
    for c in CASES:
        jobs[f"case-{c['key']}"] = (lambda cc: (lambda t, m: case(t, m, cc)))(c)
    for name, fn in jobs.items():
        for t in (LIGHT, DARK):
            for m in (False, True):
                s = fn(t, m)
                titles[name] = s.title
                suffix = ('-m' if m else '') + ('-dark' if t is DARK else '')
                total += s.save(os.path.join(ASSETS, f'{name}{suffix}.svg'))
    for key, label, ico, primary in BUTTONS:
        for t in (LIGHT, DARK):
            s = button(t, label, ico, primary)
            total += s.save(os.path.join(ASSETS, f'btn-{key}{"-dark" if t is DARK else ""}.svg'))
    with open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf8', newline='\n') as fh:
        fh.write(readme(titles))
    print(f'{len(os.listdir(ASSETS))} fichiers dans assets/, {total / 1024:.0f} Ko de SVG')


if __name__ == '__main__':
    sys.exit(main())
