"""Portuguese pages, whole site: the informal "tu" (user + client, 2026-12-17).

The client wants the PT site to keep the live site's approachable, natural tone and address the visitor as "tu",
in natural European Portuguese (not literal translations). The offices landing already speaks "tu" (copy_v3.py and
the generator dicts); the other pages were written formal (2026-12-01). This late build step rewrites every formal
string on the PT pages in one place: page copy, forms and their errors, dialogs, buttons, meta descriptions, JSON-LD
and the privacy policy. Phrases are replaced whole (longest first), never single words, so third-person uses of
"seu / sua" ("os escritórios privados têm a sua própria página", "falarem por si") stay as they are.
Run by tools/stage.py on every pt/ page after the other steps.
"""
import re

# formal → tu, whole phrases (order does not matter: applied longest first)
PHRASES = {
    # actions / buttons
    'Marque uma visita': 'Marca uma visita',
    'marque uma visita': 'marca uma visita',
    'Peça uma proposta': 'Pede uma proposta',
    'Visite-nos': 'Visita-nos',
    'Contacte-nos': 'Contacta-nos',
    'Fale connosco no WhatsApp': 'Fala connosco no WhatsApp',
    'Envie-nos uma mensagem': 'Envia-nos uma mensagem',
    'Venha conhecer o espaço': 'Vem conhecer o espaço',
    'Reserve aqui': 'Reserva aqui',
    'Passe por cá': 'Passa por cá',
    'Passe o rato ou toque': 'Passa o rato ou toca',
    'Toque num local para ver o percurso.': 'Toca num local para ver o percurso.',
    'Ainda não sabe? Veja os': 'Ainda não sabes? Vê os',
    # forms, errors, thank-you lines
    'Indique o seu nome.': 'Indica o teu nome.',
    'Indique um email para lhe respondermos.': 'Indica um email para te respondermos.',
    'Indique o número de pessoas da sua equipa.': 'Indica o número de pessoas da tua equipa.',
    'Quantas pessoas fazem parte da sua equipa?': 'Quantas pessoas fazem parte da tua equipa?',
    'Que espaço lhe interessa?': 'Que espaço te interessa?',
    'Escolha uma data': 'Escolhe uma data',
    'Escolha uma opção': 'Escolhe uma opção',
    'Escolha um espaço.': 'Escolhe um espaço.',
    'Escolha um dia e diga-nos o que procura.': 'Escolhe um dia e diz-nos o que procuras.',
    'Escolha um dia.': 'Escolhe um dia.',
    'Escolha manhã ou tarde.': 'Escolhe manhã ou tarde.',
    '>Escolha<': '>Escolhe<',
    '>o seu<': '>o teu<',
    'data-hm>Escolha <': 'data-hm>Escolhe <',            # "Escolha o seu plano", "Escolha um dia" titles
    'data-hr="1">Escolha <': 'data-hr="1">Escolhe <',
    'Conte-nos um pouco mais sobre o que procura': 'Conta-nos um pouco mais sobre o que procuras',
    'tudo o que for importante para si': 'tudo o que for importante para ti',
    'Aceite para poder enviar.': 'Aceita para poderes enviar.',
    'Aceite para enviar.': 'Aceita para enviar.',
    'Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.':
        'Vamos entrar em contacto contigo para te apresentar as melhores opções disponíveis e uma proposta à medida das tuas necessidades.',
    'Confirmamos a sua visita por email.': 'Confirmamos a tua visita por email.',
    'Vamos confirmar a sua visita por email.': 'Vamos confirmar a tua visita por email.',
    'Mostramos-lhe o espaço.': 'Mostramos-te o espaço.',
    'mostramos-lhe o espaço': 'mostramos-te o espaço',
    # page copy
    'Escolha a membership que mais lhe convém. Procura outra coisa? Fale connosco.':
        'Escolhe a membership que mais te convém. Procuras outra coisa? Fala connosco.',
    'Escolha um plano que se adeque a si e, se não encontrar o que procura, fale connosco.':
        'Escolhe um plano à tua medida e, se não encontrares o que procuras, fala connosco.',
    'Veja como se comparam os planos e escolha o que se adequa à sua forma de trabalhar.':
        'Vê como se comparam os planos e escolhe o que se adequa à tua forma de trabalhar.',
    'O hot desk mensal (205€) dá-lhe': 'O hot desk mensal (205€) dá-te',
    'A secretária dedicada é só sua,': 'A secretária dedicada é só tua,',
    'secretária só sua': 'secretária só tua',
    '>Só sua<': '>Só tua<',
    '<span class="tw-hl">precisa.</span>': '<span class="tw-hl">precisas.</span>',   # home: "Tudo o que precisas."
    'Quando gostaria de iniciar a utilização do escritório?': 'Quando gostarias de começar a usar o escritório?',
    'O que procura?': 'O que procuras?',
    'id="ft-title">O seu <': 'id="ft-title">O teu <',      # footer: "O teu próximo capítulo"
    'uma morada para a sua empresa': 'uma morada para a tua empresa',
    'Traga o seu monitor ou alugue um connosco.': 'Traz o teu monitor ou aluga um connosco.',
    'Traga o seu monitor ou alugue um.': 'Traz o teu monitor ou aluga um.',
    'Traga ou alugue um monitor.': 'Traz ou aluga um monitor.',
    'Trabalhe de forma independente, mas não sozinho.': 'Trabalha de forma independente, mas não sozinho.',
    'Registe a sua empresa na nossa morada e receba o seu correio e encomendas.':
        'Regista a tua empresa na nossa morada e recebe o teu correio e encomendas.',
    'Organize o seu workshop ou evento no Resvés:': 'Organiza o teu workshop ou evento no Resvés:',
    'Soluções para o seu negócio': 'Soluções para o teu negócio',
    'Guarde as suas coisas em segurança.': 'Guarda as tuas coisas em segurança.',
    'Imprima e digitalize quando precisar.': 'Imprime e digitaliza quando precisares.',
    'Pergunte-nos o que está previsto este mês.': 'Pergunta-nos o que está previsto este mês.',
    'Receba a sua correspondência aqui.': 'Recebe a tua correspondência aqui.',
    'Ainda sem plano? Use a nossa morada, reserve a sala de reuniões ou organize um workshop.':
        'Ainda sem plano? Usa a nossa morada, reserva a sala de reuniões ou organiza um workshop.',
    'Alugue uma secretária individual ou várias para a sua empresa.': 'Aluga uma secretária individual ou várias para a tua empresa.',
    'Se estes também são os seus valores, será muito bem-vindo!': 'Se estes também são os teus valores, vais ser muito bem-vindo!',
    'Conheça a comunidade, leia o que dizem os membros e marque uma visita.':
        'Conhece a comunidade, lê o que dizem os membros e marca uma visita.',
    'Ligue, envie um email ou fale connosco no WhatsApp.': 'Liga, envia um email ou fala connosco no WhatsApp.',
    # privacy policy
    'a sua privacidade é uma das nossas principais prioridades': 'a tua privacidade é uma das nossas principais prioridades',
    'protegemos as suas informações quando visita o nosso site ou utiliza os nossos serviços':
        'protegemos as tuas informações quando visitas o nosso site ou utilizas os nossos serviços',
    'protege as suas informações quando visita o site ou utiliza os nossos serviços':
        'protege as tuas informações quando visitas o site ou utilizas os nossos serviços',
    'O seu nome': 'O teu nome',
    'O seu endereço IP': 'O teu endereço IP',
    'melhorar a sua experiência no nosso site': 'melhorar a tua experiência no nosso site',
    'Pode gerir as suas preferências de cookies': 'Podes gerir as tuas preferências de cookies',
    'Como Utilizamos as Suas Informações': 'Como Utilizamos as Tuas Informações',   # headings + table of contents
    'Partilha das Suas Informações': 'Partilha das Tuas Informações',
    'Os Seus Direitos': 'Os Teus Direitos',
    'Utilizamos as suas informações para:': 'Utilizamos as tuas informações para:',
    'Responder às suas perguntas': 'Responder às tuas perguntas',
    'Respeitamos a sua privacidade e não vendemos, trocamos ou partilhamos as suas informações pessoais':
        'Respeitamos a tua privacidade e não vendemos, trocamos nem partilhamos as tuas informações pessoais',
    'Podemos divulgar as suas informações': 'Podemos divulgar as tuas informações',
    'proteger as suas informações contra acesso': 'proteger as tuas informações contra acesso',
    'Tem os seguintes direitos em relação aos seus dados pessoais:': 'Tens os seguintes direitos em relação aos teus dados pessoais:',
    'Solicitar uma cópia dos seus dados.': 'Pedir uma cópia dos teus dados.',
    'Solicitar a eliminação das suas informações pessoais': 'Pedir a eliminação das tuas informações pessoais',
    'Se tiver alguma dúvida sobre esta Política de Privacidade ou sobre como tratamos os seus dados, entre em contacto connosco:':
        'Se tiveres alguma dúvida sobre esta Política de Privacidade ou sobre como tratamos os teus dados, entra em contacto connosco:',
}
_ORDER = sorted(PHRASES, key=len, reverse=True)

# headings split word by word (span.mw__i): "Passe por cá", "Escolha o seu plano"
_SPLIT = [
    (re.compile(r'(>)Passe(</span></span>\s*<span class="mw"><span class="mw__i"[^>]*>por<)'), r'\1Passa\2'),
    (re.compile(r'(>que</span></span> <span class="mw"><span class="mw__i"[^>]*>)precisa,'), r'\1precisas,'),   # The Space: "Tudo o que precisas, em dois pisos"
    (re.compile(r'(>o</span></span></small> <span class="tw-hl"><span class="mw mw--acc"><span class="mw__i"[^>]*>)seu(<)'), r'\1teu\2'),   # "para o teu crescimento"
    (re.compile(r'(>A</span></span> <span class="mw"><span class="mw__i"[^>]*>)sua(</span></span> <span class="mw"><span class="mw__i"[^>]*>própria<)'), r'\1tua\2'),   # blog: "A tua própria secretária"
]

# a scan after the build: any of these left on a PT page is reported (formal address still present)
FORMAL = re.compile(r'\b(Marque|Peça|Contacte|Indique|Aceite|Escolha|Fale connosco|Venha|Traga|Alugue|Receba|Guarde|Imprima|Pergunte|Registe|Organize|Conheça|Visite|consigo|lhe\b|-lhe\b|o seu |a sua |os seus |as suas |dos seus |das suas |às suas |aos seus )')


def apply(html, dest):
    if not dest.startswith('pt/'):
        return html
    for k in _ORDER:
        if k in html:
            html = html.replace(k, PHRASES[k])
    for rx, rep in _SPLIT:
        html = rx.sub(rep, html)
    return html
