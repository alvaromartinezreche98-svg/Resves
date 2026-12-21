<?php
/**
 * 404 (WordPress template), from the static 404 page. One copy per language.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

status_header( 404 );
nocache_headers();
$resves_page = array(
	'page' => '404',
	'body' => 'class="lp nf nf--404"',
	'html_class' => 'r',
	'head_js' => array(),
	'tail_js' => array( 'inline-40566fd2.js', 'inline-41e909da.js' ),
	'scripts' => array(),
	'preload' => array(),
	'preloader' => false,
	'parts' => array( 'header' ),
	'header_class' => 'lp-header is-stuck is-veiled lp-header--static',
);

get_header( null, $resves_page );
?>
<main class="nf__main" id="main">
<div class="nf__scene" aria-hidden="true"><svg class="fh__scene fh__scene--room lost lost--l" viewBox="-92 40 1060 300" aria-hidden="true" focusable="false"><g><line class="sc-ink" x1="-82" y1="312" x2="955" y2="312"/><text class="lost-4" x="185" y="300" text-anchor="middle">4</text><g transform="translate(450 310) scale(1.55)"><g class="lost-win"><path class="sc-fill-sky sc-ink" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z"/><g class="fz-sun"><circle class="sc-fill-sun sc-ink sc-thin" cx="20" cy="-118" r="17"/></g><path class="sc-ink sc-thin" fill="none" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z M0 -168 V-24 M-56 -100 H56"/><rect class="sc-fill-pine sc-ink" x="-72" y="-26" width="144" height="12" rx="3"/><g class="fz-sway"><path class="sc-fill-leaf sc-ink sc-thin" d="M-34 -56 C-50 -72 -46 -86 -36 -92 C-34 -78 -30 -66 -34 -56 Z"/><path class="sc-fill-sage sc-ink sc-thin" d="M-30 -56 C-14 -70 -12 -84 -20 -92 C-26 -78 -30 -66 -30 -56 Z"/><path class="sc-fill-leaf sc-ink sc-thin" d="M-38 -48 C-56 -44 -62 -30 -60 -18 C-50 -26 -42 -36 -38 -48 Z"/></g><path class="sc-fill-clay sc-ink" d="M-46 -26 h28 l-3 -26 h-22 Z"/><path class="sc-fill-paper sc-ink" d="M22 -26 h30 v-18 a6 6 0 0 0 -6 -6 h-18 a6 6 0 0 0 -6 6 Z"/><path class="sc-ink sc-thin" fill="none" d="M52 -42 a7 7 0 0 1 0 12"/><line class="sc-ink" x1="-78" y1="0" x2="78" y2="0"/></g></g><text class="lost-4" x="715" y="300" text-anchor="middle">4</text><g transform="translate(888 312)"><ellipse class="fz-pinshadow sc-shadow" cx="0" cy="2" rx="13" ry="4"/><g class="fz-pin"><path class="sc-fill-clay sc-ink" d="M0 -4 C-18 -30 -26 -44 -26 -60 a26 26 0 0 1 52 0 C26 -44 18 -30 0 -4 Z"/><circle class="sc-fill-paper sc-ink sc-thin" cx="0" cy="-60" r="9"/></g><g class="fz-bubble"><path class="sc-fill-paper sc-ink sc-thin" d="M14 -128 h34 a8 8 0 0 1 8 8 v18 a8 8 0 0 1 -8 8 h-20 l-8 8 v-8 h-6 a8 8 0 0 1 -8 -8 v-18 a8 8 0 0 1 8 -8 Z"/><text class="lost-q" x="31" y="-104" text-anchor="middle">?</text></g></g><g transform="translate(2 312)"><g class="lost-sign"><line class="sc-ink" x1="0" y1="0" x2="0" y2="-150" stroke-width="4"/><g class="lost-board lost-board--a"><path class="sc-fill-clay sc-ink" d="M-2 -146 h-62 l-14 14 l14 14 h62 Z"/><text class="lost-q lost-q--w" x="-36" y="-125" text-anchor="middle">?</text></g><g class="lost-board lost-board--b"><path class="sc-fill-sage sc-ink" d="M2 -110 h44 l14 14 l-14 14 h-44 Z"/><text class="lost-q lost-q--ink" x="26" y="-89" text-anchor="middle">?</text></g><path class="sc-fill-pine sc-ink sc-thin" d="M-14 0 h28 l-4 -8 h-20 Z"/></g></g></g></svg><svg class="fh__scene fh__scene--room lost lost--s" viewBox="80 50 860 290" aria-hidden="true" focusable="false"><g><line class="sc-ink" x1="88" y1="312" x2="930" y2="312"/><text class="lost-4" x="185" y="300" text-anchor="middle">4</text><g transform="translate(450 310) scale(1.55)"><g class="lost-win"><path class="sc-fill-sky sc-ink" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z"/><g class="fz-sun"><circle class="sc-fill-sun sc-ink sc-thin" cx="20" cy="-118" r="17"/></g><path class="sc-ink sc-thin" fill="none" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z M0 -168 V-24 M-56 -100 H56"/><rect class="sc-fill-pine sc-ink" x="-72" y="-26" width="144" height="12" rx="3"/><g class="fz-sway"><path class="sc-fill-leaf sc-ink sc-thin" d="M-34 -56 C-50 -72 -46 -86 -36 -92 C-34 -78 -30 -66 -34 -56 Z"/><path class="sc-fill-sage sc-ink sc-thin" d="M-30 -56 C-14 -70 -12 -84 -20 -92 C-26 -78 -30 -66 -30 -56 Z"/><path class="sc-fill-leaf sc-ink sc-thin" d="M-38 -48 C-56 -44 -62 -30 -60 -18 C-50 -26 -42 -36 -38 -48 Z"/></g><path class="sc-fill-clay sc-ink" d="M-46 -26 h28 l-3 -26 h-22 Z"/><path class="sc-fill-paper sc-ink" d="M22 -26 h30 v-18 a6 6 0 0 0 -6 -6 h-18 a6 6 0 0 0 -6 6 Z"/><path class="sc-ink sc-thin" fill="none" d="M52 -42 a7 7 0 0 1 0 12"/><line class="sc-ink" x1="-78" y1="0" x2="78" y2="0"/></g></g><text class="lost-4" x="715" y="300" text-anchor="middle">4</text><g transform="translate(870 312)"><ellipse class="fz-pinshadow sc-shadow" cx="0" cy="2" rx="13" ry="4"/><g class="fz-pin"><path class="sc-fill-clay sc-ink" d="M0 -4 C-18 -30 -26 -44 -26 -60 a26 26 0 0 1 52 0 C26 -44 18 -30 0 -4 Z"/><circle class="sc-fill-paper sc-ink sc-thin" cx="0" cy="-60" r="9"/></g><g class="fz-bubble"><path class="sc-fill-paper sc-ink sc-thin" d="M14 -128 h34 a8 8 0 0 1 8 8 v18 a8 8 0 0 1 -8 8 h-20 l-8 8 v-8 h-6 a8 8 0 0 1 -8 -8 v-18 a8 8 0 0 1 8 -8 Z"/><text class="lost-q" x="31" y="-104" text-anchor="middle">?</text></g></g></g></svg></div>
<?php if ( 'en' === resves_lang() ) : ?>
<div class="nf__copy" lang="en" data-nf="en">
    <p class="label nf__code eyebrow" data-hr="0"><span class="eyebrow__title">Error 404</span></p>
    <h1 class="nf__title" data-m-words data-hr="1"><span class="mw"><span class="mw__i" style="--wd:0ms">This</span></span> <span class="mw"><span class="mw__i" style="--wd:58ms">page</span></span> <small class="heading-aside"><span class="mw"><span class="mw__i" style="--wd:102ms">has</span></span></small> <span class="tw-hl"><span class="mw mw--acc"><span class="mw__i" style="--wd:143ms">moved</span></span></span> <span class="nf__l2"><small class="heading-aside"><span class="mw"><span class="mw__i" style="--wd:181ms">or</span></span> <span class="mw"><span class="mw__i" style="--wd:217ms">no</span></span> <span class="mw"><span class="mw__i" style="--wd:252ms">longer</span></span></small> <span class="mw"><span class="mw__i" style="--wd:286ms">exists.</span></span></span></h1>
    <p class="nf__text" data-hr="2">The link may be old or mistyped. Let's get you back on track.</p>
    <ul data-m="text" data-m-k="3" class="nf__links" aria-label="Quick links">
      <li><a href="<?php echo esc_url( resves_url( 'home', 'en' ) ); ?>">Home</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'private-offices', 'en' ) ); ?>">Private offices</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'membership', 'en' ) ); ?>">Memberships</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'contact', 'en' ) ); ?>">Contact</a></li>
    </ul>
    <div data-m="text" data-m-k="4" class="nf__actions">
      <a class="btn btn--primary nf__home" href="<?php echo esc_url( resves_url( 'home', 'en' ) ); ?>"><span class="btn__t">Back to home</span><svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <a class="btn btn--outline" href="https://wa.me/<?php echo esc_attr( resves_opt( 'whatsapp' ) ); ?>" rel="noopener"><span class="btn__t">Ask on WhatsApp</span><svg class="btn__icon" aria-hidden="true"><use href="#i-wa"/></svg></a>
    </div>
  </div>
<?php else : ?>
<div class="nf__copy" lang="pt-PT" data-nf="pt">
    <p data-m="label" data-m-k="0" class="label nf__code eyebrow"><span class="eyebrow__title">Erro 404</span></p>
    <h1 data-m="heading" data-m-k="1" class="nf__title" data-m-words><span class="mw"><span class="mw__i" style="--wd:0ms">Esta</span></span> <span class="mw"><span class="mw__i" style="--wd:58ms">página</span></span> <small class="heading-aside"><span class="mw"><span class="mw__i" style="--wd:102ms">mudou</span></span></small> <span class="tw-hl"><span class="mw mw--acc"><span class="mw__i" style="--wd:143ms">de</span></span> <span class="mw mw--acc"><span class="mw__i" style="--wd:181ms">lugar</span></span></span> <span class="nf__l2"><small class="heading-aside"><span class="mw"><span class="mw__i" style="--wd:217ms">ou</span></span> <span class="mw"><span class="mw__i" style="--wd:252ms">já</span></span> <span class="mw"><span class="mw__i" style="--wd:286ms">não</span></span></small> <span class="mw"><span class="mw__i" style="--wd:319ms">existe.</span></span></span></h1>
    <p data-m="text" data-m-k="2" class="nf__text">O link pode estar desatualizado ou ter um erro. Vamos voltar ao caminho certo.</p>
    <ul data-m="text" data-m-k="3" class="nf__links" aria-label="Atalhos">
      <li><a href="<?php echo esc_url( resves_url( 'home', 'pt' ) ); ?>">Início</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'private-offices', 'pt' ) ); ?>">Escritórios privados</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'membership', 'pt' ) ); ?>">Planos</a></li>
      <li><a href="<?php echo esc_url( resves_url( 'contact', 'pt' ) ); ?>">Contacto</a></li>
    </ul>
    <div data-m="text" data-m-k="4" class="nf__actions">
      <a class="btn btn--primary nf__home" href="<?php echo esc_url( resves_url( 'home', 'pt' ) ); ?>"><span class="btn__t">Voltar ao início</span><svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg></a>
      <a class="btn btn--outline" href="https://wa.me/<?php echo esc_attr( resves_opt( 'whatsapp' ) ); ?>" rel="noopener"><span class="btn__t">Fale connosco no WhatsApp</span><svg class="btn__icon" aria-hidden="true"><use href="#i-wa"/></svg></a>
    </div>
  </div>
<?php endif; ?>
</main>
<?php
get_footer( null, $resves_page );
