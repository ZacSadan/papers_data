"""Section-name -> IAB Content Taxonomy 3.1 Tier-1 mapping (keyword rules) and the labelling rule.

Fixed before any classifier is run. The rules look only at publisher section *names* (never at page text
or classifier output). A name maps to a category only if it matches exactly one category's rules; generic
names (news, world, opinion, ...), place names, and names matching several categories stay unmapped.

Labelling rule (signal families are the publisher's own metadata):
  D = declared section (JSON-LD/microdata articleSection and OpenGraph article:section, one family:
      they agree on 94% of pages that carry both and usually come from the same CMS field)
  U = URL path section (first meaningful path segment)
  B = breadcrumb trail (any crumb except a leading Home)
  gold   : >= 2 families map to the same category and no family maps to a different one  -> test/validation/train
  silver : exactly 1 family maps and no other family maps to a different category       -> train only
  conflict: families map to different categories -> dropped (counted for the label-noise estimate)
"""
import re

RULES = {
    'Attractions': r'attractions?|things to do|theme parks?|amusement parks?|zoos?|aquariums?',
    'Automotive': r'auto|autos|automotive|cars?|motoring|vehicles?|electric vehicles?|trucks?|motorcycles?|wheels|car reviews?',
    'Books and Literature': r'books?|literature|poetry|fiction|novels?|book reviews?|authors? interviews?',
    'Business and Finance': r'business|economy|economics|markets?|banking|banks|companies|corporate|industry|industries|startups?|stocks?|commerce|trade|retail industry|energy business|finance|financial',
    'Careers': r'careers?|jobs?|employment|workplace|hiring|recruitment|work life',
    'Crime': r'crime|crimes|police|prisons?|courts? and crime|true crime|murders?',
    'Disasters': r'disasters?|earthquakes?|hurricanes?|wildfires?|floods?',
    'Education': r'education|schools?|colleges?|universit(y|ies)|students?|higher ed(ucation)?|k ?12|campus|learning',
    'Entertainment': r'entertainment|movies?|films?|cinema|tv|television|music|concerts?|streaming|hollywood|bollywood|tv shows?|albums?',
    'Events': r'events?|festivals?|conferences?',
    'Family and Relationships': r'family|families|parenting|parents|relationships?|marriage|dating|kids|babies|moms?',
    'Fine Art': r'arts?|fine arts?|art (and|&) design|theat(er|re)|opera|dance|architecture|museums?|galler(y|ies)|photography|visual arts?|design',
    'Food & Drink': r'food|foods|drinks?|recipes?|cooking|dining|restaurants?|wine|beer|cocktails?|coffee|baking|food (and|&) drink',
    'Healthy Living': r'fitness|wellness|well being|wellbeing|nutrition|diet|exercise|healthy living|weight loss|yoga',
    'Hobbies & Interests': r'hobbies|crafts?|outdoors?|fishing|hunting|boats?|boating|sailing|guitars?|guitarists?|collecting|birding|camping|hiking|gardening hobby',
    'Holidays': r'holidays?|christmas|halloween|thanksgiving',
    'Home & Garden': r'home (and|&) garden|gardens?|gardening|decorating|decor|interior design|interiors|home improvement|remodel(ing)?|diy home|homes (and|&) gardens',
    'Law': r'law|legal|courts?|supreme court|justice system',
    'Medical Health': r'health|medical|medicine|diseases?|coronavirus|covid( 19)?|cancer|mental health|healthcare|health care|pharma',
    'Personal Celebrations & Life Events': r'weddings?|birthdays?|anniversar(y|ies)',
    'Personal Finance': r'personal finance|money|mortgages?|retirement|taxes|credit cards?|savings|insurance|personal investing|your money',
    'Pets': r'pets?|dogs?|cats?|pet care',
    'Politics': r'politics|political|elections?|government|congress|white house|parliament|westminster|campaign \d{4}|us politics|uk politics',
    'Pop Culture': r'celebrit(y|ies)|pop culture|gossip|royals?|royal family|celebrity news',
    'Real Estate': r'real estate|property|properties|housing|realty|homes for sale',
    'Religion & Spirituality': r'religion|faith|spirituality|church|christianity|islam|judaism|beliefs?|religion (and|&) beliefs?',
    'Science': r'science|sciences|space|astronomy|environment|climate|climate change|research|physics|biology|chemistry|the sciences|nature',
    'Shopping': r'shopping|deals?|gift guides?|buying guides?|best products|coupons?',
    'Sports': r'sports?|football|soccer|basketball|baseball|nba|nfl|mlb|nhl|hockey|cricket|tennis|golf|rugby|f1|formula (1|one)|motorsports?|boxing|mma|ufc|olympics|college sports|athletics|wrestling|nascar|premier league',
    'Style & Fashion': r'fashion|style|beauty|clothing|jewelry|jewellery|grooming|skincare|fashion (and|&) beauty|style (and|&) beauty',
    'Technology & Computing': r'tech|technology|gadgets?|computing|computers?|software|ai|artificial intelligence|internet|apps?|cybersecurity|smartphones?|mobile tech|science (and|&) tech(nology)?',
    'Travel': r'travel|destinations?|tourism|hotels?|cruises?|airlines?|trips?|travel news',
    'Video Gaming': r'gaming|video ?games?|esports|playstation|xbox|nintendo|pc gaming',
    'War and Conflicts': r'war|wars|military|defen[cs]e|armed conflicts?|ukraine war|israel hamas war',
}
COMPILED = {c: re.compile(r'(?<![a-z])(' + p + r')(?![a-z])') for c, p in RULES.items()}

# explicitly generic names: never mapped even if a rule would match a word inside them
GENERIC = re.compile(r'^(news|latest|latest news|top stories|world|world news|international|local|local news|national|nation|us|uk|'
                     r'opinion|opinions|editorial|editorials|features?|featured|trending|uncategori[sz]ed|all|front page|home|homepage|'
                     r'blog|blogs|archive|archives|view|p|a|content|articles?|stories|posts?|press releases?|lifestyle|life|culture|'
                     r'living|magazine|analysis|commentary|columns?|columnists?|letters|voices|ideas|explainers?|video|videos|'
                     r'photos?|gallery|podcasts?|live|breaking|breaking news|reviews?|in depth|special reports?|investigations?)$')


def normalize(s):
    if not isinstance(s, str) or not s:
        return ''
    s = s.replace('&amp;', '&').lower()
    s = re.sub(r'[_\-/|>:]+', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def map_name(name):
    """Return the single IAB Tier-1 category for a section name, or None (unmapped / generic / ambiguous)."""
    n = normalize(name)
    if not n or GENERIC.match(n) or len(n) > 60:
        return None
    hits = {c for c, rx in COMPILED.items() if rx.search(n)}
    # 'science & technology' style names list two topics: ambiguous by design
    return hits.pop() if len(hits) == 1 else None


def family_label(names):
    """Map a list of names from one family; the family label is defined only if all mapped names agree."""
    cats = {c for c in (map_name(x) for x in names) if c}
    return cats.pop() if len(cats) == 1 else (None if not cats else 'CONFLICT')


def label_page(p):
    """p: a page record from pages_*.jsonl. Returns (label, tier, family_labels)."""
    decl = [x for x in list(p.get('article_section') or []) + list(p.get('og_section') or []) if isinstance(x, str)]
    crumbs = []
    title = normalize(p.get('title') or '')
    for trail in p.get('breadcrumbs') or []:
        # drop Home, and any crumb that is really the article title (long, or contained in the <title>)
        crumbs += [c for c in trail if normalize(c) not in ('home', 'homepage', '')
                   and len(normalize(c).split()) <= 6 and not (len(normalize(c)) > 25 and normalize(c) in title)]
    fam = {'D': family_label(decl), 'U': family_label([p['url_section']] if isinstance(p.get('url_section'), str) else []),
           'B': family_label(crumbs)}
    mapped = {k: v for k, v in fam.items() if v and v != 'CONFLICT'}
    if any(v == 'CONFLICT' for v in fam.values()) or len(set(mapped.values())) > 1:
        return None, 'conflict', fam
    if len(mapped) >= 2:
        return next(iter(mapped.values())), 'gold', fam
    if len(mapped) == 1:
        return next(iter(mapped.values())), 'silver', fam
    return None, 'none', fam


def url_categories(url_path):
    """Categories named by any URL path segment (used only to PRIORITISE which URLs to fetch; the label itself
    still comes from label_page on the fetched page)."""
    segs = [x for x in (url_path or '').lower().split('/') if x][:-1]  # exclude the article slug
    cats = {c for c in (map_name(x) for x in segs) if c}
    return cats.pop() if len(cats) == 1 else None
