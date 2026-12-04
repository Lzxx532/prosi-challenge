"""Check release assets, navigation, example conversations, and required content."""
import json, re, wave
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DIST=ROOT/'dist'
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[];self.links=[];self.assets=[];self.audio=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a':self.links.append(a.get('href',''))
        if tag in ('script','audio','img'):self.assets.append(a.get('src',''))
        if tag=='audio':self.audio.append(a)
        if tag=='link' and a.get('rel') in ('stylesheet','icon'):self.assets.append(a['href'])
    def handle_data(self,data):self.text.append(data)
p=Page();text=(DIST/'index.html').read_text();p.feed(text)
assert len(p.ids)==len(set(p.ids)), 'Duplicate element IDs'
for link in p.links:
    assert link, 'Empty link'
    if link.startswith('#'):assert link[1:] in p.ids, f'Missing anchor {link}'
    elif not link.startswith(('https://','mailto:')):assert (DIST/link).exists(),link
for asset in p.assets:assert asset and (DIST/asset).is_file(), f'Missing asset {asset}'
for asset in re.findall(r'url\([\'"]?([^\)\'\"]+)',(DIST/'styles.css').read_text()):
    assert (DIST/asset).is_file(),asset
assert len(p.audio)==3
assert all('autoplay' not in a for a in p.audio)
assert not re.search(r'\bL[123]\b', ' '.join(p.text)), 'Use task names and story titles on the page'
team=json.loads((ROOT/'content.json').read_text())['organising_team']
assert len(team)==10 and 'organising-team' in p.ids
team_section=text.split('<section id="organising-team"',1)[1].split('</section>',1)[0]
assert team_section.count('class="team-member"')==len(team)
for member in team:
    assert member['name'] in team_section
    assert f'mailto:{member["email"]}' in team_section
    assert all(affiliation in team_section for affiliation in member['affiliations'])
    if member['photo']:
        assert (DIST/member['photo']).is_file()
assert 'Zhenyu Liu' not in team_section and 'Zexian Liu' not in team_section
assert team_section.count('Advisor · Professor')==3
assert [team_section.index(member['name']) for member in team]==sorted(team_section.index(member['name']) for member in team)
committee=json.loads((ROOT/'content.json').read_text())['scientific_committee']
assert 'scientific-committee' in p.ids and '#scientific-committee' in p.links
assert len(committee['members'])==10
section=text.split('<section id="scientific-committee"',1)[1].split('</section>',1)[0]
assert text.index('id="organising-team"')<text.index('id="scientific-committee"')<text.index('id="participate"')
assert section.count('class="team-member"')==len(committee['members'])
assert section.count('class="team-portrait"')==len(committee['members'])
assert committee['description'] in section
positions=[]
for member in committee['members']:
    positions.append(section.index(member['name']))
    assert member['role'] in section
    assert all(affiliation in section for affiliation in member['affiliations'])
    assert (DIST/member['photo']).is_file()
    assert f'src="{member["photo"]}"' in section
assert positions==sorted(positions), 'Scientific committee order differs from the supplied list'
assert 'Proposed research challenge' not in text
assert '/home/' not in text and '/home/' not in (DIST/'examples.json').read_text()
for name in ['Required Backchannel Accuracy','Proactive Support Overall Accuracy','Intervention F1','Always-silent','Pause-threshold','Context-aware','To be announced']:
    assert name in text,name
cases=json.loads((DIST/'examples.json').read_text())
assert [x['level'] for x in cases]==['L1','L2','L3']
for x in cases:
    assert x['title'] in text and x['semantic'] in text and x['acoustic'] in text
    assert text.index(x['overview']['title'])<text.index('id="tasks"')
    with wave.open(str(DIST/x['audio'])) as w:
        duration=w.getnframes()/w.getframerate()
        assert w.getnchannels()==1 and w.getframerate()==24000
    assert abs(duration-x['duration'])<.01
    if x['window']:
        assert 0<=x['window']['start']<x['window']['end']<duration
        assert x['seek']<x['window']['start']
assert 'bc-demo.wav' not in text
print(f'PASS: links, assets, task metrics, recordings, backchannel window, {len(team)} organising team members and {len(committee["members"])} scientific committee members.')
