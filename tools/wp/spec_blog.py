"""Blog index header (the posts page, home.php). The story cards come from the posts (inc/blog.php)."""
from engine import *
from spec_shared import *

TEMPLATE = ('blog', 'Blog')

hero = [
    Eyebrow('label', 'Label', 'p.eyebrow'),
    Marked('title', 'Title', 'h1.bl__h1', words='mw'),
    Text('lead', 'Intro', 'p.bl__lead', area=True),
]

SECTIONS = [('hero', 'header.bl__hero', hero)]
