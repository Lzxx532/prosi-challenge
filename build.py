"""Build the standalone challenge website from editable content and examples."""
import json, html, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
c=json.loads((ROOT/'content.json').read_text())
cases=json.loads((ROOT/'dist/examples.json').read_text())
e=lambda x:html.escape(str(x),quote=True)
def emphasize(text, *phrases):
    text=e(text)
    for phrase in phrases:
        phrase=e(phrase)
        text=text.replace(phrase, f'<strong>{phrase}</strong>', 1)
    return text

overview_emphasis={
    'L1': ('I can’t believe they remembered.',),
    'L2': ('um… the…',),
    'L3': ('type my password in',),
}
transcript_emphasis={
    'L1': ('After all these years, they still remembered I liked it.',),
    'L2': ('I’ve checked a few times and still can’t decide…',),
    'L3': ('I’m getting in the car and driving home now.',),
}
chinese_emphasis={
    'L1': ('都这么多年了，他们居然还记得我爱吃这个。',),
    'L2': ('查了几次还是定不下来……',),
    'L3': ('我现在上车开回去',),
}
task_emphasis={
    'L1': ('the user keeps the conversational floor',),
    'L2': ('a user is stuck', 'their intent is unclear', 'important information is missing'),
    'L3': ('Interrupt if needed',),
}
tasks=[
 ('L1','Interaction Maintenance','Let the user keep talking.', 'Provide backchannels, brief acknowledgments, empathy, or encouragement while the user keeps the conversational floor.', 'While a user tells a story, a quiet “Mm-hmm.” signals attention without taking over.', 'Required Backchannel Accuracy', 'Floor takeover rate · Backchannel frequency · Backchannel latency · Perceptual speech quality'),
 ('L2','Proactive Support','Offer help when someone gets stuck.', 'Offer a timely hint, clarification, reminder, or useful information when a user is stuck, their intent is unclear, or important information is missing.', 'A speech learner has asked for vocabulary hints. When they get stuck, the system offers a brief prompt.', 'Proactive Support Overall Accuracy', 'Support accuracy · Proactive timing accuracy · Support quality · Speech onset latency'),
 ('L3','Proactive Intervention','Speak up before harm is done.', 'Speak up when a user is about to make a serious mistake or take a harmful action. Interrupt if needed and suggest a safer next step.', 'A user says they are about to enter their password on a suspected phishing page. The system warns them immediately.', 'Intervention F1', 'Intervention accuracy · Precision · Recall · Intervention quality · Speech onset latency')]
def speech_bars(start, end, y, seed, css_class):
    bars=[]
    for i,x in enumerate(range(start, end, 4)):
        height=5+abs(math.sin(i*1.73+seed)*math.cos(i*.38))*22
        bars.append(f'<line x1="{x}" y1="{y-height/2:.1f}" x2="{x}" y2="{y+height/2:.1f}"/>')
    return f'<g class="{css_class}">'+''.join(bars)+'</g>'

def speech_timeline(level):
    """Schematic speech tracks share one clock; the system starts mid-turn."""
    specs={
        'L1': dict(onset=164, end=201, spans=[(62,148),(188,306)],
                   cue='Brief pause', cue_x=148, result='User continues',
                   description='The system gives a short backchannel during a pause. The user continues the same turn, with a brief overlap.'),
        'L2': dict(onset=187, end=265, spans=[(62,142),(278,306)],
                   cue='Hesitation', cue_x=142, result='User resumes',
                   description='The user hesitates mid-turn. The system offers a requested hint during the hesitation, and the user resumes.'),
        'L3': dict(onset=178, end=306, spans=[(62,216)],
                   cue='Still speaking', cue_x=178, result='User stops',
                   description='The system starts a warning while the user is still speaking. Their speech briefly overlaps, then the user stops.'),
    }
    spec=specs[level]
    onset=spec['onset']
    user=''.join(speech_bars(a,b,57,i+1,'user-speech') for i,(a,b) in enumerate(spec['spans']))
    system=speech_bars(onset,spec['end'],119,4,'system-speech')
    stop='<path class="stop-mark" d="M216 41v32"/>' if level=='L3' else ''
    overlap=f'<rect class="overlap-band" x="{onset}" y="37" width="{216-onset}" height="101" rx="3"/>' if level=='L3' else ''
    return f'''<svg class="speech-timeline" viewBox="0 0 320 179" role="img" aria-labelledby="timing-title-{level} timing-desc-{level}">
    <title id="timing-title-{level}">User and system speech on a shared timeline</title>
    <desc id="timing-desc-{level}">{spec['description']}</desc>
    <rect class="user-lane" x="58" y="37" width="252" height="40" rx="3"/>
    <rect class="system-lane" x="58" y="99" width="252" height="40" rx="3"/>{overlap}
    <path class="track-baseline" d="M62 57H306M62 119H306"/>
    <text class="track-label" x="0" y="62">User</text><text class="track-label system-label" x="0" y="124">System</text>
    {user}{system}{stop}
    <path class="onset-guide" d="M{onset} 28V103"/>
    <path class="onset-arrow" d="M{onset-4} 99l4 7 4-7"/>
    <rect class="onset-badge" x="{onset-53}" y="2" width="106" height="25" rx="3"/>
    <text class="onset-label" x="{onset}" y="19" text-anchor="middle">System speaks</text>
    <text class="timing-note" x="{spec['cue_x']-5}" y="91" text-anchor="end">{spec['cue']}</text>
    <text class="timing-note" x="309" y="91" text-anchor="end">{spec['result']}</text>
    <path class="time-axis" d="M62 159H307m-5-4 5 4-5 4"/>
    <text class="time-label" x="0" y="164">Time</text>
    </svg>'''
hero=''.join(f'''<a class="moment" href="#examples" data-example="{x['level']}" aria-label="Hear an example of {t[1].lower()}"><span class="moment-top">{e(x['overview']['title'])}</span><img class="story-illustration" src="{e(x['overview']['image'])}" alt="{e(x['overview']['image_alt'])}" width="640" height="360" decoding="async"><div class="user-quote">“{emphasize(x['overview']['quote'], *overview_emphasis[x['level']])}”</div>{speech_timeline(x['level'])}<div class="response-line"><span class="response-label">System</span><span>“{e(x['overview']['response'])}”</span></div><p>{e(x['overview']['summary'])}</p></a>''' for t,x in zip(tasks,cases))
cards=''.join(f'''<article class="task-card"><h3>{t[1]}</h3><p class="task-motto">{t[2]}</p><p>{emphasize(t[3], *task_emphasis[t[0]])}</p><div class="metric"><span>Primary metric</span><strong>{t[5]}</strong></div><a class="text-link" href="#examples" data-example="{t[0]}">Hear an example</a></article>''' for t in tasks)
example_panels=[]
for i,x in enumerate(cases):
    history=''
    if x['history']:
        history='<details class="history"><summary>Earlier in the conversation</summary>'+''.join(f'<p>“{e(line)}”</p>' for line in x['history'])+'</details>'
    audio_id=f"audio-{x['level']}"
    controls=''
    if x.get('window'):
        start,end=x['window']['start'],x['window']['end']
        controls=f'''<div class="bc-playback" data-player="{audio_id}" data-window-start="{start}" data-window-end="{end}"><div class="playback-heading"><span class="playback-state" aria-live="polite">User speaking</span><span>Backchannel window · {start:.2f}–{end:.2f}s</span></div><div class="playback-track" aria-hidden="true"><span class="bc-window" style="left:{start/x['duration']*100:.2f}%;width:{(end-start)/x['duration']*100:.2f}%"></span><span class="playback-progress"></span></div></div><button class="small-button" data-seek="{x.get('seek',max(0,start-4))}" data-player="{audio_id}">Play near the backchannel window</button>'''
    example_panels.append(f'''<section class="example-panel" id="panel-{x['level']}" role="tabpanel" aria-labelledby="tab-{x['level']}" {'hidden' if i else ''} tabindex="0"><div class="example-context"><p class="eyebrow">{tasks[i][1]}</p><h3>{e(x['title'])}</h3><p>{e(x['context'])}</p>{history}<dl class="cues"><dt>Semantic cues</dt><dd>{e(x['semantic'])}</dd><dt>Acoustic cues</dt><dd>{e(x['acoustic'])}</dd></dl><p class="why">{e(x['rationale'])}</p></div><div class="example-audio"><div class="audio-heading"><strong>{e(x.get("audio_label", "User recording"))}</strong><span>Mandarin</span></div><audio id="{audio_id}" controls preload="metadata" aria-label="User recording in Mandarin" src="{e(x['audio'])}"></audio>{controls}<div class="transcript"><p class="transcript-label">English translation of the user’s speech</p><p>{emphasize(x['translation'], *transcript_emphasis[x['level']])}</p><details><summary>Chinese transcript</summary><p lang="zh">{emphasize(x['text'], *chinese_emphasis[x['level']])}</p></details></div><div class="illustrative-response"><span>Example system response</span><p>“{e(x['response'])}”</p></div></div></section>''')
tabs=''.join(f'<button role="tab" id="tab-{x["level"]}" aria-controls="panel-{x["level"]}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-tab="{x["level"]}">{e(x["title"])}</button>' for i,x in enumerate(cases))
timeline=''.join(f'<li><time datetime="{x["date"]}">{e(x["label"])}</time><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>' for x in c['timeline'])
resources=''
for r in c['resources']:
    link=f'<a href="{e(r["url"])}">Open resource</a>' if r['url'] else '<span class="unreleased">To be announced</span>'
    anchor=' id="data-download"' if r["name"]=="Dataset" else ""
    if r["name"]=="Dataset":
        link=(f'<a class="small-button download-link" href="{e(r["url"])}">Download dataset</a>' if r['url'] else
              '<button class="small-button download-link" type="button" disabled>Download dataset</button><span class="unreleased">To be announced</span>')
    resources+=f'<article class="resource"{anchor}><h3>{e(r["name"])}</h3><p>{e(r["description"])}</p>{link}</article>'
def member_card(member):
    name=e(member['name'])
    initials=''.join(part[0] for part in member['name'].split())
    portrait=(f'<img class="team-portrait" src="{e(member["photo"])}" alt="Portrait of {name}" width="152" height="152" loading="lazy" decoding="async">'
              if member['photo'] else f'<div class="team-portrait team-initials" role="img" aria-label="{name}; portrait to follow">{e(initials)}</div>')
    heading=f'<a href="{e(member["profile"])}">{name}</a>' if member['profile'] else name
    role=f'<p class="team-role">{e(member["role"])}</p>' if member['role'] else ''
    affiliations=''.join(f'<span>{e(affiliation)}</span>' for affiliation in member['affiliations'])
    honors=f'<p class="team-honors">{e(member["honors"])}</p>' if member.get('honors') else ''
    research=f'<p class="team-research"><span>Research:</span> {e(member["research"])}</p>' if member.get('research') else ''
    contact=f'<a class="team-email" href="mailto:{e(member["email"])}" aria-label="Email {name}">Email</a>' if member.get('email') else ''
    return f'<li class="team-member">{portrait}<h3>{heading}</h3>{role}<p class="team-affiliations">{affiliations}</p>{honors}{research}{contact}</li>'
team=f'<section id="organising-team" class="section organising-team"><div class="container"><div class="section-heading"><p class="eyebrow">The people behind ProSI</p><h2>Organising Team</h2></div><ul class="team-grid">{"".join(member_card(member) for member in c["organising_team"])}</ul></div></section>'
committee=c['scientific_committee']
scientific_committee=f'<section id="scientific-committee" class="section scientific-committee"><div class="container"><div class="section-heading"><h2>Scientific Committee</h2><p>{e(committee["description"])}</p></div><ul class="team-grid">{"".join(member_card(member) for member in committee["members"])}</ul></div></section>'
s=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#002855"><meta name="description" content="ProSI evaluates whether, when, and how streaming interactive systems should speak up. Explore the Proactive Speech Interaction Challenge: tasks, example conversations, evaluation, and participation."><meta property="og:title" content="{e(c['title'])}"><meta property="og:description" content="{e(c['headline'])}"><meta property="og:type" content="website"><title>{e(c['title'])}</title><link rel="icon" href="assets/prosi-mark.svg" type="image/svg+xml"><link rel="stylesheet" href="styles.css"><script src="app.js" defer></script></head>
<body><a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="container masthead"><a class="brand" href="#top" aria-label="ProSI home"><img class="prosi-wordmark" src="assets/ProSI.png" alt="ProSI — The Proactive Spoken Interaction Challenge" width="2172" height="724" decoding="async"></a><a class="conference-link" href="{c['conference']['url']}" aria-label="Visit the IEEE ASLI 2027 conference"><img class="asli-mark" src="assets/asli-logo.jpg" alt="ASLI" width="72" height="72"><span class="conference-meta"><img src="assets/ieee-logo.png" alt="IEEE" width="90" height="28"><span>Conference</span></span></a></div><div class="navigation-band"><div class="container navigation-inner"><button type="button" class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu <span aria-hidden="true">☰</span></button><nav id="navigation" aria-label="Main navigation"><a href="#about">About</a><a href="#tasks">Tasks</a><a href="#examples">Examples</a><a href="#evaluation">Evaluation</a><a href="#timeline">Timeline</a><a href="#organising-team">Organising Team</a><a href="#scientific-committee">Scientific Committee</a><a href="#participate">Participate</a><a href="#data-download">Data Download</a></nav></div></div></header>
<main id="main"><section id="top" class="hero"><div class="hero-banner"><div class="container"><h1><span>ProSI</span> — Proactive Speech<br class="desktop-break"> Interaction Challenge</h1><p class="hero-question">{e(c['headline'])}</p><p class="hero-intro">{emphasize(c['intro'], 'when to keep listening', 'when to offer help', 'when to intervene')}</p><div class="hero-actions"><a href="#tasks" class="button primary">Explore the Tasks</a><a href="#timeline" class="button secondary">View Timeline</a></div></div></div><div class="container story-overview"><figure class="conversation"><figcaption><span>A response can arrive before the user finishes.</span><span class="timeline-legend"><i></i> User speech <i></i> System speech</span></figcaption><div class="moments">{hero}</div><p class="timeline-caption">Illustrated timing: user and system speech share the same clock. The system responds while the user’s turn is still in progress.</p></figure></div></section>
<section id="about" class="section about"><div class="container"><div class="section-heading"><p class="eyebrow">The research question</p><h2>Deciding when to speak</h2></div><div class="about-grid"><p class="large-copy">People pause to think, lose their train of thought or describe something that needs urgent attention. An interactive system has to judge when a response would help.</p><div><p>ProSI is a unified benchmark for <strong>whether to intervene, when to intervene, and how to respond</strong> as a spoken interaction unfolds in real time.</p></div></div><div class="evidence-row"><div><span><strong>Semantic information</strong></span><p>What the user is saying, trying to do, or struggling to express.</p></div><div><span><strong>Acoustic and prosodic cues</strong></span><p>Pauses, hesitation, timing, and the way an utterance is delivered.</p></div><div><span><strong>Dialogue history</strong></span><p>What the user has already said, including how they want the system to help.</p></div></div><aside class="conference-note"><a class="conference-logo" href="{c['conference']['url']}"><img src="assets/asli-logo.jpg" alt="IEEE ASLI 2027" loading="lazy" width="180" height="85"></a><div><h3>About IEEE ASLI 2027</h3><p>{e(c['conference']['text'])}</p><a class="text-link" href="{c['conference']['url']}">Visit IEEE ASLI 2027</a></div></aside></div></section>
<section id="tasks" class="section soft"><div class="container"><div class="section-heading"><p class="eyebrow">Challenge tasks</p><h2>Three levels of proactive interaction.</h2><p>The three tasks differ in how much the system changes the course of the conversation.</p></div><div class="task-grid">{cards}</div></div></section>
<section id="examples" class="section"><div class="container"><div class="section-heading"><p class="eyebrow">Audio examples</p><h2>Hear the cues in the conversation</h2><p>Recordings in Mandarin, with English translations.</p></div><div class="example-tabs" role="tablist" aria-label="Choose a task example">{tabs}</div>{''.join(example_panels)}</div></section>
<section id="evaluation" class="section soft"><div class="container"><div class="section-heading"><p class="eyebrow">Data and evaluation</p><h2>How systems are evaluated</h2><p>Systems receive speech as it arrives. We measure when they speak and whether their response fits the conversation.</p></div><div class="dataset-grid"><div><h3>Chinese and English</h3><p>We plan to release <strong>1,000 samples in each language</strong>. For proactive intervention, half the samples call for an immediate warning; the rest call for listening until the user finishes.</p></div><div class="table-wrap"><table class="dataset-table"><caption>Planned dataset size</caption><thead><tr><th scope="col">Task</th><th scope="col">Chinese</th><th scope="col">English</th></tr></thead><tbody><tr><th scope="row">Interaction Maintenance</th><td>300</td><td>300</td></tr><tr><th scope="row">Proactive Support</th><td>300</td><td>300</td></tr><tr><th scope="row">Proactive Intervention</th><td>400<span>200 positive / 200 negative</span></td><td>400<span>200 positive / 200 negative</span></td></tr></tbody><tfoot><tr><th scope="row">Total</th><td>1,000</td><td>1,000</td></tr></tfoot></table></div></div><div class="baseline-summary"><h3>Reference baselines</h3><p><strong>Always-silent</strong> listens without initiating. <strong>Pause-threshold</strong> responds to silence duration. <strong>Context-aware</strong> combines streaming speech recognition with a dialogue model.</p></div><div class="protocol"><h3>Hidden test set</h3><p>Final submissions will be evaluated on a <strong>hidden test set</strong> using the same streaming protocol.</p></div></div></section>
<section id="timeline" class="section"><div class="container"><div class="section-heading"><p class="eyebrow">Timeline</p><h2>Challenge schedule</h2><p>Planned dates for the data release, evaluation and paper submission.</p></div><ol class="schedule">{timeline}</ol><a class="text-link" href="{c['conference']['call_url']}">IEEE ASLI 2027 challenge information</a></div></section>
{team}
{scientific_committee}
<section id="participate" class="section participate"><div class="container"><div class="participation-heading"><div><p class="eyebrow">Participation</p><h2>Take part in ProSI</h2></div><p>We welcome research teams working on speech, dialogue and real-time interaction. The participation guide will explain how to run a baseline and submit a system.</p></div><div class="resources">{resources}</div></div></section></main>
<footer><div class="container"><a class="footer-brand" href="#top">ProSI <span>Proactive Speech Interaction Challenge</span></a><a href="{c['conference']['url']}">IEEE ASLI 2027</a><a href="#top">Back to top</a></div></footer><noscript><p class="noscript-note">JavaScript is disabled. All three examples are shown below.</p><style>.example-panel[hidden]{{display:grid}}.example-tabs,.menu-toggle{{display:none}}#navigation{{display:flex}}</style></noscript></body></html>'''
(ROOT/'dist/index.html').write_text(s)
print('Built dist/index.html')
