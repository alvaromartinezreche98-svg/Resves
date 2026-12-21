<?php
/**
 * Blog: story cards, topic chips, dates and reading time, headings that rise word by word.
 * Posts use the normal editor; ACF adds “Sample post” and the cover alt text (acf-json/group_resves_post.json).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

const RESVES_ICON_CAL = '<svg class="bl__mi" viewBox="0 0 48 48" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="10" width="34" height="31" rx="5"/><path d="M7 19h34M16 6v8M32 6v8"/><path d="M15 27h4M22 27h4M15 33h4"/></g></svg>';
const RESVES_ICON_CLOCK = '<svg class="bl__mi" viewBox="0 0 48 48" aria-hidden="true"><use href="#bi-clock"/></svg>';
const RESVES_ICON_ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>';

/** “December 2026” / “Dezembro de 2026”. */
function resves_post_month( $post = null ) {
	$t = get_post_time( 'U', false, $post );
	return 'en' === resves_lang() ? date_i18n( 'F Y', $t ) : resves_ucfirst( date_i18n( 'F \d\e Y', $t ) );
}

function resves_ucfirst( $s ) {
	return mb_strtoupper( mb_substr( $s, 0, 1 ) ) . mb_substr( $s, 1 );
}

/** “3 min read” (200 words a minute, at least 1). */
function resves_read_time( $post = null ) {
	$words = str_word_count( wp_strip_all_tags( (string) get_post_field( 'post_content', $post ) ) );
	return sprintf( resves_t( '%d min read' ), max( 1, (int) ceil( $words / 200 ) ) );
}

/** The post's topic (first category): array( name, slug ). */
function resves_post_topic( $post = null ) {
	$c = get_the_category( $post ? $post->ID : 0 );
	return $c ? array( $c[0]->name, $c[0]->slug ) : array( '', 'all' );
}

function resves_post_is_sample( $post = null ) {
	return function_exists( 'get_field' ) && get_field( 'sample', $post ? $post->ID : 0 );
}

/**
 * One story card. $big: the first card of the list (wide, loads at once).
 * Markup = the static build's blog cards (pages/blog.html).
 */
function resves_blog_card( $post, $i, $big = false ) {
	list( $topic, $slug ) = resves_post_topic( $post );
	$img  = get_post_thumbnail_id( $post );
	$attr = array(
		'sizes'    => $big ? '(min-width: 900px) 50vw, 100vw' : '(min-width: 900px) 33vw, 100vw',
		'alt'      => '',
		'decoding' => 'async',
	);
	if ( ! $big ) {
		$attr['loading'] = 'lazy';
	} else {
		$attr['loading'] = false;
	}
	$title = get_the_title( $post );
	?>
	<article class="bl__card<?php echo $big ? ' bl__card--big' : ''; ?>" style="--k:<?php echo (int) $i; ?>" data-cat="<?php echo esc_attr( $slug ); ?>">
		<a class="bl__link" href="<?php echo esc_url( get_permalink( $post ) ); ?>" aria-label="<?php echo esc_attr( $title ); ?>"></a>
		<figure class="bl__pic"><?php echo $img ? wp_get_attachment_image( $img, '1536x1536', false, $attr ) : ''; ?>
			<span class="bl__tags"><span class="bl__cat"><?php echo esc_html( $topic ); ?></span><?php if ( resves_post_is_sample( $post ) ) : ?><span class="bl__sample"><?php echo esc_html( resves_t( 'Sample post' ) ); ?></span><?php endif; ?></span></figure>
		<div class="bl__body">
			<p class="bl__meta"><span><?php echo RESVES_ICON_CAL . esc_html( resves_post_month( $post ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span><span><?php echo RESVES_ICON_CLOCK . esc_html( resves_read_time( $post ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span></p>
			<h2 class="bl__title"><?php echo esc_html( $title ); ?></h2>
			<p class="bl__dek"><?php echo esc_html( get_the_excerpt( $post ) ); ?></p>
			<p class="bl__foot"><span class="bl__more"><?php echo esc_html( resves_t( 'Read the story' ) ); ?></span><span class="bl__go" aria-hidden="true"><?php echo RESVES_ICON_ARROW; // phpcs:ignore WordPress.Security.EscapeOutput ?></span></p>
		</div>
	</article>
	<?php
}

/** Topic filter chips: All + one per topic with stories, with counts. */
function resves_blog_chips( $posts ) {
	$topics = array();
	foreach ( $posts as $p ) {
		list( $name, $slug ) = resves_post_topic( $p );
		if ( ! isset( $topics[ $slug ] ) ) {
			$topics[ $slug ] = array( $name, 0 );
		}
		++$topics[ $slug ][1];
	}
	echo '<button type="button" class="bl__chip" aria-pressed="true" data-bl-filter="all">' . esc_html( resves_t( 'All' ) ) . '<b>' . count( $posts ) . '</b></button>';
	foreach ( $topics as $slug => $t ) {
		echo '<button type="button" class="bl__chip" aria-pressed="false" data-bl-filter="' . esc_attr( $slug ) . '">' . esc_html( $t[0] ) . '<b>' . (int) $t[1] . '</b></button>';
	}
}

/* Posts: h2 headings rise word by word, figures/lists/quotes enter like the rest of the site. */
add_filter(
	'the_content',
	function ( $html ) {
		if ( ! is_singular( 'post' ) || ! in_the_loop() ) {
			return $html;
		}
		$html = preg_replace_callback(
			'#<h2(\s[^>]*)?>(.*?)</h2>#s',
			function ( $m ) {
				$inner = resves_split_words( $m[2], 'mw' );
				$words = false !== strpos( $inner, 'mw__i' ) ? ' data-m-words' : '';
				return '<h2 data-m="heading"' . $words . ( $m[1] ?? '' ) . '>' . $inner . '</h2>';
			},
			$html
		);
		$html = preg_replace( '#<figure(?![^>]*data-m)#', '<figure data-m="image"', $html );
		return preg_replace( '#<ul class="bp__list"#', '<ul data-m="stagger" class="bp__list"', $html );
	},
	20
);

/* Blog cards use the excerpt as it is (no “[…]”). */
add_filter( 'excerpt_more', fn() => '' );
