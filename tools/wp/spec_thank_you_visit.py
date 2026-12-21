"""Thank-you page after the visit form (EN /thank-you/visit/ · PT /pt/obrigado/visita/)."""
from engine import *
from spec_shared import *

TEMPLATE = ('thank-you-visit', 'Thank you (visit)')

main = [
    Img('image', 'Photo', 'figure.nf__arch img', alt=False),
    Eyebrow('label', 'Label', 'p.eyebrow'),
    Marked('title', 'Title', 'h1.nf__title', words='mw'),
    Text('text', 'Text', 'p.nf__text', area=True),
    Link('button', 'Button 1', '.nf__actions a.btn--primary', text='.btn__t'),
    Opt(Tpl('.nf__actions a.btn--outline', 'https://wa.me/{whatsapp}', attr='href')),
    Text('whatsapp_label', 'WhatsApp button · label', '.nf__actions a.btn--outline .btn__t'),
]

SECTIONS = [('main', 'main', main)]
